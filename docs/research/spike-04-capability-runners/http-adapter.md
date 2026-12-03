# 任务 2.2：本地 HTTP 适配器

本文仅记录可替换 Spike 的探索结果，不代表已批准的 Specry 架构。

## 本次 HTTP 契约

`spikes/spike-04-capability-runners/http_adapter.py` 使用 Python 标准库提供 `create_server(port=0)`，固定绑定 `127.0.0.1`，默认由操作系统分配临时端口。处理 `POST /` 时，请求体是一个 JSON 值，响应为 JSON，Content-Type 为 `application/json; charset=utf-8`。

- 有效能力输入交给 `core.normalize_text`，返回核心结果和 HTTP `200 OK`。
- 核心能力返回校验失败时，原样返回其 `invalid_input` 结构化错误和 HTTP `400 Bad Request`。
- 请求体不是有效 JSON，或 Content-Length 无法解析时，返回适配器自身的 `invalid_json` 结构化错误和 HTTP `400 Bad Request`。
- 直接运行该模块会启动回环地址服务器；收到键盘中断后通过服务器上下文管理器关闭监听 socket。

JSON 语法错误响应为：

```json
{
  "ok": false,
  "error": {
    "code": "invalid_json",
    "issues": [
      {
        "path": "$",
        "code": "invalid_json",
        "message": "Expected request body to contain one valid JSON value."
      }
    ]
  }
}
```

## 观察结果

- HTTP 处理器直接导入并调用任务 1.1 的 `core.normalize_text`，没有复制文本规范化或字段校验逻辑。
- `tests/test_http_adapter.py` 仅向 `127.0.0.1` 的临时端口发送合成请求，分别检查有效输入、核心字段类型错误和 JSON 语法错误的 HTTP 状态、Content-Type 与完整 JSON 响应。
- 每个测试都注册清理函数，在 `finally` 中执行 `server_close()` 并等待服务线程退出；清理函数还断言线程已停止，并验证原回环端口已拒绝新连接。请求方连接也显式关闭。
- 2026-12-03 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-04-capability-runners/tests -v`：共运行 9 个测试，9 个通过，结果为 `OK`，耗时 0.083 秒。
- 测试过程未调用外部模型、付费 API 或公网服务，也未在 Spike 目录之外创建研究、原型或测试文件。

## 限制

- 本次只完成任务 2.2；未实现任务 2.3 的 CLI/HTTP 跨入口一致性测试，也未实现 MCP 传输、会话、工具发现或 MCP 兼容。
- 服务器是单线程、同步的本地原型，仅验证了短时回环请求，不适用于生产部署；未实现鉴权、TLS、请求体大小限制、超时管理或并发压力测试。
- 已验证的端点只有 `POST /`；其他路径、方法及意外服务端故障的结构化响应不在本次契约中。
- 核心校验失败与 JSON 语法失败都映射为 HTTP `400`，调用方需要读取 `error.code` 区分错误类别。
- 回环测试证明测试结束时的 socket 和线程清理，不代表长期运行、异常崩溃或外部终止场景下均能恢复资源。

## 未验证假设

- `200`/`400` 状态映射及核心响应信封是否适合未来所有 Specry HTTP 场景，尚未经过更广泛用例验证。
- CLI 与 HTTP 对相同夹具的结果和错误类别是否规范化等价，需要任务 2.3 单独验证，本任务不作结论。
- 简单 JSON 请求/响应是否足以覆盖真实能力的流式、大 payload 或长任务需求，尚未验证。
- 若未来增加 MCP 适配器，仍需定义工具名称与 schema、MCP 错误映射、传输和生命周期语义；这些条件尚未实现或验证。
- 该适配器契约是否应成为长期 Specry 接口，不在本 Spike 的结论范围内。
