# topic-03：CLI/HTTP adapter parity

本文记录 Spike-09 任务 3.12 的可替换 Phase-0 本地合成证据。这里的 adapter、响应字段、退出码、HTTP 状态和幂等裁决均为实验原型，**不是已批准的 Specry 架构、生产 API、传输契约或重试策略**。“执行”只表示纯数据处理器返回 `executed`，不代表真实 runner 已运行任务。

## 来源与合成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:59` 要求组合“幂等请求键”与 CLI/HTTP 两个 adapter，并验证同一 synthetic request 的结果和 error code 一致。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,36-52` 要求结果确定、可由本地测试重放且无外部服务副作用。
- 主题处理器：`spikes/spike-09-runner-reliability/src/幂等请求键.py` 提供既有 `process_requests`。每次调用建立独立的进程内字典，完全相等的同键请求重放首次响应，同键不同请求返回 `IDEMPOTENCY_KEY_CONFLICT`。
- 请求来源：`spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json` 提供固定种子的 4 个逻辑请求和 5 次计划尝试，覆盖成功、取消、超时及一次同键新 attempt。
- 新增组合层：`src/topic_03_adapter.py` 调用 `process_requests`；`src/topic_03_cli.py` 从 stdin 读取一个 JSON 值；`src/topic_03_http.py` 在 `127.0.0.1` 的临时端口接收等价的 JSON POST。
- parity 测试：`tests/test_topic_03_adapter_parity.py` 对每个案例分别运行本地 CLI 子进程和 loopback HTTP 请求，比较 `result`、顶层 error code 以及完整响应对象；成功与冲突结果还分别与直接调用 `process_requests` 的纯数据输出比较。

候选传输映射为：成功时 CLI 退出码 `0`、HTTP `200`；拒绝时 CLI 退出码 `1`、HTTP `400`。两种传输状态不要求彼此相等，parity 的验收对象是逻辑结果和 error code。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地观察。

1. 固定序列中的每个 synthetic request 都与自身的一个完整副本组成两项批次。五个子案例中，CLI/HTTP 的完整响应一致，也都等于直接调用 `process_requests` 的结果；两项依次为 `executed`、`replayed`，`execution_count = 1`，响应中的 `outcome` 保留对应 `planned_outcome`，且没有 error code。取消和超时在这里只是合成结果字段。
2. 将固定序列的 5 次尝试作为同一批次发送时，CLI/HTTP 的 `result` 完全一致，顶层 error code 均为 `IDEMPOTENCY_KEY_CONFLICT`。诊断定位到 `input.requests[3].attempt`，`results` 为空、`execution_count = 0`，`error.issues` 等于结果中的 diagnostics。这仅保留并验证当前完全请求相等处理器的既有行为，不裁决同键新 attempt 是否应被拒绝。
3. 对同一个截断 JSON 输入 `{"fixture_id":`，CLI/HTTP 均返回 `invalid_json`，且都不包含 `result`。
4. 对包含 `合成幂等键-α-🙂` 的请求及完整副本，两个 adapter 均逐字符保留该键，并返回等值的首次响应与重放响应。
5. 专项命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_adapter_parity.py' -v` 实际运行 **4 项测试，0.166 秒，OK**。
6. 完整命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 实际运行 **108 项测试，1.090 秒，OK**，没有失败、错误或跳过。其中本任务新增 4 项，其余 104 项是当前 Spike 的既有回归测试。耗时只是该次共享环境运行记录，不是性能指标。

所有输入均为本地合成数据；测试只启动本地 CLI 子进程和绑定 loopback 的临时 HTTP server，没有调用外部模型、付费 API 或公网服务。

## 限制

- parity 只证明这两条本地传输路径在当前合成案例中保持一致，不证明 `process_requests` 的幂等语义正确；核心语义仍由其既有专项测试和夹具限定。
- 两个入口共享同一个 `topic_03_adapter.handle_request`，因此该实验不能发现共享组合层内部的语义错误，也不是两个独立实现的交叉验证。
- 完全重放只发生在单次 `process_requests` 调用的批次内。每个 CLI/HTTP 请求都重新建立核心状态，没有跨调用、跨进程或跨 adapter 的持久化去重。
- 逐条成功实验把同键新 attempt 与其他尝试隔离；完整序列仍因该 attempt 被拒绝。因此这些结果不证明合法重试、首次超时后的恢复、重放首次终态或自动重试行为。
- `planned_outcome` 仅映射为合成 `outcome`，没有真实取消、实际超时、子进程、时钟、终态仲裁或外部副作用。
- HTTP 验证仅覆盖本机临时 server 的顺序 POST；未验证连接复用、并发请求、代理、认证、TLS、背压或网络故障。malformed JSON 和 Unicode 各只有一个固定样本，不代表完整解析或规范化契约。
- 108 项通过是当前检出与该次本地环境的观察，不构成跨 Python 版本、其他操作系统或真实 runner 的兼容性声明。

## 未验证假设

- “CLI 与 HTTP 共用一个应用组合层”是否适合作为长期 Specry 结构尚未验证；本任务不据此提出生产架构决策。
- 成功/拒绝到 CLI 退出码和 HTTP 状态的候选映射是否符合未来调用方契约尚未验证。
- 完整请求相等是否应作为幂等指纹，以及同键新 attempt 应重放、重新执行还是被拒绝，仍未验证或批准。
- 后续加入并发请求、持久化、截止时间竞态和实际故障注入后，两个 adapter 能否继续保持结果与 error code 一致，需要在对应任务中单独验证。
- 当前固定样本及完全重放构造是否代表真实调用方和请求分布尚未验证，不能用于推断可靠性或性能。

## 复现命令

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_adapter_parity.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
