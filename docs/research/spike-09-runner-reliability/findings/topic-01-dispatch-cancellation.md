# topic-01：dispatch 到取消/收尾的端到端故障场景

本文只记录 Spike-09 任务 1.17 的可替换 Phase-0 合成实验，不批准 Specry 的生产 runner、进程监管、状态机、取消策略或资源清理架构。本文不是任务 1.18 所要求的整体 closure 汇总。

## 实验入口与候选契约

- 命名输入：`spikes/spike-09-runner-reliability/fixtures/topic-01-e2e-failures.json`，固定四个场景的 `run_id`、子进程模式、取消宽限时间和预期结果。
- 原型：`spikes/spike-09-runner-reliability/src/topic_01_e2e_failures.py`。`SyntheticSubprocessRunner` 通过现有 `topic_01_adapter.handle_request` 推进候选状态转换，并用 `subprocess.Popen` 创建真实本地子进程。
- 合成子进程：`spikes/spike-09-runner-reliability/src/topic_01_synthetic_child.py`。子进程在安装对应信号处理器后向 stdout 写入 `READY`，runner 收到该标记后才返回 dispatch 结果；协作模式响应 SIGTERM，忽略模式忽略 SIGTERM，崩溃模式在 READY 后以 23 退出。
- 测试：`spikes/spike-09-runner-reliability/tests/test_topic_01_e2e_failures.py`。测试检查 dispatch 快照、子进程最终状态、退出码、清理方式、runner 终态、终态历史和诊断码，并重复调用 `cancel` 检查迟到取消不覆盖已提交终态。
- 所有输入和可执行文件均为本地文件，只使用 Python 标准库；没有外部模型、付费 API、公网服务或真实凭据。

## 观察结果

以下是当前检出的本地合成实验结果，不是对真实 Specry runner 的观察。

| 场景 | dispatch 后注入的故障/控制事件 | 子进程最终观察 | 清理观察 | runner 最终观察 |
| --- | --- | --- | --- | --- |
| `cooperative-cancel` | READY 后请求取消；子进程响应 SIGTERM 并以 0 退出 | `process_state=exited`，`returncode=0` | `cleanup=terminated`，已通过 `wait` 回收 | `running -> cancelled`，终态事件为 `cancel`；再次取消结果不变 |
| `ignored-term-requires-kill` | READY 后请求取消；子进程忽略 SIGTERM，0.1 秒宽限后注入 SIGKILL | `process_state=signaled`，`returncode=-9` | `cleanup=killed`，已通过 `wait` 回收 | `running -> cancelled`，终态事件为 `cancel`；再次取消结果不变 |
| `nonzero-exit-before-cancel` | READY 后以 23 退出；测试显式调用 `wait_for_exit` 完成回收后才请求取消 | `process_state=exited`，`returncode=23` | `cleanup=reaped` | `running -> failed`，诊断 `SYNTH_CHILD_EXIT_NONZERO`；迟到取消重放同一快照 |
| `dispatch-executable-missing` | 使用夹具中不存在的本地 executable，`Popen` 在创建子进程前失败 | `process_state=not_started`，`returncode=null` | `cleanup=dispatch_failed`，没有子进程可回收 | `running -> failed`，诊断 `SYNTH_DISPATCH_FAILED`；迟到取消重放同一快照 |

前两个场景在 READY 后仍处于运行中，因此固定了“取消请求被接受、随后回收子进程、最后提交 `cancelled`”的顺序。第三个场景固定的是“非零退出先回收并提交 `failed`，取消后到”，不是同时发生退出与取消的竞争实验。第四个场景在候选状态机中先接受 `queued -> running` 的 dispatch，再把启动失败映射为 `fail`；该顺序仅是本原型的实验约定。

所有场景的最终响应均为当前纯状态转换器接受的终态响应，且 `runner_history` 只有一条终态记录。测试中的 `addCleanup(runner.close)` 还会在断言失败时关闭管道并回收遗留的直接子进程。

## 本地复现与实际结果

先单独运行本任务场景：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_01_e2e_failures.py' -v
```

实际结果为 **Ran 4 tests in 0.147s，OK**，无失败、错误或跳过。另运行以下命令确认命名夹具可解析，实际退出码为 0：

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/topic-01-e2e-failures.json
```

随后从仓库根目录运行任务指定的完整命令：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

实际结果为 **Ran 45 tests in 0.604s，OK**，无失败、错误或跳过；其中新增 4 个测试，既有 41 个测试继续通过。上述耗时只是本次本地运行记录，不是性能门槛。

## 限制

- 实验只覆盖当前 Linux/POSIX 环境的直接子进程。SIGTERM、SIGKILL、`signal.pause`、负退出码及 `-9` 预期不具有 Windows 可移植性；未验证其他 POSIX 系统或 Python 版本。
- 子进程不创建孙进程，原型也没有进程组、会话、cgroup、容器或跨主机资源管理。`Popen.wait` 回收直接子进程不等于真实 runner 的全部资源都已清理。
- 非零退出案例由测试显式等待退出后再取消，未覆盖退出与取消真正并发时的仲裁，也未验证 PID 复用、信号投递失败、父进程崩溃、孤儿进程或系统调用中断。
- 两个运行中案例用 READY 排除“信号处理器尚未安装”的启动竞态；宽限时间只是故障注入控制参数，不是生产超时建议或调度时延证明。
- 原型直接调用 Python 方法和现有纯数据 adapter，没有经过 CLI 子进程协议或 HTTP server，也没有验证传输断开、消息丢失、重复取消跨实例传播或持久化恢复。
- 仅验证一条 READY 输出和受控退出；没有覆盖大 stdout/stderr、管道背压、日志脱敏集成、磁盘/句柄配额、准备标记缺失变体或清理过程中的二次故障。
- 重复 `cancel` 的快照相等只证明同一内存对象的幂等行为，不证明跨请求、跨进程或重启后的终态唯一性。
- 固定四个合成案例和一次通过记录不能证明任意故障分布、任意调度交错或真实负载下的可靠性。

## 未验证假设

- “运行中收到取消即提交 `cancelled`，即使子进程由 SIGKILL 结束”是否适合真实 runner，尚未经过产品契约验证。
- “非零退出提交 `failed`、零退出提交 `succeeded`”只是本实验映射；真实 exit code、取消退出与错误分类之间的关系仍未裁决。
- dispatch 在 `Popen` 之前进入 `running`，启动失败后走 `running -> failed`，还是应保持 `queued`、进入独立 dispatch-failed 状态或允许重试，仍是未决语义。
- 先 SIGTERM、固定宽限后 SIGKILL 是否为安全默认策略，以及宽限时间、总截止时间和取消确认应由谁控制，均未验证。
- 迟到取消只重放已提交终态是否符合未来 CLI/HTTP、幂等键、重试和持久化契约，尚未验证；本任务没有实现自动重试。
- 回收直接子进程和关闭管道是否足以防止真实执行环境中的资源泄漏，仍需独立实验；不得据此推断生产清理已经完备。
