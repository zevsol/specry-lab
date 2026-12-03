# topic-02：CLI/HTTP adapter parity

本文记录 Spike-09 任务 2.12 的可替换 Phase-0 本地合成证据。这里的 adapter、响应字段、退出码和 HTTP 状态映射均为实验原型，**不是已批准的 Specry 架构、生产 API 或传输契约**。

## 来源与合成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:38` 要求组合该主题与 CLI/HTTP 两个 adapter，并验证同一 synthetic request 的结果和 error code 一致。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,36-52` 要求结果确定、可由本地测试重放且无外部服务副作用。
- 主题处理器：`spikes/spike-09-runner-reliability/src/并发启动的串行与并行语义.py` 提供既有纯数据 `run_batch`，以离散 tick 生成 serial/parallel 逻辑时间线。
- 请求来源：`spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json` 提供固定种子的 5 次合成尝试。本任务只读取各尝试的 `run_id`，按当前序列位置补充 1、2、3 的循环 `duration_ticks`，组成同一批次分别以 `serial` 和 `parallel` 模式发送。
- 新增组合层：`src/topic_02_adapter.py` 调用 `run_batch`；`src/topic_02_cli.py` 从 stdin 读取一个 JSON 值；`src/topic_02_http.py` 在 `127.0.0.1` 的临时端口接收等价的 JSON POST。
- parity 测试：`tests/test_topic_02_adapter_parity.py` 对每个案例分别运行本地 CLI 子进程和 loopback HTTP 请求，比较完整逻辑结果及顶层 error code，并额外比较完整响应对象。

候选传输映射为：成功时 CLI 退出码 `0`、HTTP `200`；拒绝时 CLI 退出码 `1`、HTTP `400`。这些传输状态不同，不作为逻辑结果或 error code 的差异。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地观察。

1. 对固定序列构造的同一批次，`serial` 与 `parallel` 两个子案例均观察到 CLI/HTTP 的 `result` 完全一致，且都没有 error code；结果也与直接调用 `run_batch` 的纯数据输出一致。输出 run 顺序保持输入顺序，`max_in_flight` 分别为 `1` 和 `5`。
2. 对 `fixtures/并发启动的串行与并行语义-invalid.json` 中的同一未知模式请求，CLI/HTTP 的 `result` 完全一致，顶层 error code 均为 `CONCURRENT_START_UNKNOWN_MODE`，`error.issues` 均等于结果中的 diagnostics。
3. 对同一个截断 JSON 输入 `{"batch_id":`，CLI/HTTP 均返回 `invalid_json`，且都不包含 `result`。
4. 实际运行 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v`：**62 项测试，0.837 秒，OK**，没有失败、错误或跳过。其中本任务新增 3 项测试，其余 59 项为当前 Spike 的既有回归测试。耗时只是该次共享环境运行记录，不是性能指标。

所有输入均为本地合成数据；测试只启动本地 CLI 子进程和绑定 loopback 的临时 HTTP server，没有调用外部模型、付费 API 或公网服务。

## 限制

- parity 只证明这两条本地传输路径在当前合成案例中保持一致，不证明 `run_batch` 的主题语义正确；核心语义仍由其既有专项测试和夹具限定。
- 两个入口共享同一个 `topic_02_adapter.handle_request`，因此该实验不能发现共享组合层内部的语义错误，也不是两个独立实现的交叉验证。
- 固定序列中的 `planned_outcome`、`request_id`、`attempt` 和 `idempotency_key` 没有参与本次处理；没有执行计划中的取消、超时或重试，也没有验证幂等裁决、请求上下文隔离或终态唯一性。
- serial/parallel 结果只是离散 tick 的纯数据时间线，没有真实并发、线程调度、队列、进程、时钟、资源上限或性能含义。
- HTTP 验证仅覆盖本机临时 server 的单次顺序 POST；未验证真实部署中的连接复用、并发请求、代理、认证、TLS、背压或网络故障。 malformed JSON 案例也只覆盖一个截断对象，不代表所有解析错误。
- 62 项通过是当前检出与该次本地环境的观察，不构成跨 Python 版本、其他操作系统或真实 runner 的兼容性声明。

## 未验证假设

- “CLI 与 HTTP 共用一个应用组合层”是否适合作为长期 Specry 结构尚未验证；本任务不据此提出生产架构决策。
- 成功/拒绝到 CLI 退出码和 HTTP 状态的候选映射是否符合未来调用方契约尚未验证。
- 后续加入并发请求、截止时间竞态、重复 idempotency key 和实际故障注入后，两个 adapter 能否继续保持结果与 error code 一致，需要在对应任务中单独验证。
- 将固定请求序列的 `run_id` 直接转换为批次输入是否足以覆盖后续主题组合场景尚未验证；当前样本不能代表真实请求分布。

## 复现命令

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_02_adapter_parity.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
