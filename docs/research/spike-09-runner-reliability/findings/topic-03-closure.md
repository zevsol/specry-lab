# topic-03：故障注入证据与缺口 closure

本文汇总 Spike-09 任务 3.11—3.17 的可替换 Phase-0 本地合成证据，并记录任务 3.18 的实际验收结果。文中的请求序列、幂等裁决、终态、诊断、重试分类、日志边界和子进程清理顺序均为实验契约，**不是已批准的 Specry 架构、生产 API、自动重试策略或可靠性承诺**。

## 结论摘要

当前原型在固定合成输入下，已经获得五请求尝试序列的确定性重建、CLI/HTTP 逻辑结果一致性、单进程并发上下文隔离、完全重复请求重放、同键新 attempt 冲突、两种截止时间提交顺序、异常后的内存上下文处理、固定规模计数、单条日志脱敏与截断，以及四类真实本地直接子进程故障场景的动态证据。

这些证据只说明命名夹具和测试明确断言的行为。它们没有证明自动重试、跨进程或多实例幂等与终态唯一性、真实退出/取消竞态、孙进程回收、父进程崩溃恢复、持久化、任意输出背压或生产负载下的可靠性。固定序列中的“超时后成功”与当前“同键不同完整请求即冲突”的规则仍不兼容；完整测试通过也不消除下文列出的缺口。

## 观察结果

### 本次任务 3.18 的实际验收

2026-12-03 从仓库根目录实际执行：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

实际结果为：

```text
Ran 128 tests in 1.283s

OK
```

128 个测试全部通过，无失败、错误或跳过。其中任务 3.11—3.17 直接相关的测试为 28 项：固定序列 4 项、adapter parity 4 项、并发与异常 7 项、规模模拟 6 项、日志安全 3 项、端到端子进程故障 4 项；任务 3.14 只有研究文档，没有新增测试。其余 100 项是当前 Spike 的既有回归测试。本任务没有新增或修改原型及测试。

执行只使用本地合成文件、Python 标准库、本地子进程和回环 HTTP；未调用外部模型、付费 API 或公网服务。`1.283s` 仅是本次环境的一次运行耗时，不是性能门槛或容量证据。

### 故障注入与边界证据

下表区分“实际断言了什么”和“不能据此推出什么”。既有专题文档记录各任务的开发过程，本次完整 suite 再次执行了相应测试。

| ID | 合成输入或故障 | 已观察结果 | 直接证据 | 不能据此推出 |
| --- | --- | --- | --- | --- |
| O01 | 固定种子 `90311` 的五个请求尝试，包含成功、取消、超时和一条“首次超时、第二次成功”的计划链 | 同代码和种子可逐字节重建夹具；四条逻辑请求链内部保持 attempt 顺序，重试记录沿用请求标识和幂等键但使用新 `run_id` | `spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json`；`spikes/spike-09-runner-reliability/tests/test_generate_topic_03_mutations.py`；`docs/research/spike-09-runner-reliability/findings/topic-03-request-sequence.md:23-40` | 第二次成功不是自动重试、真实恢复概率、旧 attempt 已终止或跨 attempt 状态延续的证据 |
| O02 | 同一组合成批次分别通过独立 CLI 子进程与 `127.0.0.1` 临时端口 HTTP adapter；另注入同键新 attempt、截断 JSON 和 Unicode 幂等键 | 完全重复项均得到一次 `executed` 和一次 `replayed`；完整五 attempt 批次均返回 `IDEMPOTENCY_KEY_CONFLICT`；截断 JSON 均返回 `invalid_json`；两个 adapter 的完整逻辑响应一致 | `spikes/spike-09-runner-reliability/tests/test_topic_03_adapter_parity.py`；`docs/research/spike-09-runner-reliability/findings/topic-03-adapter-parity.md:16-37` | parity 不执行真实取消、超时、重试或子进程故障，不证明共享组合层语义正确，也不证明跨调用或跨进程去重 |
| O03 | 四个不同幂等键并发提交不同终态；六个调用并发提交完全相同的同键请求；同键但 `run_id`、`attempt` 和计划结果不同的新 attempt | 不同键的上下文与唯一终态各自隔离；相同同键请求只执行一次 operation 并复用等值响应；新 attempt 返回 `IDEMPOTENCY_KEY_CONFLICT`，不执行第二个 operation，也不覆盖原超时终态 | `spikes/spike-09-runner-reliability/tests/test_topic_03_concurrency.py:33-165`；`docs/research/spike-09-runner-reliability/findings/topic-03-concurrency.md:18-41` | 仅覆盖单进程内存状态和受控线程交错，不证明跨进程、多实例或持久化去重，也不裁决合法重试语义 |
| O04 | 显式合成时刻下，先到期后完成以及先完成后到期；operation 抛出异常、返回非终态值，或在超时提交后迟到抛错 | `now=4` 不提交，`now=5` 提交 `timed_out`，晚到成功不能覆盖；已成功时再到期仍保留成功；未提交异常上下文被清理，已提交 `timed_out` 不被迟到异常清除或覆盖 | `spikes/spike-09-runner-reliability/tests/test_topic_03_concurrency.py:167-255`；`spikes/spike-09-runner-reliability/src/topic_03_concurrency.py:41-64,80-110` | 这是锁内先提交者优先的受控顺序，不是后台计时器、真实事件时间测量、资源回收或原样自动重试成功的证据 |
| O05 | 五请求模式循环形成 10、100、1000 次独立本地调用，并预先放入单消费者 FIFO 队列 | 成功/取消/超时分别为 `4/2/4`、`40/20/40`、`400/200/400`；入队与出队守恒，剩余为 0，失败明细均且仅为 `timed_out` | `docs/research/spike-09-runner-reliability/benchmarks/topic-03-scale.md:15-33`；`spikes/spike-09-runner-reliability/benchmarks/results/topic-03-scale.json`；`spikes/spike-09-runner-reliability/tests/test_topic_03_scale.py` | 调用次数不是并发数、真实项目数或吞吐测量；每个 attempt 使用独立 runner，固定失败比例不能外推为真实失败率、重试恢复率或扩展规律 |
| O06 | 一个明确标记为非真实凭据的合成 token 出现在普通日志和异常 traceback 中，并跨越截断边界；另注入固定 Unicode 长输出 | 所检查的完整 token 及三个独立片段均未出现在捕获日志中；先脱敏再按 UTF-8 字节截断，固定 96/80 字节案例保留截断标记且不产生替换字符 | `spikes/spike-09-runner-reliability/tests/test_topic_03_security.py:13-85`；`docs/research/spike-09-runner-reliability/findings/topic-03-security.md:13-44` | 不识别未知或编码后的凭据，不限制整个日志流，也不证明未使用该 formatter 的日志路径、协议响应或子进程输出安全 |

