# topic-03：token 脱敏、stdout 截断与异常清理

本文只记录 Spike-09 任务 3.16 的可替换 Phase-0 本地合成实验，不批准 Specry 的生产日志、资源限制、异常恢复、幂等或 runner 架构。

## 实验入口与合成契约

- `spikes/spike-09-runner-reliability/src/topic_01_security.py:8-32` 的 `SafeLogFormatter` 是本 Spike 内已有的实验辅助实现。本任务直接复用它，没有新增生产接口或跨 Spike 共享模块。它先对调用方显式提供的 token 做精确替换，再按 UTF-8 字节数截断单条已格式化日志；截断标记计入上限，多字节字符的不完整尾部不会解码为替换字符。
- `spikes/spike-09-runner-reliability/tests/test_topic_03_security.py:13-85` 使用 topic-03 独立的合成 token，并检查完整 token 和三个独立片段均不出现在捕获日志中。普通消息和异常 traceback 共用同一脱敏边界；长 stdout 案例验证先脱敏后截断，Unicode 案例验证字节上限。
- 日志只写入测试内的 `StringIO`，失败断言使用固定消息，不打印原始日志或合成 token。测试没有读取真实凭据、环境变量或外部配置。
- `spikes/spike-09-runner-reliability/src/topic_03_concurrency.py:41-54` 已有异常边界：operation 或终态提交抛出异常时，只删除同一个仍未终止的内存上下文并唤醒等待者；已提交终态保留。本任务没有改变该实现。
- `spikes/spike-09-runner-reliability/tests/test_topic_03_concurrency.py:215-240` 覆盖 operation 异常和无效终态后的上下文清理及显式恢复；`:242-255` 覆盖超时已经提交后，迟到的 operation 异常不得删除或改写该终态。完整 discovery 会执行这些异常清理案例。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地动态观察，不是对真实 Specry runner 的观察。

1. 普通日志消息中的合成 token 和异常 traceback 中同一 token 均被替换；捕获输出出现两个脱敏标记，完整 token 及三个受检片段均未出现，异常类型仍可诊断。
2. 长 stdout 在脱敏后被截到 96 个 UTF-8 字节以内并带截断标记，所有受检凭据片段均未出现。固定 Unicode stdout 被截到 80 字节以内，带截断标记且没有 Unicode 替换字符。
3. operation 抛出异常或返回非终态值后，未提交上下文被清理，同一请求可配合合法 operation 显式恢复。另一案例中，`expire(now = 5)` 先提交 `timed_out`，随后 operation 抛出异常；快照仍保留唯一 `timed_out` 终态。
4. 专项命令实际运行 **3 项测试，0.001 秒，OK**：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_security.py' -v
```

5. 从仓库根目录直接运行指定完整命令，实际结果为 **Ran 124 tests in 1.153s，OK**。随后通过本地 `subprocess` 再次运行同一 discovery 命令并合并捕获 stdout/stderr，扫描本测试的完整合成 token 和三个独立片段，实际结果为：

```text
exit_code=0
synthetic_credential_fragments_found=0
Ran 124 tests in 1.205s
OK
```

上述耗时只是该次共享环境的测试报告，不是性能指标。测试只使用 Python 标准库和本地合成数据；未调用外部模型、付费 API 或公网服务。完整套件中的既有 adapter parity 测试仍只使用本地 CLI 子进程和回环 HTTP。

## 限制

- 脱敏只识别调用方事先提供的精确 token，不识别未知凭据、通用 `Bearer` 形态、编码后内容、被拆到多条日志中的 token 或其他敏感字段；它不是完整的 secrets 扫描器。
- 字节上限针对单条格式化日志，不是整个多记录日志流的总配额，也没有验证真实增量 stdout、管道背压、磁盘配额或跨进程聚合。主题 3 的 CLI/HTTP 正常 JSON 响应未被截断。
- 样本只有一个合成 token、固定上限和固定 Unicode 字符串，不能据此推断任意规模下的性能或内存上限。
- 异常清理只覆盖单进程内存上下文；没有创建或终止真实子进程，也没有验证 dispatch 到取消/收尾的端到端故障、进程崩溃、持久化恢复或多实例仲裁。这些不属于本任务已验证范围。
- 输出扫描只证明所检查的合成片段未进入本次完整命令的合并输出，不证明其他日志 handler、未采用该 formatter 的调用方或未来产品日志都不会泄漏。
- 复用 topic-01 的实验 formatter 只是避免在本 Spike 内复制相同原型，不构成跨主题生产依赖或已批准的全局日志抽象。

## 未验证假设

- 调用方能够在日志记录前提供完整且准确的 token 清单，这一前提尚未由真实配置或凭据生命周期验证。
- 单条日志字节上限及当前截断标记是否满足未来调用方的诊断需求，尚未裁决。
- 未终止上下文异常后删除并允许同键显式重调用，以及已提交超时在迟到异常后继续保留，是否符合未来幂等、取消与重试契约，仍是候选语义；本实验不批准自动重试策略。
- 当前内存异常边界能否扩展到真实子进程、外部资源或持久化状态，尚未验证。

## 复现

仅运行本任务的日志安全测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_security.py' -v
```

运行包含异常清理边界的 topic-03 并发测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_concurrency.py' -v
```

运行该 Spike 全套测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
