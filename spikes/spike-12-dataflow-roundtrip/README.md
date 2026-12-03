# Spike 12：Dataflow format round-trip

本目录包含可替换的 Phase-0 探索材料，不代表已批准的 Specry 数据模型、生产 API 或架构决定。

## YAML canonicalization 有效合成夹具

`fixtures/yaml-canonicalization-valid.json` 包装同一语义文档的两个 YAML 文本变体及其候选 canonical 结果。所有内容均为本地合成数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 原始 YAML 文档；键顺序为 `z`、`a`，使用 CRLF，包含整数 `2` 和 Unicode 字符串 `雪`。 |
| `equivalent_source` | string | 与 `source` 语义相同的 YAML 文档；键顺序为 `a`、`z`，使用 LF。 |
| `expected` | string | 候选规范化器的精确输出；键按 Unicode 码点字典序排列，使用 LF，保留可读的 `雪`，且恰好以一个 LF 结尾。 |
| `expected_data` | object | 三个 YAML 文本经同一个安全 YAML 加载器解析后应共同得到的数据：`{"a": "雪", "z": 2}`。 |

### 字段关系

记候选规范化操作是 `C`，同一个安全 YAML 加载器是 `L`。后续原型应以精确等式判定：

- `C(source) == C(equivalent_source) == expected`。
- `L(source) == L(equivalent_source) == L(expected) == expected_data`。
- `C(expected) == expected`，因此 `C(C(source)) == C(source)`。

这些关系同时约束文本确定性、解析后语义等价和幂等性；仅验证 JSON 或 YAML 可解析不能替代这些断言。

### 观察结果

