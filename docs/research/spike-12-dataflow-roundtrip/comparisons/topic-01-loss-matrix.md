# Topic 01：YAML、JSON 与 Markdown 格式转换损失矩阵

本文仅对应任务 1.14，是可替换的 Phase-0 合成实验比较，不是已批准的 Specry 数据模型、格式转换协议、生产 API 或架构决定。所有路径均相对仓库根目录；输入均为本地合成数据，不访问外部模型、付费 API 或公网服务。

## 比较范围与实现观察

本矩阵使用两条现有可执行路径：

- YAML 自身往返：`canonicalize()` 经 `yaml.safe_load()` / `yaml.safe_dump()` 规范化，见 `spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py:30`。
- 多格式链：YAML → JSON → Markdown fenced JSON → YAML，见 `spikes/spike-12-dataflow-roundtrip/src/yaml_multiformat_roundtrip.py:37`。其中 Markdown 仅是固定标题加一个 `json` fenced code block，不是自然语言 Markdown、Markdown 表格或任意 Markdown 数据流语法。

JSON 与 Markdown 是链中实际生成并由测试精确断言的格式阶段；外层 `.json` 夹具是测试向量容器，不表示原型支持任意 JSON 或 Markdown 文件输入。语义差异使用解析后的 Python 数据严格比较；注释、排版、原始 mapping 键序和 YAML block 样式不属于该语义模型，因此在下表单独列为表现层损失。

## 合成实验观察：逐格式损失矩阵

每行的“可执行 fixture / 断言入口”均由本文末尾的完整 `unittest` discovery 命令实际执行，不只是用 `json.tool` 检查外层语法。

| 格式及本行范围 | 可执行 fixture / 断言入口 | 本例明确保留 | 明确损失、变化或拒绝 |
| --- | --- | --- | --- |
| **YAML：原文 → canonical YAML → canonical YAML** | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-roundtrip.json`；`test_yaml_canonicalization_roundtrip.YamlCanonicalizationRoundTripTests` 的三项测试 | 输入及两次输出经同一加载器均等于 `expected_data`；未知字段 `metadata.future_extension`、两个字串值、分解 Unicode、非 BMP 字符及 `nodes` 顺序保留；第二次输出与第一次逐字节相同。 | 三处注释 `document comment`、`inline comment`、`trailing comment` 在两次输出中均丢失；CRLF 变为 LF；mapping 键序被排序；字面量块 `|2-` 变为单引号多行样式，折叠块 `>-` 变为单行。多行的**字符串值**保留不等于原 block 样式保留。 |
| **JSON：YAML 数据 → JSON object/array/scalar → 后续链** | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json` 的 `scalar-container-and-markdown-fence`、`non-string-mapping-keys`、`json-key-collision`；`test_yaml_multiformat_roundtrip.YamlMultiformatRoundTripTests` 中对应三项测试 | 标量/容器案例的空 mapping、空 sequence、空字符串、`null`、Unicode 和多行字符串值均保留，完整链 `differences=[]`；JSON 文本按夹具的 `expected_data` 以 `ensure_ascii=False`、`indent=2`、`sort_keys=True` 精确重建。 | 非字符串 mapping key 发生 4 条 `mapping-key-type-changed`：整数 `1`、`7`，布尔 `true` 和 `null` 键均成为字符串键；这些差异在后续格式中继续存在。整数 `1` 与字符串 `"1"` 会碰撞时，转换在 `$` 以 `json-key-collision` 拒绝，不返回部分结果，也不覆盖值。原始 YAML 注释、block 样式和 mapping 键序不进入 JSON 数据模型。 |
| **Markdown：确定性 JSON → 固定 fenced JSON 包装 → JSON payload → YAML** | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json` 的 `scalar-container-and-markdown-fence` 与 `non-string-mapping-keys`；`test_scalar_container_and_markdown_fence_boundaries_are_preserved` 和 `test_non_string_mapping_keys_are_classified_after_the_full_chain` | 测试精确断言 Markdown 由固定标题 `# Dataflow document`、一个 `json` 起始 fence、完整 JSON 文本和结尾 fence 组成；JSON payload 逐字保留。多行字符串内即使含有 `json` fence 标记文本，其换行在 JSON 字符串中被转义，返回数据仍相等；返回 YAML 再解析后等于 `expected_data`。 | 在上述两个可返回案例中，**本层新增解析后数据差异为 0**；`non-string-mapping-keys` 的 4 条差异全部继承自 YAML→JSON，而非 Markdown 新增。固定标题和 fence 只是包装，不进入返回 `document`，也不保留此前的 YAML 注释、原始键序或标量样式。这里的 0 不表示通用 Markdown 无损。 |

