# URL percent escape 解码策略：稳定诊断实验

本文只记录 Spike-07 任务 5.6 的可替换 Phase-0 合成实验。诊断码、字段结构、消息、位置和排序规则不是已批准的 Specry 架构、生产 API、URL 标准或长期诊断协议。

## 实验契约与来源

- `spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py` 新增 `diagnose_url_percent_escape_path(path)`，与既有单次解码入口 `decode_url_percent_escapes` 分离；诊断项固定包含 `code`、`path`、`offset` 和 `message`。
- `path` 固定为 `"path"`；`offset` 是原始 Python 字符串中从零开始的 code point 偏移；`message` 固定为 `path[offset]: ` 后接稳定详情。
- `malformed_percent_encoding` 指向畸形 escape 的 `%`；`encoded_separator` 指向解码为 `/` 或 `\` 的 escape 的 `%`；`invalid_percent_utf8` 通过字节来源表指向严格 UTF-8 解码失败对应的原始 `%`。
- 扫描可以收集多个畸形 escape 和编码分隔符，并按 `(offset, code, message)` 升序返回。存在这些词法诊断时不继续产生 UTF-8 诊断，避免在无效词法输入上增加级联结果；没有词法诊断时只报告首个 UTF-8 解码错误。
- 精确预期来自 `fixtures/url-percent-escape-解码策略-invalid.json` 和 `tests/test_url_percent_escape_解码策略.py`。夹具中的 `expected_rejection_reason` 仍是描述性拒绝原因；结构化诊断的 `message` 使用原型中固定的通用详情，而不是把该夹具文本当作消息模板。

## 观察结果

- 无效夹具 `docs/bad%2.txt` 实际产生一项 `malformed_percent_encoding`：`path = "path"`、`offset = 8`，完整消息为 `path[8]: percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。`。测试精确比较完整字典。
- 合成输入 `docs/%FF.txt`、`docs%2Fguide.md` 和 `docs%5cguide.md` 分别产生 `invalid_percent_utf8 / offset = 5`、`encoded_separator / offset = 4` 和 `encoded_separator / offset = 4`；测试同时精确断言字段位置与完整消息。
- 多缺陷合成输入 `docs%2Fbad%2.txt%5c` 实际依次产生 `encoded_separator / offset = 4`、`malformed_percent_encoding / offset = 10`、`encoded_separator / offset = 16`。测试逐项比较三项完整字典，并确认重复调用结果相同。
- 五个有效夹具案例继续逐字匹配既有解码结果，重复调用一致，且诊断列表均为空。
- 专项命令实际报告 `Ran 4 tests in 0.000s` 和 `OK`。指定完整命令实际报告 `Ran 98 tests in 1.085s` 和 `OK`；耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖三类拒绝、一个多缺陷输入和五个有效案例，不证明完整 URL 或路径输入域、真实项目路径分布及其他边界均已得到诊断。
- 词法诊断存在时不会报告同一输入中的无效 UTF-8；没有词法诊断时也只报告首个 UTF-8 错误。因此本函数不是全部缺陷的完备枚举器。
- 排序测试覆盖不同偏移和两个错误码，但没有覆盖相同偏移下不同错误码或消息的次序；重复调用观察不构成独立进程、不同 Python 版本或不同平台间的字节一致性证明。
- `offset` 是 Python 字符串位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。原始 Unicode 与 percent escape 混合时也没有提供其他坐标系映射。
- `decode_url_percent_escapes` 仍保持首个错误即抛出的独立入口，不会自动返回诊断列表；两个入口的多缺陷报告策略不同，尚未整合成统一生产拒绝流程。
- 空串、非字符串、unpaired surrogate、NUL 和长度上限不属于本任务的已验证范围；双重编码、dot segment、Unicode normalization、mixed separator 和仓库边界也未在此裁决。
- 成功或空诊断只表示此词法实验未报告上述缺陷，不表示 URL 完整有效、路径存在、可访问、位于仓库内或可安全使用。

## 未验证假设

- 假设三个既有候选错误码、四字段结构、`path[offset]` 消息前缀和 `(offset, code, message)` 排序键足以为本 Spike 提供稳定合成诊断；其长期兼容性和真实调用方适用性尚未验证。
- 假设在词法错误后抑制 UTF-8 级联诊断适合本实验；未来应报告全部独立错误、保持阶段优先级还是采用其他策略，仍未决定。
- 假设结构化诊断与单次解码函数分离适合隔离任务 5.6；未来应由解码入口抛出、返回联合结果还是保持分离，尚未验证。
- 严格 UTF-8、拒绝编码分隔符、单次解码和原始 `%` 定位仍是候选实验策略，不构成 RFC 3986 完整符合性、安全政策或跨 Spike 协议。
- 基线中的 U01 双编码检测责任仍未解决；本实验没有把一次解码后的 `%HH` 外形文本分类为允许或拒绝。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_url_percent_escape_解码策略.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是精确错误码、字段位置、完整可定位消息、稳定排序和完整测试套件通过；不要求固定耗时。
