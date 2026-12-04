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

## YAML canonicalization 固定种子格式变体

`fixtures/mutations/topic-01.json` 由 `src/generate_topic_01_mutations.py` 使用固定种子 `120111` 生成。所有变体来自同一份嵌套合成文档，包含两个有序节点、字面量 `雪😀` 和分解码点序列 `e\u0301`；不包含真实项目数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `seed` | integer | 种子键序使用的固定整数 `120111`。 |
| `expected_data` | object | 所有 `source` 经同一个安全 YAML 加载器解析后应得到的相同数据。 |
| `expected_canonical` | string | 所有变体经当前 `canonicalize()` 后应得到的同一 canonical YAML。 |
| `variants` | array | 6 个命名变体，各项包含 `name`、`format` 和 `source`。 |
| `format.indent` | integer | YAML 发射缩进宽度，为 `2` 或 `4`。 |
| `format.key_order` | string | `declared`、`seeded` 或 `reversed`；只改变 mapping 键序，不改变 sequence 顺序。 |
| `format.line_ending` | string | `LF` 或 `CRLF`，描述解析 JSON 后 `source` 字符串中的换行。 |
| `format.unicode` | string | `literal` 保留可读 Unicode，`escaped` 使用 YAML 转义；两者保持相同码点。 |

种子键序使用 `SHA-256(seed、mapping 路径、key)` 作为排序键，不依赖进程哈希随机化。各变体的格式组合如下：

| `name` | 缩进 | 键序 | 换行 | Unicode |
| --- | --- | --- | --- | --- |
| `base-indent-2` | 2 | declared | LF | literal |
| `indent-4` | 4 | declared | LF | literal |
| `order-seeded` | 2 | seeded | LF | literal |
| `order-reversed` | 2 | reversed | LF | literal |
| `crlf` | 2 | declared | CRLF | literal |
| `unicode-escaped` | 2 | declared | LF | escaped |

### 本地重放

从仓库根目录运行以下命令会原地重建夹具；重复生成的文件应逐字节相同：

```bash
python spikes/spike-12-dataflow-roundtrip/src/generate_topic_01_mutations.py
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-01.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

`tests/test_topic_01_mutations.py` 逐字节比较磁盘夹具与两次内存生成结果，并断言缩进、mapping 键序、CRLF 和 Unicode 覆盖、sequence 顺序、解析后数据等价及 canonical 文本收敛。观察边界和未验证假设记录在 `docs/research/spike-12-dataflow-roundtrip/topics/yaml-canonicalization.md` 的任务 1.11 小节；该生成器不是生产 API 或 Specry 架构决定。

## JSON canonicalization 有效合成夹具

`fixtures/json-canonicalization-valid.json` 包装同一语义 JSON 文档的两个源文本变体及其候选 canonical 结果。所有内容均为本地合成数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 原始 JSON 文本；根键顺序为 `z`、`a`，嵌套键顺序为 `snow`、`empty`，使用 CRLF 和展示性空白，`snow` 的值写作 Unicode 转义 `\u96ea`，`z` 的 array 顺序为 `[2, 1]`。 |
| `equivalent_source` | string | 与 `source` 解析后数据相同的紧凑 JSON 文本；根键顺序为 `a`、`z`，嵌套键顺序为 `empty`、`snow`，直接保留可读的 `雪`。 |
| `expected` | string | 候选规范化器的精确输出；各层 object key 按 Unicode 码点字典序排列，使用紧凑分隔符，保留 `雪` 和 array 原顺序，且恰好以一个 LF 结尾。 |
| `expected_data` | object | 三个 JSON 文本经同一个拒绝重复 key 的加载器解析后应共同得到的数据：`{"a":{"empty":null,"snow":"雪"},"z":[2,1]}`。 |

### 字段关系

记候选规范化操作是 `C`，同一个拒绝重复 key 的 JSON 加载器是 `L`。后续原型应以精确等式判定：

- `C(source) == C(equivalent_source) == expected`。
- `L(source) == L(equivalent_source) == L(expected) == expected_data`。
- `C(expected) == expected`，因此 `C(C(source)) == C(source)`。
- `expected` 中的 array 仍为 `[2,1]`，不得为了文本规范化而排序 array。

这些关系同时约束文本确定性、解析后语义等价、array 保序和幂等性；仅验证外层夹具或内嵌文本可解析不能替代这些断言。

### 观察结果

- 两个输入变体只改变 object 键顺序、展示性空白、换行风格和 Unicode 转义书写形式，不改变候选数据模型中的值或 array 顺序。
- 本任务仅新增静态夹具和说明，没有实现 `C`，也没有声明上述行为测试已经通过。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-valid.json` 验证外层夹具的 JSON 语法。

