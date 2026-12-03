# JSON canonicalization：证据基线

本文对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md:26` 的任务 2.1。它是可替换的 Phase-0 研究材料，不是已批准的 Specry 数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；本任务只阅读仓库材料并定义后续实验的候选契约，不把既有 JSON 序列化行为描述为完整 canonicalization。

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