- 输入变体只改变键顺序和换行风格，不改变候选数据模型中的值。
- 本任务仅新增静态夹具和说明，没有实现 `C` 或声明上述行为测试已经通过。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-valid.json` 验证夹具的 JSON 语法。

### 限制

- 该正例只覆盖两个字符串键、一个十进制整数、一个 Unicode 字符串以及 CRLF/LF 差异。
- 它不验证嵌套 mapping、sequence、多行字符串、注释、锚点/别名、重复键或损坏编码，也不证明真实项目中的行为。

### 未验证假设

- “递归键排序 + LF + 单一末尾换行”是否足以减少非语义文本差异，仍待后续对照实验验证。
- 只保持解析后数据等价、不保留注释和原始排版是否满足使用需求，尚未裁决；本夹具不构成无损 YAML 往返或 Specry 架构结论。

## YAML canonicalization 无效合成夹具

`fixtures/yaml-canonicalization-invalid.json` 包装一个明确无效的 YAML 文本文档及其预期拒绝原因。所有内容均为本地合成数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 无效 YAML 文档；键 `a` 的 flow sequence 以 `[` 开始，但缺少闭合的 `]`。 |
| `invalid_field` | string | 固定为 `source`，明确指出缺陷位于该字段的 YAML 文本，而不是外层 JSON 包装。 |
| `expected_rejection` | object | 预期拒绝信息。 |
| `expected_rejection.reason` | string | 拒绝原因：flow sequence 未闭合，解析器在输入结束前需要 `,` 或 `]`。 |

### 预期拒绝与稳定诊断

`canonicalize()` 通过抛出 `CanonicalizationError` 拒绝整个 `source`，不返回部分 canonical YAML。异常的 `diagnostics` 是确定性排序的 `Diagnostic` 元组；每个诊断包含以下字段：

| 字段 | 本夹具的精确值 | 含义 |
| --- | --- | --- |
| `code` | `invalid-yaml` | 稳定的 YAML 语法错误分类。 |
| `path` | `$` | 文档根逻辑路径；语法解析失败时不推断不完整节点的更深路径。 |
| `message` | `unclosed flow sequence; expected ',' or ']' before end of input` | 原型定义的固定消息，不直接暴露 PyYAML 的完整异常文本。 |
| `line` | `2` | PyYAML `problem_mark` 的 1 起始行号。 |
| `column` | `1` | PyYAML `problem_mark` 的 1 起始列号。 |

`str(diagnostic)` 将位置并入消息，本夹具的精确结果为：

```text
<input>:2:1: $: invalid-yaml: unclosed flow sequence; expected ',' or ']' before end of input
```

多个诊断按行、列、诊断码、逻辑路径、消息排序；已知位置排在未知位置之前。其他未专门分类的 YAML 解析错误使用同一代码及固定消息 `invalid YAML syntax`，能取得标记时仍报告其行列。

### 观察结果

- 外层夹具是有效 JSON，无效内容是 `invalid_field` 指向的 `source` 字段。
- `tests/test_yaml_canonicalization.py` 使用本夹具断言精确错误码、路径、消息、`2:1` 位置、格式化消息和重复调用相等；另一个合成测试以不同输入顺序验证诊断排序。
- 本地命令 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v` 实际运行 3 项测试，结果为 `OK`。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json` 验证外层夹具的 JSON 语法。

### 限制

- 该反例只覆盖未闭合 flow sequence，不覆盖重复键、多文档、非字符串键、自定义 tag 或损坏编码。
- `2:1` 是输入结束处的问题标记，不是未闭合 `[` 的 `1:4` 上下文标记；路径只定位到根节点。
- 排序测试直接构造多个本地合成诊断。当前解析在首个语法错误处拒绝输入，没有实现或验证单次解析收集多个语法错误。
- JSON 解析命令只验证夹具包装可解析，不验证 YAML 拒绝行为或诊断内容。

### 未验证假设

- 假设单一 `invalid-yaml` 分类足以支持后续实验；是否满足真实恢复流程所需的错误细分尚未验证。
- 假设当前排序键适合后续诊断展示；跨 PyYAML 版本的标记位置一致性和真实项目中的多诊断需求均未验证。本契约不构成生产 API 或 Specry 架构决定。

## YAML canonicalization 边界合成夹具

`fixtures/yaml-canonicalization-boundary.json` 的 `cases` 数组包含两个本地合成边界案例；每个案例以 `name` 标识，并给出 `source`、精确文本 `expected` 和解析后的 `expected_data`。

| `name` | 边界输入 | 预期处理 |
| --- | --- | --- |
| `empty-value` | `empty:` 的值为空。 | 保留 `empty` 键并显式输出 `empty: null\n`；解析值为 `None`，再次规范化结果不变。 |
| `unicode-codepoint-preservation` | 值 `e\u0301` 由 U+0065 与组合字符 U+0301 构成，另一值 😀 是非 BMP 码点 U+1F600。 | 键排序后输出 `a: e\u0301\nz: 😀\n`；Unicode 字符保持可读，不转成 NFC `é`，重复规范化结果不变。 |

### 观察结果

- 现有 `canonicalize()` 的 `safe_load`/`safe_dump` 流程已满足这两个候选契约，因此本任务没有新增专用分支或改变其他输入行为。
- `tests/test_yaml_canonicalization.py` 分别断言空值的精确输出、键和 `None` 语义，以及 Unicode 的精确输出、码点序列、非 NFC 等价和幂等性。
- 本地命令 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v` 实际运行 5 项测试，结果为 `OK`。

### 限制

- 两个案例只覆盖 mapping 中的空值、一个分解字符序列和一个非 BMP 字符；没有定义输入大小上限，也没有覆盖空文档、空 mapping、非法 Unicode、孤立代理项或所有 Unicode 规范化形式。
- 这些结果仅对应当前本地 Python/PyYAML 环境，不能推出跨解析器、跨版本或真实项目中的一致行为。

### 未验证假设

- 假设保留原始 Unicode 码点而不是执行 NFC/NFD 适合后续数据流实验；是否符合作者需求尚未验证。
- 假设显式 `null` 比保留空标量排版更适合作为候选 canonical 输出；该选择不是已批准的 Specry 架构或生产 API 契约。