### 限制

- 该正例只覆盖嵌套 object、两个整数组成的 array、`null`、一个 Unicode 转义以及 CRLF 和展示性空白差异。
- 它不验证重复 key、分数、指数、大整数、非法 Unicode、孤立代理项、损坏编码、深层嵌套或语法错误诊断，也不证明真实项目或跨解析器行为。
- JSON 解析命令只验证夹具包装可解析，不验证内嵌 JSON 的 canonicalization、数据等价、array 保序或幂等性。

### 未验证假设

- “递归 object key 排序 + array 保序 + 紧凑分隔符 + 单一末尾 LF + Unicode 原码点保留”是否足以减少非语义文本差异，仍待后续对照实验验证。
- 只保持解析后数据等价、不保留原始 object 键顺序、空白和字符串转义形式是否满足使用需求，尚未裁决；本夹具不构成逐字无损 JSON 往返、生产 API 或 Specry 架构结论。

## JSON canonicalization 无效合成夹具

`fixtures/json-canonicalization-invalid.json` 包装一个含有重复 object key 的 JSON 文本及其预期拒绝原因。所有内容均为本地合成数据。

### 字段与预期拒绝

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 无效输入文本；同一个 object 依次定义两次键 `a`，值分别为 `1` 和 `2`。 |
| `invalid_field` | string | 固定为 `source`，明确指出缺陷位于该字段包装的 JSON 文本，而不是外层 JSON fixture。 |
| `expected_rejection` | object | 预期拒绝信息。 |
| `expected_rejection.reason` | string | 重复定义键 `a` 时必须拒绝整个输入，不得静默以后值覆盖前值或生成部分 canonical JSON。 |
| `expected_rejection.diagnostic` | object | 预期稳定诊断的精确码、逻辑路径、消息、源位置和格式化文本。 |

### 预期拒绝与稳定诊断

`canonicalize()` 通过抛出 `CanonicalizationError` 拒绝整个 `source`，不返回部分 canonical JSON。异常的 `diagnostics` 是确定性排序的 `Diagnostic` 元组；每个诊断包含以下字段：

| 字段 | 本夹具的精确值 | 含义 |
| --- | --- | --- |
| `code` | `duplicate-key` | 稳定的重复 object key 分类。 |
| `path` | `$` | 含重复键的 object 的逻辑路径；键名由消息标出。 |
| `message` | `duplicate object key "a"` | 使用 JSON 字符串表示键名，不直接暴露解析器原始异常文本。 |
| `line` | `1` | 第二次出现的键 `a` 所在的一起始行号。 |
| `column` | `10` | 第二次出现的键 `a` 的开场引号所在的一起始列号。 |

`str(diagnostic)` 将位置并入消息，本夹具的精确结果为：

```text
<input>:1:10: $: duplicate-key: duplicate object key "a"
```

多个诊断按行、列、诊断码、逻辑路径、消息排序；已知位置排在未知位置之前。JSON 语法错误使用稳定代码 `invalid-json`、根路径 `$` 和固定消息 `invalid JSON syntax`，并采用 `JSONDecodeError` 的一起始行列。重复键位置由本地源文本扫描取得；扫描只处理已经通过标准库语法解析的输入。

