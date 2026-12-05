# JSON canonicalization：证据基线

本文前半部分对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md:26` 的任务 2.1，文末追加任务 2.7 的边界实验记录。它是可替换的 Phase-0 研究材料，不是已批准的 Specry 数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；任务 2.1 建立基线时只阅读仓库材料并定义后续实验的候选契约，任务 2.7 的实际原型观察和测试命令另行标明，不把既有 JSON 序列化行为描述为完整 canonicalization。

## Evidence

### 仓库观察

| ID | 来源路径 | 可定位观察 | 对本主题的支持边界 |
| --- | --- | --- | --- |
| E1 | `spikes/dataflow-sandbox/json_graph.py:99-136,169-174`；`docs/research/dataflow-paradigms.md:32-42,86-98` | 既有 toy 原型用含 `version`、`nodes`、`relations` 的内存对象表示 JSON 图谱；`JsonGraph.serialize()` 调用 `json.dumps(..., sort_keys=True, ensure_ascii=False)`，固定对象键顺序并保留可读非 ASCII 字符。 | 支持“排序键可用于确定性序列化”这一窄观察；输入是内存对象而非 JSON 源文本，没有定义空白、末尾换行、重复 key、数字等价或解析后幂等契约，也没有声称符合某个外部 canonical JSON 标准。 |
| E2 | `spikes/dataflow-sandbox/tests/test_json_graph.py:56-66,247-268` | 测试将序列化结果交给 `json.loads()` 并检查版本和图谱字段，另断言同一对象重复序列化文本相等、同一合成变更的两次独立运行结果相等。 | 提供本地确定性测试先例；这些测试没有排列输入键序、断言完整精确 canonical 文本、验证 `C(C(source))`，也没有覆盖格式变体或边界数字，因此不能据此推出通用 JSON 往返保证。 |
| E3 | `spikes/spike-04-capability-runners/cli.py:11-33`；`spikes/spike-04-capability-runners/tests/test_cli.py:21-79` | CLI 从 stdin 读取一个 JSON 值，malformed JSON 被映射为路径 `$` 的 `invalid_json` 结构化错误；输出使用 `sort_keys=True`、`separators=(",", ":")` 并追加一个 LF，测试覆盖有效输入和语法错误。 | 提供“单文档文本输入、紧凑输出、末尾 LF、稳定语法错误类别”的局部先例；它是传输适配器而非通用规范化器，未定义重复 key 拒绝、完整数值域、Unicode 直接输出或数据等价规则。 |
| E4 | `openspec/changes/spike-12-dataflow-roundtrip/specs/dataflow-format-roundtrip/spec.md:9-52`；`openspec/changes/spike-12-dataflow-roundtrip/design.md:21-24` | 当前 Spike 要求命名本地合成夹具、确定性结果、稳定可行动诊断、本地 `unittest` 验证及无外部服务副作用。 | 这是后续实验的约束，不是 JSON canonicalization 已实现或已测试的证据。 |

### 候选输入/输出契约（待后续原型验证）

以下定义仅用于让后续合成实验可判定，不从上述观察推导出产品契约。

**输入**

- 规范化操作记为 `C(source)`；`source` 是包含恰好一个 JSON 值的 Unicode 字符串，而不是文件路径、字节流或已解析对象。命名 JSON 夹具可在后续任务中包装该字符串，以保留 CRLF、空白、键顺序和 Unicode 转义等变体。
- 首轮有效子集限定为：根值是 object；object key 是字符串；value 可递归包含 object、array、`null`、布尔、十进制整数或字符串。array 顺序属于数据语义，输入文本及解析后的字符串不得含孤立代理项。
- 同一 object 中重复出现的 key 是候选无效输入，不得由后值静默覆盖前值。首轮不声称支持分数、指数、非有限浮点数、JSON 注释或多文档流；遇到语法无效、重复 key 或超出子集的输入时不得静默生成部分 canonical 文本。

**输出**

- 有效输入产生一个 canonical JSON 字符串；无效输入产生稳定、可定位的诊断（至少含诊断码和逻辑路径，语法错误能取得时含源行列），且不返回部分 canonical 文本。具体结果信封和诊断码由后续测试固定。
- object 在各层按 key 的 Unicode 码点字典序排列，array 保持原顺序；输出使用紧凑分隔符 `,` 和 `:`，不加入展示性空白，统一以恰好一个 LF 结尾。源文本中的 CRLF 只属于可忽略排版，字符串值内部的换行仍按 JSON 规则转义。
- 非 ASCII 字符直接保留而不强制使用 `\u` 转义，不执行 NFC/NFD；引号、反斜杠和控制字符按 JSON 语法转义。整数输出为不带前导零的十进制形式。
- 对首轮支持的数据模型，输入与输出经同一拒绝重复 key 的加载器解析后数据相等，并保持布尔与整数的类型区别。相同数据的合法空白、object 键顺序、CRLF/LF 和 Unicode 转义变体得到相同输出，并满足 `C(C(source)) == C(source)`。
- 首轮等价只针对上述解析后数据，不承诺保留原始 object 键顺序、空白、换行或字符串转义书写形式；这些表现层差异不得被描述为逐字无损 JSON 往返。

## Unknown

**U1 — 完整 JSON number 的等价与互操作目标尚未裁决。** 首轮之外的分数和指数是否必须支持，`1`、`1.0`、`1e0` 是否应收敛到同一输出，负零如何处理，以及大整数或高精度十进制值跨运行时是否必须保持精确，均无本 Spike 实验证据。E1 只序列化既有内存对象，E2 未覆盖数字边界，E3 的通用 `json.load()` 也未定义这些等价关系。后续需用固定合成数字分别记录解析类型、值、精确输出和往返差异，再由有权决策者确定契约；当前排除分数和指数只是缩小首轮实验范围，不是产品限制或架构决定。

## Acceptance

### A1：嵌套键顺序、CRLF、array 与 Unicode 转义的确定性正例

这是供后续实现判定的**合成验收预言**，本次未运行。输入为：

```python
source = '{\r\n  "z": [2, 1],\r\n  "a": {"snow": "\\u96ea", "empty": null}\r\n}\r\n'
```

候选契约要求 `C(source)` 的精确结果为：

```python
expected = '{"a":{"empty":null,"snow":"雪"},"z":[2,1]}\n'
```

同一本地单元测试必须同时断言：

1. `C(source)` 等于 `expected`，不是只比较解析后的对象；结果不含 CR，非 ASCII 字符 `雪` 直接保留，且 array 仍为 `[2,1]`，没有被排序为 `[1,2]`。
2. 输入与输出经同一拒绝重复 key 的 JSON 加载器解析后均等于 `{"z": [2, 1], "a": {"snow": "雪", "empty": None}}`。
3. 连续两次调用结果相等，且 `C(C(source)) == expected`，验证确定性和文本幂等性。
4. 将输入改为 `'{"a":{"empty":null,"snow":"雪"},"z":[2,1]}'` 后仍得到 `expected`，证明 canonical 输出不依赖输入 object 键顺序、排版、换行风格或 `雪` 的转义书写形式。

任一项不满足即失败；不得以“JSON 仍可解析”替代精确文本、数据相等、array 顺序和幂等性检查。

## Limitations

- 任务 2.1 的上述内容是文档级基线；本任务没有新增原型、夹具或测试，也没有重放既有 Spike 的测试，因此不新增测试通过声明。A1 是后续测试预言，不是已观察结果。
- 证据来自既有小型本地 toy/CLI 原型和当前源码阅读，不覆盖真实项目分布、跨语言解析器、签名或哈希互操作、版本迁移、性能或生产级恢复。
- A1 只覆盖嵌套 object、两个整数组成的 array、`null`、一个 Unicode 转义及 CRLF；它不能验证重复 key、浮点数、大整数、非法 Unicode、损坏编码、深层嵌套或语法错误诊断。
- 候选输出格式是本 Spike 的实验约定，不声称与 JCS 或任何其他外部 canonicalization 方案兼容；本任务未进行外部标准或跨实现验证。

## Unverified assumptions

- 假设“递归 object key 排序 + array 保序 + 紧凑分隔符 + 单一末尾 LF + Unicode 原码点保留”足以减少非语义文本差异，并足以作为后续往返比较的起点；该假设尚无本 Spike 的对照实验支持，可能需要替换。
- 假设先排除分数和指数、拒绝重复 key，并限定解析后数据等价，能让首轮损失可判定；这是否满足真实 authoring、数值交换和前向兼容需要仍未验证。
- 后续仍需独立决定这些候选行为是否进入长期契约；本文不批准 Specry 架构、生产 API、诊断 schema 或 JSON 作为最终格式。

## 任务 2.7：边界合成实验

### 观察结果（合成实验）

输入来自 `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-boundary.json`，实现是 `spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py`，断言位于 `spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization.py`。两个案例均为本地合成数据。

| 案例 | 合成边界 | 观察到的候选处理 |
| --- | --- | --- |
| `null-value` | object 的 `empty` 键具有显式 JSON `null` 值。 | `canonicalize()` 保留键和值，返回精确文本 `{"empty":null}\n`；拒绝重复 key 的加载器得到 `{"empty": None}`，测试另用 `assertIsNone` 固定空值语义，并断言再次规范化结果不变。 |
| `unicode-codepoint-preservation` | 源文本以 `e\u0301` 表示 U+0065、U+0301 两个码点，以代理对 `\ud83d\ude00` 表示非 BMP 字符 😀（U+1F600）。 | 键排序后返回 `{"a":"e\u0301","z":"😀"}\n`；测试逐码点断言分解序列及 U+1F600 未改变，明确排除把前者改为 NFC `é`，并断言输出不包含这两个字符的 ASCII `\u` 转义且结果幂等。 |

现有通用 `json.loads()`、重复 key 扫描及 `json.dumps(ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 流程已经产生上述结果，因此本任务只增加命名夹具和显式测试，没有添加边界专用实现分支或改变其他输入行为。

2026-12-03 在本地运行 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-boundary.json >/dev/null`，退出码为 0；运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **41 项测试**，结果为 **`OK`**。这些只是当前合成输入上的原型观察，不是产品采纳结论；执行过程未调用外部模型、付费 API 或公网服务。

### 限制

- 本实验没有定义或测试长度、深度、整数或节点数量上限；“边界”仅指显式 `null` 和所列 Unicode 码点组合，不能据此声明任何上限行为。
- `null-value` 不覆盖空输入、空 object、空 array、空字符串或缺失字段；Unicode 案例不覆盖孤立代理项、非法 UTF-8、双向控制字符、其他规范化形式或转义等价 object key。
- 精确输出断言只证明当前本地 Python 环境下该实现的确定性，不证明不同 JSON 解析器、运行时或版本会产生相同文本，也不代表真实项目分布。
- 外层 fixture 的 `json.tool` 命令只验证 JSON 包装语法；内嵌源文本的精确输出、解析后数据、码点和幂等性由单元测试验证。

### 未验证假设

- 假设保留显式 `null` 而不是省略对应 key 是后续比较所需的候选行为；是否满足真实 authoring 和数据流交换需求尚未验证。
- 假设 canonicalization 应保留 Unicode 码点而不执行 NFC/NFD，并优先直接输出非 ASCII 字符；这一数据等价与文本表示选择尚未经过跨实现或真实用户需求验证。
- 后续仍需独立决策这些候选行为是否进入长期契约；本实验不批准 Specry 架构、生产 API、诊断 schema、外部 canonical JSON 标准兼容性或 JSON 作为最终格式。

## 任务 2.11：固定种子格式变体

### 观察结果（合成实验）

生成器 `spikes/spike-12-dataflow-roundtrip/src/generate_topic_02_mutations.py` 以固定种子 `120211` 和一份本地合成嵌套 object/array 文档生成 `spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-02.json`。夹具包含 6 个命名 `source`：2/4 空格缩进、SHA-256 种子键序、反向键序、CRLF 和 Unicode 转义变体；基准变体使用 LF 与字面 Unicode。字段定义和逐变体格式的表见 `spikes/spike-12-dataflow-roundtrip/README.md` 的“JSON canonicalization 固定种子格式变体”小节。

`spikes/spike-12-dataflow-roundtrip/tests/test_topic_02_mutations.py` 的 5 项测试观察到：

- 两次调用 `render_fixture()` 得到相同字符串，且其 UTF-8 字节与检入夹具完全相同；种子字段等于 `120211`。
- 所有变体经同一个拒绝重复 key 的加载器解析后均等于 `expected_data`，`nodes` array 始终按 `source`、`sink` 排列；当前 `canonicalize()` 将它们归一到夹具中的同一精确 `expected_canonical`。
- `order-seeded` 与 `order-reversed` 均把根 object 的 `nodes` 放在 `metadata` 前，但嵌套 object 的键序不同；种子排序键由 `seed`、object 路径和 key 计算，不依赖 Python 进程哈希随机化。该观察只涉及 object，不表示 array 被重排。
- `crlf` 的每个排版换行均为 CRLF，将 CRLF 替换为 LF 后与 `base-indent-2` 完全相等。外层夹具以 JSON 字符串转义保存这些字符，因此这里检查的是解析外层夹具后的 `source`，不是外层文件的原始换行字节。
- `unicode-escaped` 是纯 ASCII 文本，以 `\u96ea`、代理对 `\ud83d\ude00` 和 `e\u0301` 表示相应字符；解析后分别保持 U+96EA、U+1F600 以及 U+0065/U+0301，与字面量变体数据相等，没有执行 NFC 归一化。

2026-12-03 从仓库根目录实际执行：

```bash
python spikes/spike-12-dataflow-roundtrip/src/generate_topic_02_mutations.py
python spikes/spike-12-dataflow-roundtrip/src/generate_topic_02_mutations.py
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-02.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -p test_topic_02_mutations.py -v
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

两次独立生成均报告 SHA-256 `0774470fcdf41261f259e73d1c0dbcd1b5c53dc9473ed4a2c778a3775ee5e262`，另以生成前后的 `sha256sum` 结果做相等检查，退出码为 0。JSON 语法检查退出码为 0；专项 discovery 实际运行 **5 项测试**，结果为 **`OK`**；完整 discovery 实际运行 **57 项测试**，结果为 **`OK`**。所有输入和代码均在本地，未调用外部模型、付费 API 或公网服务。

### 限制

- 样本只有一个固定的小型嵌套文档、两个 array 项和有限标量值；没有覆盖分数、指数、大整数、非有限数、深层嵌套、重复 key、非法 Unicode、损坏 UTF-8 或真实项目分布。
- 数据等价由同一个 Python JSON 加载器判定，canonical 收敛由当前本地原型判定；没有验证跨解析器、跨运行时或跨 Python 版本的文本一致性。记录的哈希用于重放当前检入夹具，不是跨环境稳定性承诺。
- 种子键序只证明该固定输入上的确定性 object 重排；测试没有穷举所有路径、键名或种子，也没有证明哈希排序具有均匀分布等性质。
- 变体保留的是本实验检查的解析后数据和 array 顺序，不保留原始 object 键序、缩进、CRLF/LF 或字符串转义书写形式；该生成器不是逐字无损往返实现。
- `json.tool` 只验证外层夹具语法，不能替代内嵌 `source` 的数据等价、精确 canonical 文本、码点与换行断言。

### 未验证假设

- 假设 object 键序属于可在本组实验中忽略的展示差异，而 array 顺序属于数据语义；真实 authoring 是否赋予 object 键序额外意义尚未裁决。
- 假设当前固定种子与路径参与排序的方式足以支持后续损失实验；其跨实现必要性、长期可维护性和是否需要成为稳定契约均未验证。
- 假设解析后数据等价与 canonical 文本收敛是这组格式变体的合适首轮判定标准；是否满足真实项目和跨工具交换需求仍需独立决策。
- 本任务只是可替换的 Phase-0 合成实验，不批准 Specry 数据模型、生产 API、诊断 schema、外部 canonical JSON 标准兼容性或 JSON 作为最终格式。

## 任务 2.12：注释、未知字段与多行字符串组合 round-trip

本节只记录当前 `canonicalize()` 在本地合成 JSON 文档上的往返观察。夹具是 `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-roundtrip.json`，测试是 `spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization_roundtrip.py`，实现沿用 `spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py`，没有新增生产 API。

### 观察结果（合成实验）

- 有效输入组合了 4 空格缩进、CRLF、非 canonical 的根及嵌套 object 键序、Unicode 转义、相对任务 2.11 基线文档未知的 `metadata.future_extension`、两个含换行的字符串值，以及内容形似 `//` 和 `/* */` 注释的字符串。所有内容均为合成数据。
- `C(source)` 逐字等于夹具的 `expected_canonical`，且 `C(C(source)) == C(source)`。输入、第一次 canonical 输出和第二次 canonical 输出经同一 `json.loads()` 后都等于 `expected_data`；`nodes` array 顺序保持为 `source`、`sink`。
- 未知字段在两次输出中都精确保持为 `{"enabled": True, "limits": [1, 2]}`。两个多行值分别保持为 `"first line\nsecond line"` 和 `"alpha\nbeta"`；注释状字符串精确保持为 `"// retained text\n/* retained text */"`。字面量 `雪😀`、分解序列 `e\u0301` 的解析后码点也保持。
- 表现层不是逐字无损：CRLF 和展示性空白消失，object 键被排序，`雪`、😀 与 `e\u0301` 的 ASCII 转义书写改为直接 Unicode，`alpha\u000abeta` 的换行转义由 `\u000a` 改为 `\n`。精确 canonical 全文及这些定向断言共同固定保留项和丢失项；换行的字符串值保留不等于原转义书写保留。
- 将 `// document comment` 或 `/* document comment */` 作为实际注释前缀加入同一完整输入时，当前 JSON 解析路径均在 `1:1` 整体拒绝，精确诊断为 `$` 路径的 `invalid-json` / `invalid JSON syntax`，而不是删除注释后返回数据。字符串值中的注释状文本则属于数据并保留，两种行为没有混同。
- 独立反例 `{"text":"first line` + 字面 LF + `second line"}` 在 `1:20` 以相同的 `invalid-json` 分类拒绝。JSON 多行字符串正例使用 `\n` 或 `\u000a` 转义；本实验没有把字符串内部的未转义换行当作可接受格式。
- 2026-12-03 从仓库根目录实际运行专项 discovery，执行 **5 项测试**，结果为 **`OK`**；`python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-roundtrip.json >/dev/null` 退出码为 0。随后运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **62 项测试**，结果为 **`Ran 62 tests in 0.073s`、`OK`**。耗时只是本次记录，不是验收门槛；实验未调用外部模型、付费 API 或公网服务。

### 限制

- 证据仅覆盖一个小型合成 object/array 文档、两种位于文档开头的注释写法、一个未知嵌套 object、两个转义换行值和一个字面换行反例；不代表真实项目分布，也不覆盖所有注释位置、控制字符或多行内容。
- “未知字段”只表示它不在任务 2.11 的 `BASE_DOCUMENT` 中。当前通用 JSON 解析—发射路径没有 schema 白名单，因此该观察不证明任何特定 Specry schema 的前向兼容、校验、迁移或未知字段语义。
- 注释反例是语法拒绝，不是成功往返后的注释丢失；本任务没有实现 JSONC/JSON5 注释剥离，也没有验证注释与节点的关联或保留策略。字面换行反例同样不能被描述为已恢复的合法多行字符串。
- 数据等价使用当前本地 Python 标准库加载器，精确文本和诊断位置没有在其他解析器、运行时或版本中验证；本任务也没有测试损坏编码、重复 key、跨格式转换或恢复。

### 未验证假设

- 假设解析后数据等价、未知字段原样通过和表现层损失的显式断言足以作为本轮 JSON round-trip 的观察标准；它是否满足真实 authoring 与前向兼容需求尚未验证。
- 假设把非标准注释和字符串内字面换行拒绝，与合法字符串数据的保留分开记录，有助于后续损失分类；是否需要支持带注释 JSON 或其他多行 authoring 形式仍待独立决策。
- 本实验不批准 Specry 架构、生产 API、schema 演进策略、外部 canonical JSON 标准兼容性或 JSON 作为最终格式。

## 任务 2.13：JSON→YAML→Markdown→JSON 多格式链边界

本节只记录可替换 Phase-0 原型的本地合成实验。新增实现是 `spikes/spike-12-dataflow-roundtrip/src/json_multiformat_roundtrip.py`，命名夹具是 `spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json`，断言位于 `spikes/spike-12-dataflow-roundtrip/tests/test_json_multiformat_roundtrip.py`。链固定为 **JSON（A）→ YAML（B）→ 固定 Markdown fenced YAML（C）→ JSON（A）**；Markdown 仅由标题 `# Dataflow document` 和一个 `yaml` code fence 包装完整 YAML，不是任意 Markdown 数据流语法。

`round_trip()` 先复用任务 2.2 的 `canonicalize()` 做 JSON 语法及重复 key 检查，再以 `yaml.safe_dump()` / `yaml.safe_load()` 经过 B/C，最后发射紧凑、排序键的 JSON。返回的 `RoundTripResult.differences` 复用本 Spike 的 `compare_semantics()` 比较 A 的解析后文档和 C 返回的文档；它不把文本排版差异计入语义差异。非有限浮点数在生成 YAML 前以 `non-finite-number` 拒绝。

### 观察结果（本地合成实验）

| 案例 | 实际观察 | 分类或差异结果 |
| --- | --- | --- |
| `scalar-containers-unicode-and-markdown-fence` | 空 object、空 array、空字符串、`null`、布尔、整数、浮点数、字面量 `雪😀`、分解序列 `e\u0301`、字符串 `"true"` 以及含换行和 `` ```yaml `` 标记文本的字符串均通过完整链；测试逐字断言 B 的 YAML、C 的 Markdown 和最终 A 的 JSON，并验证重复调用相等。 | `differences == ()`；最终文档等于 `expected_data`。多行字符串里的 fence 样文本没有被当成外包装结束符。 |
| `numeric-type-and-value-boundaries` | `1` 保持 `int`，`1.0`、`1e0`、`-0.0`、`5e-324` 和 `1.7976931348623157e308` 保持 `float`；`9007199254740993` 在当前 Python 链中逐值保持；另以 `math.copysign()` 断言负零符号未变成正零。 | `differences == ()`；最终 JSON 逐字等于夹具 `expected_json`。这只是当前运行时结果，不是跨语言数值精度保证。 |
| `escaped-equivalent-duplicate-key` | 输入同时含 `"a"` 和 `"\u0061"`。直接 `json.loads()` 的合成对照只保留后值 `{"a":"second"}`，而 `round_trip()` 不返回部分链结果。 | 稳定拒绝为 `duplicate-key`，路径 `$`，消息 `duplicate object key "a"`，位置 `1:14`；没有静默以后值覆盖前值。 |
| `non-finite-number` | 当前标准库把 `1e400` 解析为正无穷。新链在进入 YAML/Markdown 前拒绝该运行时值，不发射 `Infinity` 或 `.inf` 作为成功往返结果。 | 稳定拒绝为 `non-finite-number`，路径 `$["value"]`，没有源行列；该分类发生在初始 JSON 解析之后。 |
| `semantic_difference_probe` | 测试用 `unittest.mock` 只替换 C→A 的 `yaml.safe_load()` 返回值，使完整 `round_trip()` 收到夹具中的合成异常文档；A→B→C 仍由真实原型执行。 | `RoundTripResult.differences` 精确包含 7 条分类：各 1 条 `mapping-key-added`、`mapping-key-removed`、`sequence-item-added`、`sequence-item-removed`、`value-changed`，以及 2 条 `type-changed`（含 `bool`→`int` 和 `int`→`str`）。最终 JSON 与异常返回文档一致，差异没有被因“链成功返回”而隐藏。 |

**故障注入边界：** 最后一行是诊断路径的合成故障注入，不是观察到 PyYAML 或固定 Markdown 包装会自然增删这些字段。前两个成功链案例的零差异只覆盖所列输入；重复 key 和非有限数案例是拒绝行为，不能与成功往返后的差异条数混算。

2026-12-04 从仓库根目录实际执行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -p test_json_multiformat_roundtrip.py -v
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

夹具语法检查退出码为 0；专项测试执行 **5 项**，结果为 **`OK`**；完整验收命令实际执行 **67 项**，结果为 **`Ran 67 tests in 0.105s`、`OK`**。耗时只是本次记录，不是性能门槛。所有输入均来自本地合成夹具，未调用外部模型、付费 API 或公网服务。

### 限制

- 成功链证据只有两个小型文档和当前本地 Python/PyYAML 组合；没有覆盖真实项目分布、深层嵌套、损坏 UTF-8、所有 JSON number、所有 Unicode 边界或跨解析器行为。大整数在当前 Python 中保持，不表示 JavaScript 等运行时也安全；负零、最小正次正规数和最大有限浮点数的文本也未做跨版本比较。
- Markdown 只包装完整 YAML，没有实现自然语言段落、表格、多个 code block、任意 fence 或从外部 Markdown 提取数据。不能由本实验推出通用 YAML、Markdown 或 JSON 转换无损。
- `1e400` 的无穷值已在初始标准库 JSON 解析时产生，后续分类没有恢复原始十进制精度；本任务没有裁决任意精度十进制表示，也没有修改既有 `canonicalize()` 的完整数值契约。
- 重复 key 拒绝复用现有 JSON canonicalization 路径；本任务没有扩展为多次重复、嵌套重复或恢复策略实验。语法与重复 key 检查先用标准库解析再进行，测试只证明这个固定入口不返回覆盖后的成功结果。
- 故障注入只验证差异会进入返回结果并按稳定类别、路径和消息断言；它不证明真实转换器会产生这些差异，也不构成故障恢复或任意外部 Markdown 输入验证。
- `compare_semantics()` 比较的是解析后的 Python 数据，不含原始键序、CRLF、空白、引号、YAML block 样式或 JSON 转义书写。精确中间文本另有断言，但表现层变化不计入上述 7 条语义差异。
- 语义比较与 YAML 解析使用同一本地运行时，不是独立语义 oracle；测试没有验证跨实现的类型、路径或消息稳定性。

### 未验证假设

- 假设“完整链解析后比较 + 稳定差异分类 + 对拒绝和表现层变化分别记账”足以作为本轮研究口径；真实 authoring 需要保留哪些数值、排版和 Markdown 信息尚未裁决。
- 假设严格区分 `bool`/`int`、保留负零符号以及拒绝非有限运行时浮点数适合后续实验；长期 JSON number 等价与互操作规则仍未验证。
- 假设固定 fenced YAML 是有用的中间格式对照，以及重复 key 和非有限数应在当前原型中硬拒绝；这些都不是已批准的产品恢复策略。
- 是否需要把当前函数、诊断码、路径格式或差异 schema 移入长期 Specry 设计，仍需独立架构与产品决策。本实验不批准 Specry 数据模型、生产 API、最终格式或外部标准兼容性。

## 任务 2.16：损坏编码、重复 key 与错误 link 恢复

本节记录可替换 Phase-0 原型的本地合成恢复实验。新增 `spikes/spike-12-dataflow-roundtrip/src/json_roundtrip_recovery.py`、`spikes/spike-12-dataflow-roundtrip/fixtures/json-roundtrip-recovery.json` 和 `spikes/spike-12-dataflow-roundtrip/tests/test_json_roundtrip_recovery.py`；字段说明另见 `spikes/spike-12-dataflow-roundtrip/README.md`。`recover_round_trip(source: bytes)` 先严格解码 UTF-8，再复用 `canonicalize()` 检查 JSON 语法和重复 key，随后检查 `links[*].source/target` 是否存在于非空字符串 node ID 集合，最后才进入任务 2.13 的 JSON→YAML→Markdown fenced YAML→JSON 链。这里的“恢复”是带稳定诊断的预检和整体拒绝，不是修复输入或返回部分结果。

### 观察结果（本地合成实验）

| 案例 | 合成输入与对照观察 | 精确候选诊断或结果 |
| --- | --- | --- |
| `corrupted-encoding` | 在有效 JSON 的 UTF-8 字节前添加 `0xff`；测试先独立确认标准 `bytes.decode("utf-8")` 抛出 `UnicodeDecodeError`。 | `RecoveryError` 含 `invalid-utf8`、路径 `$`、消息 `input is not valid UTF-8 at zero-based byte offset 0`，行列均为 `null`。 |
| `duplicate-key` | 第一个 node object 依次包含 `\"id\":\"source\"` 和 `\"id\":\"alias\"`；直接 `json.loads()` 的对照结果是后值 `alias` 静默覆盖前值。 | `duplicate-key`，路径 `$[\"nodes\"][0]`，消息 `duplicate object key \"id\"`，第二个 key 的位置为 `1:26`；不进入成功链。 |
| `wrong-source-link` | 唯一 link 的 `source` 为 `missing`，测试确认它不在两个合成 node ID 中。 | `missing-link-source`，路径 `$[\"links\"][0][\"source\"]`，消息指出 `missing` 不匹配任何 node ID；行列均为 `null`。 |
| `wrong-target-link` | 唯一 link 的 `target` 为 `missing`，其余引用有效。 | `missing-link-target`，路径 `$[\"links\"][0][\"target\"]`，消息指出 `missing` 不匹配任何 node ID；行列均为 `null`。 |
| `valid-local-control` | 两个 node `source`/`sink` 和一条从 source 到 sink 的 link。 | 完整链返回文档及最终 JSON 的解析数据均等于 `expected_data`，`differences == ()`，重复调用结果相等。 |

每个无效案例都连续调用两次，逐字段比较 `Diagnostic` 的 `code/path/message/line/column` 与夹具预言，并比较两次诊断元组和格式化异常文本；有效案例也比较两次完整 `RoundTripResult`。每个调用都保存并复查原输入 `bytes`，且测试用 `unittest.mock` 将 `socket.socket.connect` 和 `connect_ex` 替换为直接失败的本地断言。所有源数据来自上述检入夹具并在内存中处理；实验没有调用外部模型、付费 API 或公网服务，也不需要网络凭据。

2026-12-04 从仓库根目录实际执行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-roundtrip-recovery.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -p test_json_roundtrip_recovery.py -v
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

夹具语法检查退出码为 0；专项 discovery 实际运行 **4 项测试**（错误 link 方法内含两个子案例），结果为 **`Ran 4 tests in 0.005s`、`OK`**；完整验收命令实际运行 **75 项测试**，结果为 **`Ran 75 tests in 0.117s`、`OK`**。耗时只是本次记录，不是性能门槛。修改前同一完整命令运行 71 项并通过，因此本次净增 4 个测试方法；该计数不表示覆盖了所有恢复场景。

### 限制

- 证据只覆盖字节偏移 0 的单个 `0xff` 前缀、嵌套 object 中一个 key 重复两次、各一个缺失 source/target 字符串引用和一个两节点有效图；没有覆盖其他非法字节序列、UTF-8 BOM、多次或转义等价重复 key、重复 node ID、缺失/空/非字符串引用、多个错误同时出现或真实项目分布。
- 当前实现对上述无效案例整体拒绝，没有自动修复、错误恢复后继续转换、部分结果、诊断聚合策略或用户修复建议。JSON 语法诊断仍由既有 canonicalization 测试覆盖，本任务没有新增语法错误样本。
- 重复 key 的行列来自本 Spike 既有源文本扫描器；标准库解析后的 object 不保留 link 值的源标记，因此本任务的错误 link 诊断只提供稳定逻辑路径，`line/column` 为 `null`，没有声称定位到原 JSON 的行列。
- 网络限制只是当前进程内对 `connect`/`connect_ex` 的 mock，不是操作系统沙箱，也不能证明任意未审查代码不存在其他 I/O；它只验证本次原型路径没有通过这两个入口联网。原输入是不可变 `bytes`，相等断言不表示已经测试所有可变输入或文件系统写入。
- 结果只对应本地 Python/PyYAML 运行时和固定合成数据，不证明跨解析器、跨版本诊断稳定性、恢复有效性、性能或真实项目适用性。

### 未验证假设

- 假设严格 UTF-8、重复 key 和缺失 link 都应在 round-trip 前硬拒绝，适合本轮可判定实验；真实 authoring 是否需要替代编码、先值/后值策略、悬空引用保留或修复流程尚未验证。
- 假设 `invalid-utf8`、`duplicate-key`、`missing-link-source`、`missing-link-target` 及当前逻辑路径足以支持后续对照；错误细分、源位置需求、诊断聚合和长期兼容性仍未裁决。
- 假设在两个 socket 连接入口施加 mock 加本地夹具足以验证本任务的“输入保持本地”口径；若未来引入文件、子进程或其他传输适配器，需要重新设计边界测试。
- 本任务只是可替换的合成 Spike，不批准 Specry 数据模型、生产 API、诊断 schema、恢复策略、最终格式或架构；是否进入长期设计仍需独立决策。

## 任务 2.17：跨格式引用一致性纵向用例

本节只记录任务 2.17 的本地合成实验。命名夹具为 `spikes/spike-12-dataflow-roundtrip/fixtures/json-reference-consistency.json`，测试为 `spikes/spike-12-dataflow-roundtrip/tests/test_json_reference_consistency.py`；转换沿用 `spikes/spike-12-dataflow-roundtrip/src/json_multiformat_roundtrip.py` 的 JSON→YAML→Markdown fenced YAML→JSON 链，没有新增生产 API 或修改既有转换行为。

### 观察结果（合成实验）

- `unit-node-source-link-vertical-trace` 使用两个合成 unit、四个合成 node 和三条合成 link。node 以 `unit_id` 指向 unit，link 以 `source`/`target` 指向 node；`link.normalize_write` 跨 unit 连接 `unit.collect` 与 `unit.publish`，另外两条 link 覆盖 unit 内部引用。输入故意采用非排序的 sequence 声明次序，追溯表则按 ID 排序，以便把引用检查与文本顺序分开。
- 测试分别解析 JSON 输入、YAML 文本、Markdown fenced YAML payload 和返回 JSON，而不是只检查最终 `document`。每个阶段都与同一份夹具 `expected_trace` 精确比较：`unit_to_nodes`、`node_to_unit`、`node_to_source_links`，以及逐 link 的 `source_node_id`、`source_unit_id`、`target_node_id`、`target_unit_id`。因此可从 unit 找到 node 和 outgoing source link，也可从 source link 找回 source/target node 及所属 unit。
- 测试断言各阶段 ID 数量与原始列表长度一致，避免索引构造静默覆盖重复 ID；对 node 所属 unit、link 两端 node 及其 unit 反向成员关系也逐项断言。四个阶段的解析后文档相等，完整链 `differences` 为空，重复调用结果相等。
- 2026-12-04 从仓库根目录运行 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-reference-consistency.json >/dev/null`，退出码为 0；专项 discovery 实际执行 **1 项测试**，结果为 **`Ran 1 test in 0.007s`、`OK`**；运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **76 项测试**，结果为 **`Ran 76 tests in 0.125s`、`OK`**。耗时只是本次记录，不是性能门槛。输入和代码均在本地，本任务未调用外部模型、付费 API 或公网服务。

### 限制

- 这是一个有效输入的纵向案例，不证明无效 unit 引用、重复 ID、缺失 source/target、跨文件引用或自动恢复行为；任务 2.16 的错误链接诊断也不因本测试而扩展到 unit 引用。
- 本例的 `source link` 仅指合成数据流图中的 `links[].source` 关系，不是文件系统路径、URI、源码位置或外部资源链接；测试没有读取或解析任何外部链接目标。
- Markdown 阶段仍是固定标题中的完整 YAML payload，不是自然语言 Markdown、表格或任意 Markdown 引用语法。四个阶段由同一原型生成和解析，不能推出其他转换器、解析器、运行时或真实项目具有相同行为。
- 追溯帮助函数位于单元测试中，仅服务于该固定合成结构；它不是通用图索引、schema 校验器或 Specry 数据模型。ID 数量检查只防止本例索引覆盖，不构成全局身份或命名空间方案。

### 未验证假设

- 假设 `units[].id`、`nodes[].id/unit_id`、`links[].id/source/target` 足以表达本轮引用一致性实验；这些字段只是合成夹具约定，真实 Specry 是否需要相同结构尚未裁决。
- 假设由 `unit_to_nodes` 与 `node_to_source_links` 组合出的反向追溯满足本阶段验收；长期模型是否需要显式反向字段、稳定链接身份或跨文档作用域仍未验证。
- 尚未验证真实 authoring 数据中的引用分布、ID 迁移、别名、版本升级及跨解析器一致性。本实验不批准 Specry 架构、生产 API、引用 schema 或任何格式作为最终格式。
