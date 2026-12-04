# 混合斜杠规范化：稳定诊断实验

本文只记录 Spike-07 任务 4.6 的可替换 Phase-0 合成实验。诊断码、字段结构、位置和排序规则不是已批准的 Specry 架构、生产 API 或长期诊断协议。

## 实验契约与来源

- `spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py` 新增 `diagnose_mixed_separator_path(path)`，与既有 `normalize_mixed_separators` 分离；诊断项固定包含 `code`、`path`、`offset` 和 `message`。
- NUL（`U+0000`）的实验错误码为 `nul_character`。每个 NUL 产生一项诊断，`path` 固定为 `"path"`，`offset` 是该字符在原始 Python 字符串中从零开始的 code point 偏移。
- `message` 以 `path[offset]` 开头，后接 `fixtures/混合斜杠规范化-invalid.json` 中定义的拒绝原因。结果显式按 `(offset, code, message)` 升序排列。
- 精确预期来自上述无效夹具和 `tests/test_混合斜杠规范化.py`；所有路径均为本地合成字符串，不访问文件系统或网络。

## 观察结果

- 无效夹具 `docs\draft/\0guide.md` 实际产生一项 `nul_character`：`path = "path"`、`offset = 11`，完整消息为 `path[11]: ` 后接夹具中的 `expected_rejection_reason`。测试比较完整字典，而非只检查错误码或消息子串。
- 合成输入 `\0docs\draft/\0guide\0.md` 实际依次产生三项 `nul_character`，偏移为 `0`、`12`、`18`。测试逐项精确比较错误码、字段位置、偏移和完整消息，并确认重复调用结果相同。
- 六个有效夹具案例继续满足既有规范化断言，且诊断列表均为空。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 72 tests in 0.807s` 和 `OK`；耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖 NUL 诊断和六个有效案例，不证明其他无效输入、真实项目路径分布或完整混合分隔符输入域均已得到诊断。
- 当前诊断不覆盖空串、长度上限或其他类型；这些边界不属于任务 4.6 的已验证范围。
- `normalize_mixed_separators` 仍只执行反斜杠替换，不会自动调用诊断函数或拒绝含 NUL 的输入；两个入口尚未整合成统一拒绝流程。
- 偏移是 Python 字符串的零基 code point 位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。
- 排序测试使用三个不同偏移，没有覆盖相同偏移下不同错误码或消息的次序；重复调用观察也不构成独立进程、不同 Python 版本或不同平台间的字节一致性证明。
- 当前 Linux 环境中的实验只做词法处理，不验证真实 POSIX/Windows 文件身份、路径存在性、仓库边界、符号链接或重解析点。

## 未验证假设

- 假设 `nul_character`、四字段结构和 `(offset, code, message)` 排序键足以为本 Spike 提供稳定合成诊断；其长期兼容性和真实调用方适用性尚未验证。
- 假设每个 NUL 分别报告并指向原始字符串位置适合本实验；未来应逐处报告还是聚合报告，以及转换后路径如何保留位置映射，仍未决定。
- 假设结构化诊断与规范化函数分离适合隔离本任务；未来应由规范化入口直接拒绝、返回联合结果还是保持分离，尚未验证。
- 独立规范化与既有成对比较器的 `mixed_separator` 拒绝如何组合仍是证据基线中的 U01；本实验不作长期策略选择。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是精确错误码、字段位置、完整可定位消息、稳定排序和完整测试套件通过；不要求固定耗时。