### 观察结果

- README 和 fixture 均将无效字段标为 `source`；具体缺陷是该字段内 object 的重复键 `a`。
- 重复 key 不等于 JSON 语法损坏；标准库默认加载该文本会得到 `{"a": 2}`，而本 Spike 的候选契约禁止这种静默覆盖。
- `tests/test_json_canonicalization.py` 使用本夹具断言精确错误码、路径、消息、`1:10` 位置、格式化消息和重复调用相等；另一个本地语法案例断言 `invalid-json` 的精确 `1:7` 位置。
- 排序测试以正序和逆序输入同一组本地合成诊断，断言输出元组及格式化文本的顺序一致。
- 本地命令 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v` 实际运行 39 项测试，结果为 `OK`。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-invalid.json` 验证外层 fixture 的 JSON 语法。

### 限制

- 该反例只覆盖根 object 中一个键重复两次；嵌套 object、array 内 object、转义等价键、跨 object 的同名键及一次出现多个重复键均未由本任务的夹具验证。
- `1:10` 定位到第二次出现的键，而不是第一次出现的键；路径定位到包含该键的 object，不保留第一次定义的位置。
- 语法测试只覆盖缺失值这一处错误，解析仍在首个语法错误处拒绝；排序测试直接构造多个诊断，不声称能够收集多个语法错误。
- 非法 Unicode、非有限数字、损坏编码、跨 Python 版本的位置一致性和大规模输入开销均未验证；JSON 解析命令只验证外层 fixture 可解析。

### 未验证假设

- 假设将重复 key 作为硬错误而不是采用先值或后值适合后续实验；该选择是否满足真实项目需求尚未验证。
- 假设 `duplicate-key`、`invalid-json` 及当前排序键足以支持后续实验；其错误细分、跨运行时稳定性和真实恢复流程适用性尚未验证。
- 上述行为仅是可替换 Spike 的合成契约，不构成生产 API、诊断 schema 或 Specry 架构决定。

## JSON canonicalization 边界合成夹具

`fixtures/json-canonicalization-boundary.json` 的 `cases` 数组包含两个本地合成边界案例；每个案例以 `name` 标识，并给出内嵌 JSON 文本 `source`、精确 canonical 文本 `expected` 和解析后的 `expected_data`。

| `name` | 边界输入 | 预期处理 |
| --- | --- | --- |
| `null-value` | `empty` 键的值是显式 `null`。 | 保留键和空值并输出 `{"empty":null}\n`；解析值为 `None`，再次规范化结果不变。 |
| `unicode-codepoint-preservation` | 源文本分别用 `e\u0301` 和代理对 `\ud83d\ude00` 表示分解码点序列及非 BMP 字符 😀。 | 键排序后输出 `{"a":"e\u0301","z":"😀"}\n`；保留 U+0065/U+0301 与 U+1F600，不转成 NFC `é`，不强制使用 ASCII `\u` 转义，且结果幂等。 |

### 观察结果

