# 任务 1.1：纯数据能力契约

本文仅记录可替换 Spike 的探索结果，不代表已批准的 Specry 架构。

## 本次契约

`spikes/spike-04-capability-runners/core.py` 提供 `normalize_text(request)`：

- 输入是普通字典，必须包含字符串字段 `text`。
- 成功时返回 `{"ok": True, "result": {"normalized_text": str, "character_count": int}}`。
- 空白规范化使用 Python 标准库的 `str.split()` 与 `" ".join(...)`；`character_count` 是规范化后字符串的 `len()`。
- 校验失败时返回 `{"ok": False, "error": {"code": "invalid_input", "issues": [...]}}`。每个 issue 包含字段路径、稳定问题代码和消息。
- 额外输入字段目前被忽略。

## 观察结果

- 核心函数只接收并返回字典、字符串、整数和布尔值，没有 CLI 或 HTTP 请求/响应对象，也没有导入任何 Shell 适配器。
- 核心逻辑不读写文件、不调用网络、外部模型或付费 API；测试仅使用合成文本。
- `tests/test_core.py` 只导入核心模块，覆盖一个有效规范化案例、一个全空白边界案例和一个字段类型错误的完整结构化响应。
- 2026-12-03 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-04-capability-runners/tests -v`：共运行 3 个测试，3 个通过，结果为 `OK`。

## 限制

- 本次只完成任务 1.1；未实现或验证 CLI、HTTP、MCP，也未验证跨入口结果或错误一致性。
- 校验仅覆盖请求对象类型、必需字段和 `text` 的字符串类型；没有长度限制或业务级文本规则。
- `len()` 统计 Python Unicode 码点，不等同于 UTF-8 字节数或用户感知字素簇数量。
- 这些是小型内存原型的结果，不能证明其适用于有文件系统状态或外部依赖的真实能力。

## 未验证假设

- 成功/失败字典信封及 `invalid_input` 错误结构是否足以简化未来适配器，尚未通过适配器测试验证。
- 忽略额外字段是否符合未来版本演进需求，尚未验证。
- Python 的空白与字符计数语义是否符合真实 Specry 能力需求，尚未验证。
- 该契约是否应成为长期 Specry 接口，不在本 Spike 的结论范围内。
