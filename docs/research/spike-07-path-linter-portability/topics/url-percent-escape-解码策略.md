# URL percent escape 解码策略：证据基线

本文只建立 Spike-07 任务 5.1 的可替换 Phase-0 研究基线。下文的输入/输出契约和验收结果是后续原型的**候选预期**，不是既有独立实现观察，也不是已批准的 Specry 架构、生产 API、URL 标准、仓库安全策略或真实文件系统行为。

## Evidence

### 仓库来源与直接观察

| 来源路径 | 可复核的仓库观察 | 对本主题的证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-43` | 既有私有 `_canonicalize` 从左到右扫描原始字符串；每个 `%` 后必须恰好有两个十六进制数字，否则产生 `malformed_percent_encoding`。它把 `%HH` 转成一个 octet，把其他字符按 UTF-8 编码后加入同一字节序列，并记录每个字节对应的原始字符串位置。 | 这是成对比较器内部的组合步骤，不是可独立调用的 URL 解码 API；原始非 `%` 字符经 UTF-8 往返保留，不表示已完成 URL、路径或仓库边界验证。 |
| `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:28-37,45-52` | octet 为 `0x2F` 或 `0x5C` 时，现有代码在完整 UTF-8 解码前以 `encoded_separator` 拒绝；扫描结束后严格按 UTF-8 解码，失败时产生 `invalid_percent_utf8`，并用字节来源映射到原始 `%` 的偏移。 | 可证明该私有实验采用严格 UTF-8 和编码分隔符拒绝；不能证明其他字符集、NUL、全部保留字符或所有错误优先级已有稳定契约。 |
| `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:18-43,54-67` | 扫描只推进原始输入，不会对解码结果再次扫描；完整解码后才检查 mixed separator、执行 NFC，并把反斜杠替换为 `/`。 | 现有顺序是“单次 percent decode → mixed-separator 检查 → NFC → 分隔符替换”。它不能证明单次解码对其他调用方足够，也不能把后续组合行为归给独立解码器。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json:5-68`<br>`spikes/spike-07-path-linter-portability/tests/test_topic_01_pairwise_boundaries.py:16-49,51-65` | 既有八对合成输入中有四对覆盖 percent 边界：`caf%C3%A9` 与 `café` 等价，`bad%2` 为畸形编码，`%FF` 为无效 UTF-8，`%2F` 为编码分隔符；测试逐字段比较完整结果、重复调用并检查诊断成员和偏移。 | 这些源码与固定预期是可定位的仓库证据，不是本任务新运行的测试；覆盖属于成对比较，不是单路径解码器的独立验收。 |
| `docs/research/spike-07-path-linter-portability/findings/topic-01-pairwise-boundaries.md:23-42,44-60` | 前序研究记录了上述四类的实际合成观察，并明确把双重编码、编码后的 dot segment、NUL、其他字符集和完整保留字符规则列为未覆盖范围；严格 UTF-8 与编码分隔符拒绝仍标为候选假设。 | 这是已有实验报告及其自我限制，不能升级为 RFC 3986 符合性、真实路径分布、安全性或长期默认策略的证明。 |
| `docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md:20-39` | 独立混合斜杠候选函数明确不执行 percent decoding；其 U01 尚未决定解码、Unicode normalization、混合分隔符处理、诊断和仓库边界检查的组合顺序及原始位置映射。 | 该来源本身是候选契约和未知项，不是本主题实现；它说明不能把两个独立实验 silently 合并成一个已批准管线。 |
| `docs/research/spike-05-integration-map/evidence-inventory.md:214-224` | OPEN-X04 记录 Phase-0 语义路径与 Spike-02 之间没有共同解析、转义、归一化或改名协议。 | 本基线不能宣称补齐了跨 Spike 协议，也不能从任一既有路径类型反推解码责任已经分配。 |
| `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` | 当前 change 要求本地命名合成夹具、稳定且可定位的失败诊断、清晰证据边界、可运行本地测试和无外部副作用。 | 契约规定后续证据质量，不预先批准 UTF-8、单次解码、分隔符拒绝或任何具体诊断成为生产策略。 |

