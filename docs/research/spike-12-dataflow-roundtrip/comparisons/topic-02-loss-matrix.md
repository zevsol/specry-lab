# Topic 02：JSON、YAML 与 Markdown 格式转换损失矩阵

本文仅对应任务 2.14，是可替换的 Phase-0 合成实验比较，不是已批准的 Specry 数据模型、格式转换协议、生产 API 或架构决定。所有路径均相对仓库根目录；输入均为本地合成数据，不访问外部模型、付费 API 或公网服务。

## 比较范围与实现观察

本矩阵使用两条现有可执行路径：

- JSON 自身往返：`canonicalize()` 经标准库 JSON 解析与发射完成规范化，见 `spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py:32`。
- 多格式链：JSON → YAML → Markdown fenced YAML → JSON，见 `spikes/spike-12-dataflow-roundtrip/src/json_multiformat_roundtrip.py:25`。其中 Markdown 仅是固定标题加一个 `yaml` fenced code block，不是自然语言 Markdown、Markdown 表格或任意 Markdown 数据流语法。

YAML 与 Markdown 是链中实际生成并由测试精确断言的格式阶段；外层 `.json` 夹具是测试向量容器，不表示原型支持任意 YAML 或 Markdown 文件输入。语义差异使用解析后的 Python 数据严格比较；空白、换行、原始 object 键序、字符串转义拼写、YAML 引号和标量样式不属于该语义模型，因此在下表单独列为表现层损失或变化。

## 合成实验观察：逐格式损失矩阵

每行的“可执行 fixture / 断言入口”均由本文末尾的完整 `unittest` discovery 命令实际执行，不只是用 `json.tool` 检查外层语法。

