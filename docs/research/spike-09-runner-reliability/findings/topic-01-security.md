# topic-01：日志脱敏、stdout 截断与异常清理

本文只记录 Spike-09 任务 1.16 的可替换 Phase-0 合成实验，不批准 Specry 的生产日志、资源限制、异常恢复或 runner 架构。

## 候选契约与实验入口

- `spikes/spike-09-runner-reliability/src/topic_01_security.py:8-35` 定义 `SafeLogFormatter`。它先对调用方显式提供的 token 做精确替换，再按 UTF-8 字节数截断单条已格式化日志；截断标记包含在上限内，多字节字符边界使用忽略不完整后缀的方式处理。
- 脱敏发生在 `logging.Formatter` 完成消息和异常 traceback 渲染之后，因此同一个合成 token 出现在普通消息或异常文本中时都走同一边界。先脱敏再截断，避免截断后的 token 尾部或头部作为明文残留。
- `spikes/spike-09-runner-reliability/src/topic_01_concurrency.py:20-49` 将 operation 执行和终态提交放入同一异常清理边界。异常时只删除同一个仍未终止的内存上下文并唤醒等待者；已经提交的终态保留。
- `tests/test_topic_01_security.py:51-84` 使用一个命名 `SYNTHETIC_TOKEN` 及其四个片段，覆盖普通消息、异常 traceback、跨截断边界和 Unicode stdout。日志只写入测试内的 `StringIO`，失败断言不打印原始日志或 token。
- `tests/test_topic_01_concurrency.py:194-235` 覆盖 operation 异常、终态提交校验异常、同键恢复，以及超时终态提交后迟到的 operation 异常。

## 观察结果

### 静态观察与预期失败

- 修改前没有日志脱敏或 stdout 字节上限实现；CLI 的 JSON stdout 与本次实验的单条日志格式化是不同边界，本任务没有截断 CLI 协议响应。
- 修改前的 `execute` 只捕获 operation 自身抛出的异常，未覆盖 `_commit_locked` 的校验异常。
- 只加入异常清理测试、尚未修正实现时，运行 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_01_concurrency.py' -v`：实际执行 6 个测试，`COMMIT-EXCEPTION` 子案例按预期失败，快照中遗留 `terminal_state: None` 的上下文；operation 异常子案例通过。这个失败是开发中观察，不是最终套件结果。

### 最终动态观察

从仓库根目录实际运行：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

实际结果为 **Ran 41 tests，OK**，无失败、错误或跳过。相较本任务开始前实际运行的 36 个通过测试，新增 3 个日志安全测试和 2 个异常清理测试；既有测试继续通过。

另一次通过本地 `subprocess` 运行同一 discovery 命令并合并捕获 stdout/stderr，扫描测试使用的完整合成 token 和三个独立片段，实际结果为：

```text
exit_code=0
synthetic_credential_fragments_found=0
Ran 41 tests in 0.455s
OK
```

测试只使用 Python 标准库和本地合成数据；未调用外部模型、付费 API 或公网服务。全套既有 adapter parity 测试仍只使用本地回环 HTTP。

## 复现

运行上述完整 discovery 命令即可重放全部断言。三个日志安全测试在内存中检查所有合成凭据片段均不存在，并分别检查两个脱敏位置、截断标记、UTF-8 字节上限和不产生替换字符；两个异常测试检查未终止上下文被清理、同键请求可恢复，以及已提交超时不会被迟到异常删除。

## 限制

- 脱敏只识别调用方事先提供的精确 token，不识别未知凭据、通用 `Bearer` 形态、编码后内容、被拆到多条日志中的 token 或其他敏感字段；它不是完整的 secrets 扫描器。
- 字节上限针对单条格式化日志，不是整个多记录日志流的总配额，也没有验证真实增量 stdout、管道背压、磁盘配额或跨进程聚合。CLI/HTTP 的正常 JSON 响应未被截断。
- 样本只有一个合成 token、固定上限和固定 Unicode 字符串，不能据此推断任意规模下的性能或内存上限。
- 异常清理只覆盖单进程内存上下文；没有创建或终止真实子进程，也没有验证 dispatch 到取消/收尾的端到端故障、进程崩溃、持久化恢复或多实例仲裁。
- 测试证明所检查的合成片段未进入本次捕获输出，不证明其他日志 handler、未采用该 formatter 的调用方或未来产品日志都不会泄漏。

## 未验证假设

- 调用方能够在日志记录前提供完整且准确的 token 清单，这一前提尚未由真实配置或凭据生命周期验证。
- 单条日志字节上限及当前截断标记是否满足未来调用方的诊断需求，尚未裁决。
- 未终止上下文异常后删除并允许同键重新执行，是否符合未来幂等与重试契约，仍是候选语义；本实验不批准自动重试策略。
