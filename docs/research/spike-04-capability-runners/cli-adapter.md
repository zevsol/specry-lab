# 任务 2.1：JSON CLI 适配器

本文仅记录可替换 Spike 的探索结果，不代表已批准的 Specry 架构。

## 本次 CLI 契约

`spikes/spike-04-capability-runners/cli.py` 从标准输入读取一个 JSON 值，向标准输出写入一个 JSON 响应对象及换行符，不读取仓库文件或调用外部服务。

- 成功响应为 `{"ok": true, "result": ...}`，进程退出码为 `0`。
- 核心能力校验失败时，原样输出核心的 `invalid_input` 结构化错误，进程退出码为 `1`。
- 输入不是有效 JSON 时，输出 `invalid_json` 结构化错误，其 issue 的 `path` 为 `$`、`code` 为 `invalid_json`，进程退出码为 `1`。
- 上述已处理结果均通过标准输出返回 JSON，标准错误输出为空；调用方需要区分失败类别时可读取响应中的 `error.code`。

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
        "message": "Expected stdin to contain one valid JSON value."
      }
    ]
  }
}
```

## 观察结果

- CLI 直接导入并调用任务 1.1 的 `core.normalize_text`，没有复制文本规范化或字段校验逻辑。
- `tests/test_cli.py` 通过真实子进程运行 CLI，仅使用合成数据，分别检查有效输入、核心字段类型错误和 JSON 语法错误的退出码、标准输出 JSON 与空标准错误输出。
- 有效输入与核心校验失败测试证明两种核心结果分别映射为退出码 `0` 和 `1`；额外的语法错误测试固定了适配器自身的失败行为。
- 2026-12-03 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-04-capability-runners/tests -v`：共运行 6 个测试，6 个通过，结果为 `OK`，耗时 0.069 秒。

## 限制

- 本次只完成任务 2.1；未实现 HTTP 或 MCP，也未验证 CLI 与 HTTP 的结果或错误一致性。
- 输入模型是读取到 EOF 的单个 JSON 值，不支持流式请求、一次处理多个请求或输入大小限制。
- 稳定退出行为仅覆盖核心返回的结构化失败和 JSON 解码失败；未为输出写入失败、解释器异常等意外故障定义结构化映射。
- 所有已处理失败共用退出码 `1`，进程退出码本身不区分 JSON 语法错误与核心校验错误。
- 这是同步、短生命周期的本地原型，未验证长期运行进程、并发或生产级命令行参数体验。

## 未验证假设

- `0`/`1` 退出语义是否满足未来所有 Specry CLI 场景，尚未经过更广泛用例验证。
- 核心响应信封直接作为 CLI 输出是否适合未来 HTTP 或 MCP 适配器，尚未通过跨入口测试验证。
- 单个 JSON 文档的标准输入/标准输出模型是否足以覆盖真实能力的流式或大 payload 需求，尚未验证。
- 该适配器契约是否应成为长期 Specry 接口，不在本 Spike 的结论范围内。