### 损失归因汇总

1. YAML canonicalization 的损失主要是注释与表现层；本夹具同时证明未知字段和解析后多行字符串值可以保留。
2. YAML→JSON 的明确语义损失是非字符串 mapping key 的类型信息；可能发生键碰撞时，原型选择稳定拒绝而非静默覆盖。
3. JSON→固定 Markdown 包装→JSON payload 在所执行案例中没有新增数据差异，因为 JSON 文本被完整嵌入，而不是改写成另一种 Markdown 数据模型。
4. Markdown payload→返回 YAML 保持 JSON 数据，但不会逆转此前的键类型变化，也不会恢复注释、键序或 YAML 样式。因此“最终解析数据符合 `expected_data`”和“原始 YAML 文本无损”是不同命题。

## 限制

- 证据仅来自两份小型手工合成夹具及当前本地 Python、PyYAML 和标准库 JSON 环境，不代表真实项目分布，也不产生性能、规模或跨版本结论。
- YAML 语义等价使用同一个 PyYAML 加载器检查，不能发现加载器共同误解释输入与输出的情况；精确文本也未在其他解析器或版本上验证。
- JSON 案例只覆盖夹具中的字符串、布尔、整数、`null`、list、mapping 和有限容器组合；跨语言整数精度、非有限数、重复 key、损坏编码和恢复策略不在本矩阵的证据范围内。
- Markdown 行只证明固定 fenced JSON 包装。任意 Markdown 输入、自然语言说明、表格、多个代码块、 fence 变体及其数据流语义均未实现或未验证，不能从“本层新增差异为 0”推出真实 Markdown 表示无损。
- `json-key-collision` 是拒绝行为，不是成功往返后的损失计数；它不与另外 4 条 `mapping-key-type-changed` 合并计数。
- 结构差异模型不包含注释和排版，因此矩阵中的表现层损失来自专门文本断言，而不是 `compare_semantics()` 的差异总数。

## 未验证假设与未决产品选择

- 假设“解析后数据等价 + 显式结构差异 + 单独记录表现层损失”足以作为本轮比较口径；真实 authoring 是否必须保留注释、键序、引号和多行样式尚未裁决。
- 假设把非字符串键字符串化并报告差异是可接受的研究基线；长期契约应允许转换、保留扩展类型还是直接拒绝所有非字符串键，仍是未决产品选择。
- 假设固定 fenced JSON 是有用的 Markdown 对照基线；它是否满足真实 Markdown 使用场景、哪些 Markdown 内容应进入语义模型，均未验证。
- 上述假设和选择均不批准 Specry 架构、生产 API、诊断 schema 或任何一种格式作为最终格式。

## 本地重放与实际结果

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-roundtrip.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json >/dev/null
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-03 的实际结果：

1. 两条 `json.tool` 命令退出码均为 0；这只验证夹具容器语法。
2. 完整 `unittest` discovery 实际运行 **26 项测试**，结果为 **`OK`**。矩阵引用的 3 项 YAML round-trip 测试和 4 项多格式测试均包含在其中；另外 19 项是本 Spike 既有测试。
3. 本次没有新增或修改原型实现，也没有改变既有夹具和测试；矩阵复用的可执行入口均真实通过。