### 候选输入/输出契约（尚未实现）

本主题先隔离一个纯词法函数 `D(path)`，不修改既有私有 `_canonicalize`，不接入成对比较、Unicode normalization、mixed-separator 处理、dot-segment 归一化或仓库边界检查，也不访问文件系统或网络。

**输入**

- `path` 是一个非空、可按 UTF-8 编码的 Python 字符串；可以包含原始 Unicode 字符、`/`、`\`、`+`、`.` 和 `%`。非字符串、空串、unpaired surrogate、NUL 与长度上限的专项策略不在本基线中定义。
- 每个 `%` 都必须后随恰好两个 ASCII 十六进制数字；十六进制字母大小写等价。原始裸 `%` 不允许直接保留。
- 本契约只处理字符串中的 percent escape，不解析 URL scheme、authority、query 或 fragment，也不把 `+` 当作 form encoding 的空格。

**处理与输出**

1. 从左到右扫描原始输入。普通字符按 UTF-8 编码后加入字节序列；每个合法 `%HH` 加入值为 `HH` 的一个字节，并记录其原始 `%` 的 Python 字符串偏移。
2. 扫描时遇到畸形 `%` 立即失败，候选 `code == "malformed_percent_encoding"`，`offset` 指向该 `%`。遇到解码值为 `/`（`0x2F`）或 `\`（`0x5C`）的 escape 立即失败，候选 `code == "encoded_separator"`，`offset` 同样指向该 `%`。
3. 扫描完成后，把完整字节序列按严格 UTF-8 解码。失败时候选 `code == "invalid_percent_utf8"`，`offset` 通过字节来源表指向导致失败的 percent escape 的原始 `%`；不使用 replacement character，也不进行 Latin-1 等回退解码。
4. 成功时只返回解码后的字符串，不返回部分结果，也不附带 `allow`/`reject` 或等价裁决。失败时抛出带 `code` 和 `offset` 的候选解码异常，不暴露部分解码字符串；稳定消息格式留给任务 5.6。
5. 只解码一次。普通字符、解码所得的 `+`、dot segment、原始分隔符及解码所得的 `%HH` 外形文本都不在本函数内继续分类或再次解码；本函数也不执行 NFC、大小写折叠或斜杠替换。
6. 同一输入重复调用必须得到相同输出或相同 `code`/`offset`。`D` 不承诺幂等：一次解码所得文本若再次作为输入，仍须重新适用上述规则。

## Unknown

**U01：单次解码后仍呈 `%HH` 外形的文本，是否需要一个明确的双编码检测层，以及该层与后续路径处理如何组合？**

既有私有实现只扫描原始输入，因此 `docs/%252Fguide.md` 的候选一次解码结果是 `docs/%2Fguide.md`；若另一个组件再次解码，它会遇到本基线拒绝的编码分隔符。`docs/research/spike-07-path-linter-portability/findings/topic-01-pairwise-boundaries.md:44-60` 明确没有把双重编码列为已处理范围，`docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md:35-39` 也尚未决定各转换层与诊断的组合责任。仓库证据尚未回答：应把一次解码后的 `%HH` 外形文本仅作为普通字符、额外拒绝潜在双编码，还是采用其他显式检测；检测应发生在哪一层、使用何种诊断和原始位置，以及如何避免不同调用方重复解码，均未定义。本基线只选择可判定的单次解码用于隔离实验，不替后续任务决定长期策略。

## Acceptance

以下全部是本地合成、可精确判定的**候选预期例**，不是已运行结果。偏移是从零开始的原始 Python 字符串索引；拒绝例必须同时匹配 `code` 和 `offset`，且不得返回部分 `decoded` 字符串。

| 案例 ID | 输入 `path` | 候选精确结果 | 判定要点 |
| --- | --- | --- | --- |
| `utf8-multibyte` | `docs/caf%C3%A9.txt` | 返回 `docs/café.txt` | 两个连续 escape 组成一个 UTF-8 `é`，不逐字节映射为两个 Unicode 字符。 |
| `ascii-space-and-literal-plus` | `docs/a+b%20c.txt` | 返回 `docs/a+b c.txt` | `%20` 解码为空格；原始 `+` 逐字保留，不采用 form 的 `+` 转空格规则。 |
| `plain-unicode-unchanged` | `共享/café.txt` | 返回 `共享/café.txt` | 无 escape 时逐字不变，不执行 NFC/NFD 等价转换。 |
| `encoded-dot-segment-decoded-only` | `docs/%2E%2E/guide.md` | 返回 `docs/../guide.md` | 只完成一次解码，不消解或允许该 dot segment；输出不是仓库边界通过结论。 |
| `double-encoded-separator-one-pass` | `docs/%252Fguide.md` | 返回 `docs/%2Fguide.md` | `%25` 只解码为字面 `%`，原始后续 `2F` 保留；本次结果不是 `/`，并暴露 U01。 |
| `malformed-short-escape` | `docs/bad%2.txt` | 拒绝：`malformed_percent_encoding`，`offset = 8` | `%` 后不足两个十六进制数字，位置指向原始 `%`。 |
| `invalid-percent-utf8` | `docs/%FF.txt` | 拒绝：`invalid_percent_utf8`，`offset = 5` | `0xFF` 不是有效 UTF-8 序列，不回退为 `ÿ` 或替换字符。 |
| `encoded-posix-separator` | `docs%2Fguide.md` | 拒绝：`encoded_separator`，`offset = 4` | 不把编码 `/` 引入路径分段。 |
| `encoded-windows-separator-lowercase-hex` | `docs%5cguide.md` | 拒绝：`encoded_separator`，`offset = 4` | 小写十六进制同样识别为编码反斜杠。 |

判定通过的条件是：五个成功例逐字相等，四个拒绝例的 `code`、`offset` 和无部分输出断言全部满足，九例重复调用结果一致。不得对九例统一增加幂等性断言；任一差异均可定位到具体案例 ID。上述例子只使用字面量合成数据，不调用外部服务，也不依赖真实文件或目录。

## 限制

- 本任务只阅读仓库材料并建立候选契约；尚未创建或运行本主题的 Spike-07 原型、夹具或单元测试，因此没有新的实现观察或测试通过声明。
- 既有实现是成对比较器的私有组合函数；引用其源码和既有测试不等于本候选 `D` 已实现，也不等于本任务重跑了前序测试。
- 样本数量小且为人工构造，不能代表真实项目路径分布、URI/RFC 3986 完整符合性、误报率、安全性或跨平台文件系统行为。
- 解码所得 dot segment、残余 `%HH` 外形文本、原始 mixed separator、Unicode normalization、大小写、NUL 和其他控制字符均不在本函数的完整验证或仓库边界裁决范围内；成功返回不表示路径有效、存在、可访问或位于仓库内。
- `encoded_separator` 只覆盖百分号编码的 `/` 与 `\`，不是完整 URL 保留字符规则、Windows device/UNC 规则或路径穿越防护；不得把候选解码结果自动改写为看似安全的路径。

## 未验证假设

- 假设严格 UTF-8 适合作为本 Spike 的最小公共实验编码；真实调用方是否存在其他字符集或 URL 上下文尚未验证。
- 假设沿用既有私有实验的 `malformed_percent_encoding`、`encoded_separator`、`invalid_percent_utf8` 和原始 `%` 偏移，足以让任务 5.2 至 5.7 构造确定性的最小原型；字段名称、异常形态和消费者需求均未冻结。
- 假设拒绝编码分隔符但不处理其他解码后路径语义，有助于隔离 percent decode；这是否适合长期 linter、安全策略或其他 Spike 尚未决定。
- 假设单次解码能清楚暴露双编码边界；它没有解决 U01，也不证明把输出交给另一组件后仍然安全或等价。
