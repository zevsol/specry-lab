# Unicode NFC 与 NFD 等价性：稳定诊断实验

本文只记录 Spike-07 任务 6.6 的可替换 Phase-0 合成实验。诊断码、字段结构、消息、位置和排序规则不是已批准的 Specry 架构、生产 API 或长期诊断协议。

## 实验契约与来源

- `spikes/spike-07-path-linter-portability/src/unicode_nfc_与_nfd_等价性.py:19` 新增 `diagnose_unicode_nfc_path(path, field="path")`，与既有 `normalize_unicode_nfc` 分离；诊断项固定包含 `code`、`path`、`offset` 和 `message`。
- NUL（`U+0000`）的实验错误码为 `nul_character`。每个 NUL 产生一项诊断，`path` 是调用方提供的字段名，默认值为 `"path"`；路径对可传入 `"left"` 或 `"right"`，避免把左侧缺陷误标为整个输入。
- `offset` 是 NUL 在原始 Python 字符串中从零开始的 Unicode code point 偏移。`message` 以 `field[offset]` 开头，后接包含相同字段和偏移的拒绝详情；无效夹具中的 `expected_rejection_reason` 是 `left[8]` 案例的精确详情。
- 结果显式按 `(offset, code, message)` 升序排列。精确预期来自 `fixtures/unicode-nfc-与-nfd-等价性-invalid.json` 和 `tests/test_unicode_nfc_与_nfd_等价性.py:62-109`；所有输入均为本地合成字符串，不访问文件系统或网络。

## 观察结果

- 无效夹具的 `left = "docs/caf\0e\u0301.txt"` 实际产生一项 `nul_character`：`path = "left"`、`offset = 8`，完整消息为 `left[8]: left 在从零开始的偏移 8 包含 NUL（U+0000），违反输入必须是非空、可按 UTF-8 编码且不含 NUL 的字符串这一候选约束。`。测试精确比较完整字典。
- 多缺陷合成输入 `"\0docs/cafe\u0301/\0guide\0.md"` 实际依次产生三项 `nul_character`，偏移为 `0`、`12`、`18`。测试逐项比较错误码、字段、偏移和完整消息，并确认两次调用结果相同。
- 六个有效路径对的 `left` 与 `right` 均返回空诊断列表；既有 NFC canonical、等价关系、重复调用和幂等性断言继续通过。诊断入口没有改写 `normalize_unicode_nfc` 的返回行为。
- 专项命令实际报告 `Ran 3 tests in 0.000s` 和 `OK`。指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 123 tests in 1.504s` 和 `OK`；耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖 NUL 诊断和六个有效路径对，不证明空串、非字符串、unpaired surrogate、长度上限或其他输入域边界已经得到处理。
- `normalize_unicode_nfc` 仍只执行 NFC，不会自动调用诊断函数或拒绝含 NUL 的输入；两个入口尚未整合成统一拒绝流程。
- 偏移是原始 Python 字符串的零基 code point 位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号、编辑器显示列或 NFC 输出位置；本实验没有建立规范化前后的偏移映射。
- 排序测试使用同一错误码和三个不同偏移，没有覆盖相同偏移下不同错误码或消息的次序；重复调用观察不构成独立进程、不同 Python/Unicode 数据库版本或不同平台间的字节一致性证明。
- 空诊断只表示该入口未发现 NUL，不表示路径有效、存在、可访问、位于仓库内或可安全使用；NFC canonical 相等也不证明真实文件系统身份相同或不存在名称碰撞。

## 未验证假设

- 假设 `nul_character`、四字段结构、调用方提供字段名和 `(offset, code, message)` 排序键足以为本 Spike 提供稳定合成诊断；其长期兼容性和真实调用方适用性尚未验证。
- 假设每个 NUL 分别报告并在详情中重复字段与偏移适合本实验；未来应逐处报告还是聚合报告、是否采用其他消息模板，仍未决定。
- 假设结构化诊断与 NFC 规范化函数分离适合隔离任务 6.6；未来应由规范化入口直接拒绝、返回联合结果还是保持分离，尚未验证。
- 证据基线中的 U01 仍未解决：NFC canonical 相同的原始路径应由哪一层判定为等价引用或重复碰撞、如何定位另一个成员，都不是本实验的既定结论。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_unicode_nfc_与_nfd_等价性.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是精确错误码、字段位置、完整可定位消息、稳定排序和完整测试套件通过；不要求固定耗时。
