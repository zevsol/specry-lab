# topic-03：dispatch 到取消/收尾的端到端故障场景

本文只记录 Spike-09 任务 3.17 的可替换 Phase-0 合成实验，不批准 Specry 的生产 runner、幂等策略、进程监管、取消语义或资源清理架构。本文不是任务 3.18 所要求的整体 closure 汇总。

## 实验入口与候选契约

- 命名输入：`spikes/spike-09-runner-reliability/fixtures/topic-03-e2e-failures.json`，固定四个场景的请求标识、幂等键、attempt、计划终态、逻辑截止时间、子进程模式、取消宽限时间和预期结果。
- 原型：`spikes/spike-09-runner-reliability/src/topic_03_e2e_failures.py`。`SyntheticSubprocessRunner` 用 `subprocess.Popen` 创建真实本地直接子进程，先回收子进程，再通过既有 `ConcurrentTopic03Runner` 提交一个终态响应。
- 合成子进程：`spikes/spike-09-runner-reliability/src/topic_03_synthetic_child.py`。子进程安装对应信号处理器后向 stdout 写入 `READY`；协作模式响应 SIGTERM，忽略模式忽略 SIGTERM，崩溃模式在 READY 后以 23 退出。
- 测试：`spikes/spike-09-runner-reliability/tests/test_topic_03_e2e_failures.py`。测试检查 dispatch 快照、子进程最终状态、退出码、清理方式、runner 状态历史、唯一终态历史、诊断码及主题 3 的幂等响应，并重复调用 `cancel` 检查迟到取消不覆盖已提交终态。
- 所有输入和可执行文件均为本地文件，只使用 Python 标准库与合成数据；没有外部模型、付费 API、公网服务或真实凭据。

运行中的 `runner_state` 和直接子进程监管由本任务原型维护，既有 `ConcurrentTopic03Runner` 只在收尾时生成并保存终态，不代表它已经获得生产 dispatch 能力。夹具中的 `planned_outcome=succeeded` 是初始合成输入；收尾提交以实际注入结果覆盖响应中的计划终态，不表示自动执行了成功操作。

## 观察结果

以下是当前检出的本地合成实验结果，不是对真实 Specry runner 的观察。

| 场景 | dispatch 后注入的故障/控制事件 | 子进程最终观察 | 清理观察 | runner 最终观察 |
| --- | --- | --- | --- | --- |
| `cooperative-cancel` | READY 后请求取消；子进程响应 SIGTERM 并以 0 退出 | `process_state=exited`，`returncode=0` | `cleanup=terminated`，已通过 `wait` 回收 | `running -> cancelled`，`terminal_history=(cancelled,)`；再次取消结果不变 |
| `ignored-term-requires-kill` | READY 后请求取消；子进程忽略 SIGTERM，0.1 秒宽限后注入 SIGKILL | `process_state=signaled`，`returncode=-9` | `cleanup=killed`，已通过 `wait` 回收 | `running -> cancelled`，`terminal_history=(cancelled,)`；再次取消结果不变 |
| `nonzero-exit-before-cancel` | READY 后以 23 退出；测试显式调用 `wait_for_exit` 完成回收后才请求取消 | `process_state=exited`，`returncode=23` | `cleanup=reaped` | `running -> failed`，诊断 `SYNTH_CHILD_EXIT_NONZERO`；迟到取消重放同一快照 |
| `dispatch-executable-missing` | 使用夹具中确认不存在的本地 executable，`Popen` 在创建子进程前失败 | `process_state=not_started`，`returncode=null` | `cleanup=dispatch_failed`，没有子进程可回收 | `running -> failed`，诊断 `SYNTH_DISPATCH_FAILED`；迟到取消重放同一快照 |

两个运行中取消场景在 dispatch 返回时均观察到 `process_state=running`、`cleanup=pending`、空终态历史和无终态响应；最终响应只在子进程回收后提交。非零退出场景固定“先回收并提交 `failed`，再收到取消”的顺序，不是退出与取消同时发生的竞态实验。启动失败场景固定了本原型的候选顺序：先进入 `running`，再把 `Popen` 的 `OSError` 映射为 `failed`。

