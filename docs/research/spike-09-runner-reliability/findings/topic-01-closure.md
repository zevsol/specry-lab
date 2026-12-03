# topic-01：故障注入证据与缺口 closure

本文汇总 Spike-09 任务 1.11—1.17 的可替换 Phase-0 本地合成证据，并记录任务 1.18 的实际验收结果。文中的状态、诊断、重试分类、并发规则、日志边界和子进程清理顺序均为实验契约，**不是已批准的 Specry 架构、生产 API 或可靠性承诺**。

## 结论摘要

当前原型在固定合成输入下，已经获得 CLI/HTTP 逻辑结果一致性、单进程并发上下文隔离、重复幂等键处理、两种截止时间提交顺序、异常后的内存上下文清理、单条日志脱敏与截断，以及四类直接子进程故障场景的动态证据。

这些证据只说明被命名夹具和测试明确断言的行为。它们没有证明自动重试、跨进程或多实例终态唯一性、真实取消竞态、孙进程回收、父进程崩溃恢复、持久化、任意输出背压或生产负载下的可靠性；完整测试通过也不消除下文列出的缺口。

## 观察结果

### 本次任务 1.18 的实际验收

2026-12-03 从仓库根目录实际执行：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

实际结果为：

```text
Ran 45 tests in 0.588s

OK
```

45 个测试全部通过，无失败、错误或跳过。该命令覆盖状态转换、诊断比较、固定序列生成、CLI/HTTP parity、并发与异常、四个端到端故障场景、规模模拟和日志安全测试。执行只使用本地合成文件、Python 标准库、本地子进程和回环 HTTP；未调用外部模型、付费 API 或公网服务。`0.588s` 仅是本次环境的一次运行耗时，不是性能门槛或容量证据。

### 故障注入与边界证据

下表区分“实际断言了什么”和“不能据此推出什么”。路径均可在当前检出中定位；既有专题文档提供更详细的开发过程记录。

| ID | 合成输入或故障 | 已观察结果 | 直接证据 | 不能据此推出 |
| --- | --- | --- | --- | --- |
| O01 | 固定种子 `90111` 的五个请求尝试，包含成功、取消、超时和一条“首次超时、第二次成功”的计划链 | 同代码和种子可逐字节重建夹具；同一逻辑请求的 attempt 保持顺序 | `spikes/spike-09-runner-reliability/fixtures/mutations/topic-01.json:1-41`；`tests/test_generate_topic_01_mutations.py`；`spikes/spike-09-runner-reliability/README.md:75-110` | 第二次成功不是自动重试、真实恢复概率或跨 attempt 状态延续的证据 |
| O02 | 同一组合成请求分别通过独立 CLI 子进程与 `127.0.0.1` 临时端口 HTTP adapter | 五个计划事件、未知事件、malformed JSON 和 Unicode 标识的完整逻辑响应一致；拒绝时 `result` 与 `error.code` 一致，CLI 退出码与 HTTP 状态分别断言 | `spikes/spike-09-runner-reliability/tests/test_topic_01_adapter_parity.py:90-162` | parity 不把每次独立纯函数调用变成有状态执行，也不证明真实取消、超时或子进程行为经过两个 adapter 后一致 |
| O03 | 四个不同幂等键并发提交 `succeed`、`cancel`、`timeout`、`fail`；六个调用并发提交完全相同的同键请求；同键但不同 `run_id` 的冲突请求 | 不同键的上下文与终态各自隔离；相同同键请求只执行一次 operation 并重放等值响应；冲突返回 `IDEMPOTENCY_KEY_CONFLICT`，不执行第二个 operation，也不覆盖原终态 | `spikes/spike-09-runner-reliability/tests/test_topic_01_concurrency.py:27-144`；`src/topic_01_concurrency.py:20-49,94-109` | 仅覆盖单进程内存状态和受控线程交错，不证明跨进程、多实例或持久化去重 |
| O04 | 显式合成时刻下，先到期后完成，以及先完成后到期两种顺序 | `now=4` 不提交，`now=5` 提交 `timed_out`，晚到成功不能覆盖；已成功时再到期仍重放成功；两种情况的终态历史均只有一条 | `spikes/spike-09-runner-reliability/tests/test_topic_01_concurrency.py:146-192` | 这是锁内先提交者优先的受控顺序，不是后台计时器、真实事件时间测量或所有线程交错穷举 |
| O05 | operation 抛出异常、终态提交校验抛出异常，以及超时提交后 operation 再抛出异常 | 前两类未终止内存上下文被删除，同键请求随后可重新执行；已提交的 `timed_out` 不被迟到异常删除或覆盖 | `spikes/spike-09-runner-reliability/tests/test_topic_01_concurrency.py:194-234`；`src/topic_01_concurrency.py:36-49` | 不等于子进程、文件、连接或其他外部资源已经清理，也不批准自动重试 |
| O06 | 一个明确标记为非真实凭据的合成 token 出现在普通日志和异常 traceback 中，并跨越截断边界；另注入固定 Unicode 长输出 | 所检查的完整 token 及三个独立片段均未出现在捕获日志中；先脱敏再按 UTF-8 字节截断，固定 96/80 字节案例保留截断标记且不产生替换字符 | `spikes/spike-09-runner-reliability/tests/test_topic_01_security.py:13-85`；`src/topic_01_security.py:8-32` | 不识别未知或编码后的凭据，不限制整个日志流，也不证明未使用该 formatter 的日志路径安全 |
| O07 | 五请求模式循环形成 10、100、1000 次独立本地调用，并预先放入单消费者 FIFO 队列 | 已有结果中成功/取消/超时分别为 `4/2/4`、`40/20/40`、`400/200/400`；入队与出队守恒，剩余为 0，失败明细均且仅为 `timed_out` | `docs/research/spike-09-runner-reliability/benchmarks/topic-01-scale.md:14-30`；`spikes/spike-09-runner-reliability/benchmarks/results/topic-01-scale.json`；`tests/test_topic_01_scale.py` | 调用次数不是并发数、真实项目数或吞吐测量；固定失败比例不能外推为真实失败率或扩展规律 |