### dispatch 到子进程取消/收尾的四个场景

以下来源为命名夹具、真实本地直接子进程和相应单元测试，而不是纯状态计划。四个测试均在本次完整 suite 中通过。

| 场景 | 注入与受控顺序 | 子进程与清理观察 | runner 与诊断观察 |
| --- | --- | --- | --- |
| `cooperative-cancel` | READY 后取消；子进程响应 SIGTERM | `process_state=exited`，`returncode=0`，`cleanup=terminated`，已 `wait` 回收 | `running -> cancelled`，唯一终态为 `cancelled`，无诊断；再次取消重放同一快照 |
| `ignored-term-requires-kill` | READY 后取消；子进程忽略 SIGTERM，0.1 秒宽限后注入 SIGKILL | `process_state=signaled`，`returncode=-9`，`cleanup=killed`，已 `wait` 回收 | `running -> cancelled`，唯一终态为 `cancelled`，无诊断；再次取消结果不变 |
| `nonzero-exit-before-cancel` | READY 后以 23 退出；测试先显式 `wait_for_exit` 回收，再请求迟到取消 | `process_state=exited`，`returncode=23`，`cleanup=reaped` | `running -> failed`，诊断为 `SYNTH_CHILD_EXIT_NONZERO`；迟到取消不覆盖失败 |
| `dispatch-executable-missing` | 使用夹具中确认不存在的本地 executable，`Popen` 在创建子进程前失败 | `process_state=not_started`，`returncode=null`，`cleanup=dispatch_failed`，没有子进程可回收 | 原型先接受 dispatch 进入 `running`，再转为 `failed`；诊断为 `SYNTH_DISPATCH_FAILED`，迟到取消结果不变 |

直接证据：`spikes/spike-09-runner-reliability/fixtures/topic-03-e2e-failures.json`、`spikes/spike-09-runner-reliability/src/topic_03_e2e_failures.py`、`spikes/spike-09-runner-reliability/src/topic_03_synthetic_child.py`、`spikes/spike-09-runner-reliability/tests/test_topic_03_e2e_failures.py`，以及 `docs/research/spike-09-runner-reliability/findings/topic-03-dispatch-cancellation.md:15-28`。

READY 同步排除了信号处理器尚未安装的启动竞态。前两个取消场景固定在回收直接子进程后提交终态；第三个场景固定“非零退出先提交，取消后到”，不是退出与取消同时发生的竞态实验。每个终态响应保留主题 3 的请求标识、幂等键和 `attempt=1`，但这不表示已经执行跨 attempt 重试。

### 候选失败策略与已实现行为的边界

`docs/research/spike-09-runner-reliability/comparisons/topic-03-failure-matrix.md:31-53` 给出的重试决定是后续实验的候选策略，不是本次测试验证的恢复行为：

- 已提交的截止超时只可研究有界、显式的新 attempt；当前原型没有自动重试循环、预算或退避。
- 相同无效 JSON、无效幂等键和同键冲突不应盲目自动重试；修正输入或核对原请求不等于原请求自动恢复。
- 显式取消不自动重试；通用 `failed` 和未提交本地异常仍缺少瞬时/永久分类证据，当前不自动重试。
- 已提交超时后的晚到异常不另起失败类别，也不单独触发重试；该路径没有自动恢复或资源清理证据。
- 固定序列的“同键、新 `run_id`”会被当前完整请求相等规则判为冲突，因此该序列不能直接证明候选重试策略可执行或有益。