- 现有 `json.loads()`、重复 key 扫描和 `json.dumps(ensure_ascii=False, sort_keys=True, separators=(",", ":"))` 通用流程已满足这两个候选契约，因此本任务没有新增边界专用分支或改变其他输入行为。
- `tests/test_json_canonicalization.py` 分别断言 `null` 的精确输出、键和 `None` 语义，以及 Unicode 的精确输出、逐码点序列、非 NFC 等价、非 ASCII 转义和幂等性。
- 本地命令 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v` 实际运行 41 项测试，结果为 `OK`；`python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-boundary.json >/dev/null` 退出码为 0。

### 限制

- 两个案例只覆盖显式 `null`、一个分解字符序列和一个非 BMP 字符；没有定义输入大小、深度或数值上限，也没有覆盖空文档、空 object/array、孤立代理项、非法 UTF-8 或所有 Unicode 规范化形式。
- 这些结果仅对应当前本地 Python 环境，不能推出跨解析器、跨版本或真实项目中的一致行为；外层 fixture 可解析不等于内嵌 canonicalization 已验证，后者由单元测试判定。

### 未验证假设

- 假设保留显式 `null`、保留原始 Unicode 码点且不执行 NFC/NFD 适合后续数据流实验；是否符合作者和跨实现交换需求尚未验证。
- 直接输出非 ASCII 字符是本 Spike 的候选文本约定，不声称兼容外部 canonical JSON 标准；这些选择不是已批准的 Specry 架构或生产 API 契约。

## JSON canonicalization 固定种子格式变体

`fixtures/mutations/topic-02.json` 由 `src/generate_topic_02_mutations.py` 使用固定种子 `120211` 生成。6 个变体来自同一份嵌套合成文档，包含有序节点 `source`、`sink`，字面量 `雪😀` 和分解码点序列 `e\u0301`；不包含真实项目数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `seed` | integer | 种子键序使用的固定整数 `120211`。 |
| `expected_data` | object | 所有 `source` 经同一个拒绝重复 key 的 JSON 加载器解析后应得到的相同数据。 |
| `expected_canonical` | string | 所有变体经当前 `canonicalize()` 后应得到的同一 canonical JSON。 |
| `variants` | array | 6 个命名变体，各项包含 `name`、`format` 和 `source`。 |
| `format.indent` | integer | JSON 发射缩进宽度，为 `2` 或 `4`。 |
| `format.key_order` | string | `declared`、`seeded` 或 `reversed`；只改变 object 键序，不改变 array 顺序。 |
| `format.line_ending` | string | `LF` 或 `CRLF`，描述解析外层 JSON 后 `source` 字符串中的排版换行。 |
| `format.unicode` | string | `literal` 保留可读 Unicode，`escaped` 使用 JSON `\u` 转义及非 BMP 代理对；两者保持相同码点。 |

种子键序使用 `SHA-256(seed、object 路径、key)` 作为排序键，不依赖进程哈希随机化。各变体的格式组合如下：

| `name` | 缩进 | 键序 | 换行 | Unicode |
| --- | --- | --- | --- | --- |
| `base-indent-2` | 2 | declared | LF | literal |
| `indent-4` | 4 | declared | LF | literal |
| `order-seeded` | 2 | seeded | LF | literal |
| `order-reversed` | 2 | reversed | LF | literal |
| `crlf` | 2 | declared | CRLF | literal |
| `unicode-escaped` | 2 | declared | LF | escaped |

### 本地重放

从仓库根目录运行以下命令会原地重建夹具；重复生成的文件应逐字节相同：

```bash
python spikes/spike-12-dataflow-roundtrip/src/generate_topic_02_mutations.py
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-02.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

`tests/test_topic_02_mutations.py` 逐字节比较磁盘夹具与两次内存生成结果，并断言缩进、object 键序、CRLF 和 Unicode 覆盖、array 顺序、解析后数据等价及 canonical 文本收敛。实际观察、限制和未验证假设记录在 `docs/research/spike-12-dataflow-roundtrip/topics/json-canonicalization.md` 的任务 2.11 小节；该生成器不是生产 API 或 Specry 架构决定。

## JSON round-trip 恢复合成夹具

`fixtures/json-roundtrip-recovery.json` 为任务 2.16 提供本地合成字节输入及精确诊断预言。`source` 是内嵌 JSON 文本；可选 `source_hex_prefix` 以十六进制附加无法按 UTF-8 解码的前缀；`expected_rejection` 固定诊断的 `code`、`path`、`message`、`line` 和 `column`；有效对照使用 `expected_data` 固定完整链返回的数据。