| 格式及本行范围 | 可执行 fixture / 断言入口 | 本例明确保留 | 明确损失、变化或拒绝 |
| --- | --- | --- | --- |
| **JSON：原文 → canonical JSON → canonical JSON** | `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-roundtrip.json`；`test_json_canonicalization_roundtrip.JsonCanonicalizationRoundTripTests` 的五项测试 | 输入及两次输出经同一加载器均等于 `expected_data`；未知字段 `metadata.future_extension`、注释状字符串、两个多行字符串值、分解 Unicode、非 BMP 字符及 `nodes` array 顺序保留；第二次输出与第一次逐字节相同。 | CRLF 和展示性空白消失，object 键被排序；`\u96ea`、代理对和 `e\u0301` 等转义拼写改为直接 Unicode，`alpha\u000abeta` 的换行转义由 `\u000a` 改为 `\n`。多行的**字符串值**保留不等于原转义书写保留。实际 `//` 或 `/* */` 注释前缀以及字符串内未转义换行均以 `invalid-json` 整体拒绝，不是静默丢弃后成功往返。 |
| **YAML：canonical JSON 数据 → YAML mapping/sequence/scalar → 后续链** | `spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json` 的 `scalar-containers-unicode-and-markdown-fence`、`numeric-type-and-value-boundaries`；`test_scalar_containers_unicode_and_markdown_fence_survive_full_chain` 和 `test_numeric_boundaries_preserve_types_values_and_negative_zero` | 两个成功案例的 YAML 解析结果均等于 `expected_data`，完整链 `differences=()`。空 object、空 array、空字符串、`null`、布尔、整数、浮点数、Unicode、多行字符串值及字符串 `"true"` 保留；所列浮点值的 Python 类型、负零符号、最小正次正规数、最大有限浮点数和大整数值在当前运行时保持。 | 两个成功案例在本阶段的**解析后数据差异为 0**，但完整链不保留原始 JSON 的 CRLF、空白、object 键序、字符串转义或数字词法拼写。YAML 将空字符串及 `"true"` 加引号，将多行值改为单引号多行样式；`1e0` 发射为 `1.0`，`5e-324` 在 YAML 中为 `5.0e-324`。这些表现层变化不计入 `differences`，也不能称为逐字无损。 |
| **Markdown：确定性 YAML → 固定 fenced YAML 包装 → YAML payload → JSON** | `spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json` 的上述两个成功案例；同上两项测试对 Markdown 精确文本、payload 解析和最终 JSON 的断言 | 测试精确断言 Markdown 由固定标题 `# Dataflow document`、一个 `yaml` 起始 fence、完整 YAML 文本和结尾 fence 组成；YAML payload 逐字保留。多行字符串内即使含有 `` ```yaml `` 标记文本，也未被当成外包装结束符；返回 YAML 数据及最终 JSON 均等于 `expected_data`。 | 两个成功案例的**本层新增解析后数据差异为 0**。固定标题和 fence 只是包装，不进入返回 `document`，也不恢复此前的 JSON 排版、object 键序、转义拼写或 YAML 标量样式。这里的 0 只适用于完整 YAML payload 的固定包装，不表示通用 Markdown 无损。 |

### 损失归因汇总

1. JSON canonicalization 保持本例解析后数据、未知字段和多行字符串值，但明确丢失原始排版、object 键序和转义书写形式；非标准注释与非法字面换行属于拒绝行为，不属于成功往返后的损失计数。
2. JSON→YAML 的两个成功案例在当前 Python/PyYAML 组合中没有产生解析后数据差异；数字和字符串的源文本拼写仍会改变。大整数在当前 Python 中保持，不是跨语言精度保证。
3. YAML→固定 Markdown 包装→YAML payload 没有新增数据差异，因为 YAML 文本被完整嵌入，而不是改写成另一种 Markdown 数据模型。
4. Markdown payload→最终 JSON 保持本例 YAML 数据，但不会恢复原始 JSON 文本或中间 YAML 样式。因此“最终解析数据符合 `expected_data`”与“原始 JSON 文本无损”是不同命题。
5. 多格式夹具中的转义等价重复 key 在进入 YAML 前以 `duplicate-key` 拒绝，`1e400` 产生的非有限运行时浮点数以 `non-finite-number` 拒绝；两者均不返回部分链结果，不能与成功往返后的损失混算。`semantic_difference_probe` 的 7 条差异来自测试中的显式故障注入，只证明分类不会隐藏差异，不是观察到的自然转换损失。

## 限制

- 证据仅来自两份小型手工合成夹具及当前本地 Python、PyYAML 和标准库 JSON 环境，不代表真实项目分布，也不产生性能、规模或跨版本结论。
- JSON 与 YAML 的语义等价均使用同一个本地运行时检查，不能发现加载器共同误解释输入与输出的情况；精确文本、数值类型和负零行为未在其他解析器、语言或版本上验证。
- JSON 成功案例只覆盖夹具中的 object、array、字符串、布尔、整数、有限浮点数、`null` 和有限容器组合；任意精度十进制、跨语言整数精度、非法 Unicode、损坏编码和恢复策略不在本矩阵的证据范围内。
- “未知字段”仅表示该字段不在此前合成基线中；当前通用 JSON 路径没有 schema 白名单，不能据此推出任何 Specry schema 的前向兼容或迁移保证。
- Markdown 行只证明固定 fenced YAML 包装。任意 Markdown 输入、自然语言说明、表格、多个代码块、fence 变体及其数据流语义均未实现或未验证，不能从“本层新增差异为 0”推出真实 Markdown 表示无损。
- 结构差异模型不包含排版和转义拼写，因此矩阵中的表现层损失来自专门文本断言，而不是 `compare_semantics()` 的差异总数。拒绝和故障注入也都单独记账。

## 未验证假设与未决产品选择

- 假设“解析后数据等价 + 显式结构差异 + 单独记录表现层损失与拒绝”足以作为本轮比较口径；真实 authoring 是否必须保留 object 键序、空白、引号、数字词法和转义拼写尚未裁决。
- 假设当前运行时的数值类型与值保持是有用的研究基线；长期 JSON number 等价、任意精度和跨运行时互操作规则仍未验证。
- 假设固定 fenced YAML 是有用的 Markdown 对照基线；它是否满足真实 Markdown 使用场景、哪些 Markdown 内容应进入语义模型，均未验证。
- 重复 key 和非有限数是否应长期采用硬拒绝，以及是否需要带注释 JSON 或其他多行 authoring 形式，仍是未决产品选择。
- 上述假设和选择均不批准 Specry 架构、生产 API、诊断 schema、schema 演进策略或任何一种格式作为最终格式。

## 本地重放与实际结果

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-roundtrip.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-04 的实际结果：

1. 两条 `json.tool` 命令退出码均为 0；这只验证夹具容器语法。
2. 完整 `unittest` discovery 实际运行 **67 项测试**，结果为 **`Ran 67 tests in 0.106s`、`OK`**。矩阵引用的 5 项 JSON round-trip 测试和 5 项多格式测试均包含在其中；另外 57 项是本 Spike 既有测试。耗时只是本次记录，不是性能门槛。
3. 本任务只新增本比较文档，没有新增或修改原型实现、夹具和测试；矩阵复用的可执行入口均真实通过。
4. 三条命令均只读取本地文件并执行本地 Python 代码，没有调用外部模型、付费 API 或公网服务。