## 限制与未覆盖缺口

以下是当前实验的事实边界，不是已验证的产品行为，也不表示这些缺口已经由本任务解决。

| ID | 缺口或限制 | 仍缺少的可判定证据 |
| --- | --- | --- |
| G01 | 没有自动重试循环、次数上限、退避、总截止时间或重试预算；固定序列的新 attempt 只是独立计划记录 | 有界新 attempt 的调度、旧 attempt 已终止的前置条件、副作用上限和恢复结果；失败矩阵仍只是候选策略 |
| G02 | 固定序列允许“同键、新 `run_id`”表示重试，而批次处理器和并发原型把同键不同完整请求判为冲突 | 跨 attempt 幂等指纹、重放与新 attempt 的区分、冲突处理及唯一终态之间的一致契约和测试 |
| G03 | 非零退出与取消被测试显式串行化；未覆盖真正并发的退出/取消、信号投递失败、PID 复用、父进程崩溃或系统调用中断 | 受控竞态与故障点的进程状态、runner 状态和资源回收联合断言 |
| G04 | 仅回收当前 Linux/POSIX 环境的直接子进程；没有孙进程、进程组、会话、cgroup、容器或跨主机资源 | 后代进程与关联资源在协作退出、强杀和父进程异常后的完整清理证据；其他平台不能沿用 `-9` 等预期 |
| G05 | 只验证一条 READY 和受控退出；`_fail_before_ready` 分支没有缺失、迟到或错误 READY 的命名动态案例，也没有大 stdout/stderr、管道背压或清理中二次故障 | READY 超时/格式错误、输出压力、磁盘与句柄压力、清理二次故障下的诊断和资源边界测试 |
| G06 | adapter parity 只覆盖纯数据批次；并发与子进程故障原型直接调用 Python 方法，没有经过 CLI/HTTP | 经 CLI/HTTP 的 dispatch、并发、取消、断开、消息丢失、HTTP 5xx、重复取消与终态查询的端到端证据 |
| G07 | 并发与幂等状态只在单进程内存中；没有持久化、重启、多实例仲裁或崩溃恢复 | 重启及多实例下的请求归属、幂等、事件顺序、终态唯一性与恢复证据 |
| G08 | 日志实验只处理调用方提供的精确 token 和单条格式化日志，未与子进程 stdout/stderr 清理场景集成 | 未知/编码凭据、多记录拆分、聚合配额、其他 handler、子进程输出和协议响应的独立安全边界证据 |
| G09 | 故障样本固定；规模实验是同步纯数据调用且每个 attempt 使用独立 runner，没有共享资源、资源耗尽或持久化故障 | 更广泛但仍本地的故障分类、共享状态规模场景、真实调用方分布和受控资源实验；当前不能给出性能目标或生产失败率 |
| G10 | 通用 `failed`、本地异常和晚到异常缺少稳定瞬时/永久诊断；未覆盖连接中断、未知投递结果或资源耗尽等类别 | 可定位原因、可恢复性、重复副作用和清理状态的联合证据；不能仅按终态或异常名称推断重试分类 |

## 未验证假设

以下是假设或未决产品语义，不应与上述观察混写：

- **A01——终态仲裁。** “锁内先提交者优先”以及“合成时刻等于截止时间即可提交超时”是否适合真实 runner，尚未裁决。
- **A02——取消映射。** 运行中请求取消后，即使子进程最终由 SIGKILL 结束也提交 `cancelled`，是否适合未来调用方尚未验证。
- **A03——dispatch 状态。** 在 `Popen` 前进入 `running`、启动失败后走 `running -> failed`，还是应保持 `queued`、使用独立状态或允许重试，仍未决定。
- **A04——退出码与清理策略。** 非零退出映射为 `failed`、零退出映射为 `succeeded`，以及先 SIGTERM、固定宽限后 SIGKILL，都只是实验映射；其错误分类、安全默认值和宽限时间未获验证。
- **A05——幂等与重试。** 完整请求相等是否适合作为幂等指纹，同键新 attempt 应重放、冲突还是允许执行，以及有界重试是否净增可靠性，均未验证。
- **A06——重放响应。** 重复调用复用首次完整响应包，还是返回带独立 `replayed` disposition 及当前 attempt 关联信息的响应，尚未裁决。
- **A07——日志边界。** 调用方能否提供完整 token 清单，以及单条日志字节上限和截断标记能否满足诊断需求，尚未验证。
- **A08——失败统计。** 将超时和通用失败计入失败、将显式取消单独计数只是规模实验口径，是否适合未来可靠性指标尚未验证。
- **A09——架构外推。** 共用纯转换器、条件变量和直接子进程监管是否足以扩展到真实 CLI/HTTP、持久化、多实例与复杂进程树，不能由当前合成结果推断。

## 复现入口

任务指定的完整复现命令为：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

本次实际执行为 **128/128 通过，`OK`**。该命令无需网络凭据、外部模型或付费服务；通过结果仅适用于当前检出的本地合成原型和上述证据边界。
