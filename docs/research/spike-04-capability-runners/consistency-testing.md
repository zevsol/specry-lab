# 任务 2.3：CLI/HTTP 一致性测试

本文仅记录可替换 Spike 的探索结果，不代表已批准的 Specry 架构。

## 测试方法

`spikes/spike-04-capability-runners/tests/test_consistency.py` 使用同一组合成 JSON 请求体分别调用真实 CLI 子进程和绑定 `127.0.0.1` 临时端口的 HTTP 适配器。能力夹具覆盖有效文本、全空白文本、错误文本类型、缺少文本字段和非对象请求；另一个用例向两个入口提交相同的 malformed JSON。

跨入口比较前，测试将响应规范化为以下纯数据：

- 成功时只保留 `result`，包括 `normalized_text` 和 `character_count`。
- 失败时只保留 `error.code`，以及每个 issue 的 `path` 和 `code`。
- 不比较 CLI 退出码与 HTTP 状态，也不把响应消息、JSON 序列化格式或响应头纳入跨入口等价数据。两个入口的失败状态仍分别按各自契约断言。
- 每个夹具除断言两个入口的规范化数据相等外，还断言其等于该夹具预期的规范化数据，避免仅以共同错误通过测试。

无效 JSON 在两个入口中的消息分别引用 stdin 和 request body；测试只要求其稳定错误类别 `invalid_json`、issue 路径 `$` 和 issue 类别 `invalid_json` 一致，不要求传输相关消息逐字相同。

## 观察结果

- 两个新增测试均使用相同请求体驱动 CLI 与 HTTP，不调用外部模型、付费 API 或公网服务。
- 五组有效/无效能力夹具的规范化能力结果或核心错误类别均一致；malformed JSON 的规范化适配器错误类别也一致。
- 每个 HTTP 测试都通过清理函数关闭监听 socket、等待服务线程结束，并断言临时回环端口拒绝后续连接。
- 2026-12-03 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-04-capability-runners/tests -v`：共运行 11 个测试，11 个通过，结果为 `OK`，耗时 0.244 秒。
- 本次没有修改核心能力、CLI、HTTP 适配器、OpenSpec 产物或任务勾选状态。

## 限制

- 测试证明的是当前小型纯函数及所列夹具的可观察一致性，不证明任意能力、任意输入或未来适配器都自动保持一致。
- 错误等价只覆盖稳定错误码和 issue 类别，不要求适合具体传输的用户消息相同；消息内容和本地化策略未作跨入口验证。
- HTTP 验证仅限本地、同步、单线程 JSON 请求；未验证并发、流式输入、大请求、长任务、鉴权或生产部署。
- 本 Spike 未实现或验证 MCP 传输、会话、工具发现、工具 schema 或 MCP 错误映射，也不具备 MCP 兼容性结论。

## 未验证假设

- `error.code` 与 issue 的 `path`/`code` 是否足以作为未来所有 Shell 的稳定错误语义，尚未验证。
- 忽略传输相关消息是否符合真实调用方对诊断信息的一致性或可本地化需求，尚未验证。
- 当前合成夹具是否代表未来 Specry 能力的 Unicode、大 payload、状态依赖和意外故障场景，尚未验证。
- 当前规范化方式及响应信封是否应成为长期 Specry 接口，不在本 Spike 的结论范围内。