| `name` | 缺陷或对照 | 候选结果 |
| --- | --- | --- |
| `corrupted-encoding` | JSON 字节前添加 `0xff`。 | `invalid-utf8`，根路径 `$`，报告零起始字节偏移 `0`。 |
| `duplicate-key` | 第一个 node object 重复定义 `id`。 | `duplicate-key`，路径 `$["nodes"][0]`，第二个 key 位于 `1:26`。 |
| `wrong-source-link` | link 的 `source` 为不存在的 `missing`。 | `missing-link-source`，路径 `$["links"][0]["source"]`。 |
| `wrong-target-link` | link 的 `target` 为不存在的 `missing`。 | `missing-link-target`，路径 `$["links"][0]["target"]`。 |
| `valid-local-control` | 两个 node 和一条有效 link。 | 完成 JSON→YAML→Markdown fenced YAML→JSON 链，数据等于 `expected_data` 且语义差异为空。 |

`src/json_roundtrip_recovery.py` 的 `recover_round_trip()` 接收 `bytes`，严格解码 UTF-8，复用 JSON canonicalization 拒绝重复 key，检查 link 引用后执行现有多格式链。测试重复调用并比较完整诊断及格式化文本；同时在调用期间禁止 `socket.connect`/`connect_ex`，断言输入 bytes 未改变。可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-roundtrip-recovery.json` 验证外层夹具语法。

### 观察结果

- `tests/test_json_roundtrip_recovery.py` 的 4 项测试覆盖上述 5 个案例，其中错误 link 测试包含 source/target 两个子案例；无效输入整体拒绝，不返回部分 round-trip 结果。
- 实际测试命令、完整套件结果以及更详细边界见 `docs/research/spike-12-dataflow-roundtrip/topics/json-canonicalization.md` 的任务 2.16 小节。

### 限制

- 样本只覆盖一个损坏字节、一个嵌套重复 key、两种缺失引用和一个微型有效图，不表示自动修复、真实项目恢复率或跨运行时保证。
- 错误 link 诊断只有稳定逻辑路径，没有源行列；socket mock 不是操作系统网络沙箱，只约束本次调用的两个连接入口。

### 未验证假设

- 严格 UTF-8、重复 key 和缺失 link 均采用硬拒绝是否适合真实恢复需求尚未裁决；这些候选诊断码和路径不是已批准的 Specry 生产 API、诊断 schema 或架构决定。

## Markdown fenced block 提取有效合成夹具

`fixtures/markdown-fenced-block-提取-valid.json` 包装证据基线 A1 的本地合成 Markdown 及其候选提取结果。输入含标题、空行和两个 fenced block，不包含真实项目数据。

### 字段

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 使用 LF 的 Markdown 文本；第 3–5 行是 info 为 `text` 的 block，第 7–10 行是 info 为 `yaml`、payload 含两空格缩进和 `雪` 的 block。 |
| `expected` | array | 按源顺序排列的两个预期 block mapping；JSON array 对应候选提取结果 tuple 的顺序。 |
| `expected[].info` | string | opening fence 的 info string 去除首尾空格和 tab 后的值；本例分别为 `text` 和 `yaml`，不按语言过滤。 |
| `expected[].content` | string | 两条 fence 行之间的精确 payload，不含 fence 行，保留缩进、字符和末尾 LF；本例分别为 `ignore\n` 和 `nodes:\n  - id: 雪\n`。 |
| `expected[].start_line` | integer | opening fence 的一起始行号；本例分别为 `3` 和 `7`。 |
| `expected[].end_line` | integer | closing fence 的一起始行号；本例分别为 `5` 和 `10`。 |

### 字段关系

记候选提取操作为 `E`。后续原型和测试应以精确等式判定：

- `E(source)` 按源顺序产生与 `expected` 逐项相等的两个 block；第一项不会被当作非 YAML 内容而丢弃。
- 第一项只提取第 4 行，第二项只提取第 8–9 行；标题、空行和 fence 行均不混入 `content`。
- 第二项 `content` 必须保留 `nodes:`、两空格缩进、`雪` 和最后一个 LF；不能用 YAML 解析后的数据等价代替文本相等。
- 连续两次 `E(source)` 的结果应相等，且调用不得修改 `source`。该操作只提取文本与位置，不解析 payload。

这些关系是供后续任务判定的候选契约，不是本任务已经观察到的提取器行为。

### 观察结果

- 静态输入包含两个不同 info 的 block，其 opening/closing 行号与 `expected` 中记录的位置一致；本任务只新增夹具和说明，没有实现 `E` 或运行提取行为测试。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-valid.json` 验证外层夹具的 JSON 语法。