每个终态响应都保持 `result.fixture_id=request_id`、`execution_count=1`、单个 `results` 项及 `disposition=executed`。嵌套的逻辑结果保留原 `request_id`、`run_id`、`idempotency_key` 和 `attempt=1`，其 `outcome` 与 runner 终态相同。测试中的 `addCleanup(runner.close)` 还会在断言失败时关闭管道并回收遗留的直接子进程。

## 本地复现与实际结果

先单独运行本任务场景：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_e2e_failures.py' -v
```

2026-12-03 的实际结果为 **Ran 4 tests in 0.136s，OK**，无失败、错误或跳过。另运行以下命令确认命名夹具可解析，实际退出码为 0：

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/topic-03-e2e-failures.json
```

随后从仓库根目录运行任务指定的完整命令：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

实际结果为 **Ran 128 tests in 1.250s，OK**，无失败、错误或跳过；其中本任务新增 4 个测试，其余 124 个为当前 Spike 的既有回归测试。上述耗时只是本次共享环境的一次运行记录，不是性能门槛或容量证据。

## 限制

- 实验只覆盖当前 Linux/POSIX 环境的直接子进程。SIGTERM、SIGKILL、`signal.pause`、负退出码及 `-9` 预期不具有 Windows 可移植性；未验证其他 POSIX 系统或 Python 版本。
- 子进程不创建孙进程，原型也没有进程组、会话、cgroup、容器或跨主机资源管理。`Popen.wait` 回收直接子进程不等于真实 runner 的全部资源都已清理。
- 非零退出与取消由测试显式串行化，未覆盖真正的退出/取消竞态、PID 复用、信号投递失败、父进程崩溃、孤儿进程或系统调用中断。
- READY 同步只排除“信号处理器尚未安装”的启动竞态；0.1 秒宽限时间只是故障注入控制参数，不是生产超时建议。`_fail_before_ready` 分支没有缺失、迟到或错误 READY 的命名动态案例。
- 原型直接调用 Python 方法和既有内存 runner，没有经过主题 3 的 CLI 子进程协议或 HTTP server，也没有验证传输断开、消息丢失、重复取消跨实例传播或持久化恢复。
- 仅验证一条 READY 输出和受控退出；没有覆盖大 stdout/stderr、管道背压、日志脱敏集成、磁盘/句柄配额或清理过程中的二次故障。
- 重复 `cancel` 的快照相等及单条 `terminal_history` 只证明同一内存对象的终态不被迟到取消覆盖，不证明跨请求、跨进程或重启后的终态唯一性。
- 四个固定合成案例和一次通过记录不能证明任意故障分布、任意调度交错、真实并发启动或真实负载下的可靠性；响应中的 `deadline` 和 `attempt` 只是合成字段，不代表实测调度时延或自动重试。

## 未验证假设

- “运行中收到取消即提交 `cancelled`，即使子进程由 SIGKILL 结束”是否适合真实 runner，尚未经过产品契约验证。
- “非零退出提交 `failed`、零退出提交 `succeeded`”只是本实验映射；真实 exit code、取消退出与错误分类之间的关系仍未裁决。
- dispatch 在进入子进程创建前先记为 `running`，启动失败后走 `running -> failed`，还是应保持 `queued`、进入独立 dispatch-failed 状态或允许重试，仍是未决语义。
- 先 SIGTERM、固定宽限后 SIGKILL 是否为安全默认策略，以及宽限时间、总截止时间和取消确认应由谁控制，均未验证。
- 迟到取消只重放已提交终态是否符合未来 CLI/HTTP、幂等键、重试和持久化契约，尚未验证；本任务没有实现自动重试。
- 将直接子进程结果映射到主题 3 的单请求幂等响应，是否足以表达真实多请求执行、跨请求隔离和重试链，尚未验证。
- 回收直接子进程和关闭管道是否足以防止真实执行环境中的资源泄漏，仍需独立实验；不得据此推断生产清理已经完备。