### dispatch 到子进程取消/收尾的四个场景

以下来源为命名夹具、真实本地直接子进程和相应单元测试，而不是纯状态计划。四个测试均在本次完整 suite 中通过。

| 场景 | 注入与受控顺序 | 子进程与清理观察 | runner 与诊断观察 |
| --- | --- | --- | --- |
| `cooperative-cancel` | READY 后取消；子进程响应 SIGTERM | `process_state=exited`，`returncode=0`，`cleanup=terminated`，已 `wait` 回收 | `running -> cancelled`，唯一终态事件为 `cancel`，无诊断；再次取消重放同一快照 |
| `ignored-term-requires-kill` | READY 后取消；子进程忽略 SIGTERM，0.1 秒宽限后注入 SIGKILL | `process_state=signaled`，`returncode=-9`，`cleanup=killed`，已 `wait` 回收 | `running -> cancelled`，唯一终态事件为 `cancel`，无诊断；再次取消结果不变 |
| `nonzero-exit-before-cancel` | READY 后以 23 退出；测试先显式 `wait_for_exit` 回收，再请求迟到取消 | `process_state=exited`，`returncode=23`，`cleanup=reaped` | `running -> failed`，诊断为 `SYNTH_CHILD_EXIT_NONZERO`；迟到取消不覆盖失败 |
| `dispatch-executable-missing` | 使用夹具中确认不存在的本地 executable，`Popen` 在创建子进程前失败 | `process_state=not_started`，`returncode=null`，`cleanup=dispatch_failed`，没有子进程可回收 | 原型先接受 dispatch 进入 `running`，再转为 `failed`；诊断为 `SYNTH_DISPATCH_FAILED`，迟到取消结果不变 |

直接证据：`spikes/spike-09-runner-reliability/fixtures/topic-01-e2e-failures.json:1-70`、`src/topic_01_e2e_failures.py:31-106,134-165`、`tests/test_topic_01_e2e_failures.py:22-99`，以及 `docs/research/spike-09-runner-reliability/findings/topic-01-dispatch-cancellation.md:13-26`。上述 `src/...` 与 `tests/...` 缩写均位于 `spikes/spike-09-runner-reliability/` 下。

READY 同步排除了信号处理器尚未安装的启动竞态。前两个场景固定“回收直接子进程后提交取消”，第三个场景固定“非零退出先提交，取消后到”；第三个不是退出与取消同时发生的竞态实验。