### 限制

- 该正例只覆盖 LF、列 1 的三个反引号、两个不同 info、短 payload 和一个 Unicode 字符；不覆盖零 block、空 block、同 info 多 block、CRLF、缩进或长 fence、tilde fence、info 属性、未闭合 fence 或 fence 样散文。
- JSON 解析命令只验证夹具包装可解析，不验证提取顺序、payload 保真、行号、重复调用或输入不变性，也不证明完整 CommonMark、真实项目或无损 Markdown 往返行为。

### 未验证假设

- “按源顺序返回全部 block”只是候选实验口径；消费者是否应按 info 选择唯一 block，以及无匹配或多个匹配时的行为仍未裁决。
- 精确 payload 与一起始行列是否满足后续 round-trip 比较，以及提取阶段是否应始终与 payload 解析分离，均待后续实验验证；本夹具不构成生产 API、Markdown 方言或 Specry 架构决定。

## Markdown fenced block 提取无效合成夹具

`fixtures/markdown-fenced-block-提取-invalid.json` 包装一个 opening fence 未闭合的本地合成 Markdown 输入及其候选拒绝原因，不包含真实项目数据。

### 字段与预期拒绝

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `source` | string | 无效 Markdown 文本；第 3 行以 ```yaml 开启 block，payload 含两空格缩进和 `雪`，但输入结束前没有 closing fence。 |
| `invalid_field` | string | 固定为 `source`，明确指出缺陷位于该字段的 Markdown 文本，而不是外层 JSON fixture。 |
| `expected_rejection` | object | 候选拒绝信息。 |
| `expected_rejection.reason` | string | 第 3 行的 opening fence 未闭合；提取器必须拒绝整个输入，不能返回该 block 的部分 payload。 |

无效字段是 `source`，外层 fixture 本身仍是有效 JSON。记候选提取操作为 `E`，本反例的候选契约是 `E(source)` 整体拒绝输入，不把未闭合 block 的 `nodes:\n  - id: 雪\n` 当作完整 payload 返回。这里只记录拒绝原因；稳定诊断码、精确诊断消息、结果信封和多诊断排序不在本任务范围内。

### 观察结果

- 静态输入在 LF 文本的第 3 行包含列 1 的三个反引号及 info `yaml`，其后只有 payload，没有 closing fence。
- 本任务只新增静态反例和 README 说明，没有修改提取实现或新增行为测试，因此不声明拒绝行为已经由本任务测试验证。
- 可用 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/markdown-fenced-block-提取-invalid.json` 验证外层 fixture 的 JSON 语法。

### 限制

- 该反例只覆盖 LF、列 1 的三个反引号、一个未闭合 block、短 payload 和一个 Unicode 字符；不覆盖多个错误、其他 fence 语法、CRLF、损坏编码或其他无效输入。
- JSON 解析命令只验证 fixture 包装可解析，不验证拒绝行为、opening fence 位置、payload 不外泄或任何诊断内容。
- 把未闭合 fence 视为无效是当前窄子集的候选约定，不能据此推断完整 CommonMark、其他 Markdown 解析器或真实项目的行为。

### 未验证假设

- 假设整体拒绝且不返回部分 payload 适合后续 round-trip 实验；是否应恢复、自动闭合或保留错误前结果尚未验证。
- 假设拒绝原因中的第 3 行足以为后续可定位诊断提供合成预言；精确诊断 schema 及其跨实现稳定性均未裁决。本夹具不构成生产 API、Markdown 方言、诊断 schema 或 Specry 架构决定。
