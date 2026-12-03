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

### 预期拒绝

后续原型应拒绝整个 `source` 并说明未闭合的 flow sequence，不得返回部分 canonical YAML。本夹具不固定诊断码、精确位置或消息排序。

### 观察结果

- 外层夹具是有效 JSON，无效内容是 `invalid_field` 指向的 `source` 字段。
- 本任务仅新增静态夹具和说明，没有增加无效输入行为测试，也不声明现有规范化器已经满足稳定诊断契约。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json` 验证外层夹具的 JSON 语法。

### 限制

- 该反例只覆盖未闭合 flow sequence，不覆盖重复键、多文档、非字符串键、自定义 tag 或损坏编码。
- JSON 解析命令只验证夹具包装可解析，不验证 YAML 拒绝行为或诊断内容。

### 未验证假设

- 精确诊断码、源位置和稳定排序仍待后续行为测试固定；本夹具的预期拒绝原因不构成生产 API 或 Specry 架构决定。