## 限制与未覆盖缺口

以下是当前实验的事实边界，不是已验证的产品行为，也不表示这些缺口已经由本任务解决。

| ID | 缺口或限制 | 仍缺少的可判定证据 |
| --- | --- | --- |
| G01 | 没有自动重试循环、次数上限、退避、总截止时间或重试预算；固定序列的新 attempt 只是独立记录 | 有界新 attempt 的调度、旧 attempt 已终止的前置条件、副作用上限和恢复结果；失败矩阵仍只是候选策略 |
| G02 | 固定序列允许“同键、新 `run_id`”表示重试，而并发原型把同键不同完整请求判为冲突 | 跨 attempt 幂等指纹、重放与新 attempt 的区分、冲突处理及唯一终态之间的一致契约和测试 |
| G03 | 非零退出与取消被测试显式串行化；未覆盖真正并发的退出/取消、信号投递失败、PID 复用、父进程崩溃或系统调用中断 | 受控竞态与故障点的进程状态、runner 状态和资源回收联合断言 |
| G04 | 仅回收当前 Linux/POSIX 环境的直接子进程；没有孙进程、进程组、会话、cgroup、容器或跨主机资源 | 后代进程与关联资源在协作退出、强杀和父进程异常后的完整清理证据；其他平台不能沿用 `-9` 等预期 |
| G05 | 只验证一条 READY 和受控退出；`_fail_before_ready` 分支没有缺失、迟到或错误 READY 变体的命名动态案例 | READY 超时/缺失/格式错误、清理中二次故障、大 stdout/stderr、管道背压、磁盘与句柄压力的测试 |
| G06 | 子进程故障原型直接调用 Python 方法和纯数据 adapter；parity 又没有接入该子进程 runner | 经 CLI/HTTP 的 dispatch、取消、断开、消息丢失、重复取消与终态查询的端到端证据 |
| G07 | 并发与幂等状态只在单进程内存中；没有持久化、重启、多实例仲裁或崩溃恢复 | 重启及多实例下的请求归属、幂等、事件顺序、终态唯一性与恢复证据 |
| G08 | 日志实验只处理调用方提供的精确 token 和单条格式化日志，未与子进程 stdout/stderr 清理场景集成 | 未知/编码凭据、多记录拆分、聚合配额、其他 handler、子进程输出和协议响应的独立安全边界证据 |
| G09 | 故障样本固定且规模实验是同步纯数据调用；没有连接中断、HTTP 5xx、资源耗尽或持久化故障等类别 | 更广泛但仍本地的故障分类、真实调用方分布和受控资源实验；当前不能给出性能目标或生产失败率 |

## 未验证假设

以下是假设或未决产品语义，不应与上述观察混写：

- **A01——终态仲裁。** “锁内先提交者优先”以及“合成时刻等于截止时间即可提交超时”是否适合真实 runner，尚未裁决。
- **A02——取消映射。** 运行中请求取消后，即使子进程最终由 SIGKILL 结束也提交 `cancelled`，是否适合未来调用方尚未验证。
- **A03——dispatch 状态。** 在 `Popen` 前进入 `running`、启动失败后走 `running -> failed`，还是应保持 `queued`、使用独立状态或允许重试，仍未决定。
- **A04——退出码与清理策略。** 非零退出映射为 `failed`、零退出映射为 `succeeded`，以及先 SIGTERM、固定宽限后 SIGKILL，都只是实验映射；其错误分类、安全默认值和宽限时间未获验证。
- **A05——幂等与重试。** 完整请求相等是否适合作为幂等指纹，同键新 attempt 应重放、冲突还是允许执行，以及有界重试是否净增可靠性，均未验证。
- **A06——日志边界。** 调用方能否提供完整 token 清单，以及单条日志字节上限和截断标记能否满足诊断需求，尚未验证。
- **A07——架构外推。** 共用纯转换器、条件变量和直接子进程监管是否足以扩展到真实 CLI/HTTP、持久化、多实例与复杂进程树，不能由当前合成结果推断。

## 复现入口

任务指定的完整复现命令为：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

本次实际执行为 **45/45 通过，`OK`**。该命令无需网络凭据、外部模型或付费服务；通过结果仅适用于当前检出的本地合成原型和上述证据边界。
