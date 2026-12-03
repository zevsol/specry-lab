# YAML canonicalization：证据基线

本文前半部分对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md:5` 的任务 1.1，文末追加任务 1.7 的边界实验记录。它是可替换的 Phase-0 研究材料，不是已批准的 Specry 数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；任务 1.1 建立基线时只阅读仓库材料，任务 1.7 的实际原型观察和测试命令另行标明。

## Evidence

### 仓库观察

| ID | 来源路径 | 可定位观察 | 对本主题的支持边界 |
| --- | --- | --- | --- |
| E1 | `spikes/spike-01-yaml-projector/loader.py:40-78` | `load_project()` 读取 UTF-8 YAML，使用 PyYAML `SafeLoader` 构造单个文档，并返回 `document` 与 `diagnostics`；语法错误归入 `invalid-yaml`。 | 证明既有原型有本地 YAML 解析和诊断边界；代码没有 YAML 发射或规范化步骤。 |
| E2 | `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml:1-26`；`spikes/spike-01-yaml-projector/README.md:32-44` | 有效合成输入是含 `operations`、`data_nodes`、`slices` 三个列表的 mapping，记录通过显式 ID 和引用字段关联。 | 提供可复用的数据流语义样例；它不是 canonical YAML 样例，也未定义排版、注释或往返契约。 |
| E3 | `spikes/spike-01-yaml-projector/projector.py:18-26,62-85`；`spikes/spike-01-yaml-projector/tests/test_projector.py:19-66,68-152` | 投影器按 ID 排序操作、切片和数据流节点，按 `(source, target, kind)` 排序边；测试断言重复投影及 JSON 序列化文本相等。 | 支持“稳定排序可用于确定性实验”这一窄观察；输出是字典/列表及 JSON 文本，不证明 YAML 文本规范化或幂等性。 |
| E4 | `spikes/spike-01-yaml-projector/loader.py:14-37,56-78`；`spikes/spike-01-yaml-projector/tests/test_loader.py:82-133` | 既有诊断包含 `code`、`path`、`message` 及可用的源位置；测试覆盖重复 ID、缺失 ID、悬空引用和重复运行诊断相等。 | 提供可定位、可重复诊断的既有先例；不证明重复 YAML key、编码损坏或所有解析错误均已覆盖。 |
| E5 | `openspec/changes/spike-12-dataflow-roundtrip/specs/dataflow-format-roundtrip/spec.md:9-52`；`openspec/changes/spike-12-dataflow-roundtrip/design.md:21-24` | 当前 Spike 要求命名本地合成夹具、确定性结果、稳定可行动诊断、本地 `unittest` 验证及无外部服务副作用。 | 这是后续实验的约束，不是 YAML canonicalization 已实现或已测试的证据。 |

### 候选输入/输出契约（待后续原型验证）

以下定义仅用于让后续合成实验可判定，不从上述观察推导出产品契约。

**输入**

- 规范化操作记为 `C(source)`；`source` 是包含恰好一个 YAML 文档的 Unicode 字符串，而不是文件路径或已解析对象。命名 JSON 夹具可在后续任务中包装该字符串，以保留 CRLF、缩进和键顺序等变体。
- 首轮有效子集限定为：根节点是 mapping，mapping key 是字符串，value 可递归包含 mapping、sequence 及 `null`、布尔、十进制整数或字符串标量。sequence 顺序属于数据语义。
- 首轮不声称支持多文档、非字符串 key、自定义 tag、锚点/别名、非有限浮点数或任意 YAML 表现层保留；遇到无效或超出子集的输入时不得静默生成部分结果。

**输出**

- 有效输入产生一个 canonical YAML 字符串；无效输入产生稳定、可定位的诊断（至少含诊断码和逻辑路径，能取得时含源行列），且不返回部分 canonical 文本。具体结果信封和诊断码由后续测试固定。
- mapping 在各层按 key 的 Unicode 码点字典序排列，sequence 保持原顺序；输出统一使用 LF，以恰好一个 LF 结尾，非 ASCII 字符保持可读而不强制转义。
- 对首轮支持的数据模型，输入与输出解析后的数据相等；相同数据的合法键顺序、缩进和 CRLF/LF 变体得到相同输出，并满足 `C(C(source)) == C(source)`。
- 首轮等价只针对解析后的数据，不承诺保留注释、原始键顺序、引号或块样式；这些损失是否可接受仍是下述 Unknown，不能被描述为无损 YAML 往返。

## Unknown

**U1 — canonicalization 的等价目标尚未裁决。** 后续实验应只保持上述数据模型等价，还是必须保留注释、锚点/别名、原始键顺序及标量样式？E1—E4 只覆盖解析、诊断和投影，没有 YAML 发射或表现层往返证据；E3 的排序实现也不能回答用户是否需要声明顺序。需要用同一语义文档的注释、键顺序、引号和多行字符串变体逐项记录“保留/丢失”，再由有权决策者确定契约；当前不作无损保留或产品采用结论。

## Acceptance

### A1：键顺序、CRLF 与 Unicode 的确定性正例

这是供后续实现判定的**合成验收预言**，本次未运行。输入为：

```python
source = "z: 2\r\na: 雪\r\n"
```

候选契约要求 `C(source)` 的精确结果为：

```python
expected = "a: 雪\nz: 2\n"
```

同一本地单元测试必须同时断言：

1. `C(source)` 等于 `expected`，不是只比较解析后的对象。
2. 输入与输出经同一安全 YAML 加载器解析后均等于 `{"z": 2, "a": "雪"}`。
3. 连续两次规范化结果相等，且 `C(C(source)) == C(source)`。
4. 将输入改为 `"a: 雪\nz: 2\n"` 后仍得到 `expected`，证明 canonical 输出不依赖输入键顺序或换行风格。

任一项不满足即失败；不得以“YAML 仍可解析”替代精确文本、语义相等和幂等性检查。

## Limitations

- 任务 1.1 的上述内容是文档级基线；该任务没有新增原型、夹具或测试，也没有重放 Spike-01 的测试，因此该部分不新增测试通过声明。
- 证据来自既有的小型单文件合成实验和当前源码阅读，不覆盖真实项目分布、跨文件合并、版本迁移、多人编辑、性能或生产级恢复。
- A1 只覆盖两个字符串 key、一个整数、一个 Unicode 字符串和 CRLF；它不能验证 sequence、多行字符串、注释、锚点、重复 key 或损坏编码行为。

## Unverified assumptions

- 假设“递归 key 排序 + LF + 单一末尾换行”足以减少非语义文本差异，并足以作为后续往返比较的起点；该假设尚无本 Spike 的对照实验支持，可能需要替换。
- 假设先限定数据模型等价能让损失可判定；这是否满足真实作者对注释和排版的需要未验证，也不构成对 YAML 作为 Specry 最终格式的选择。

## 任务 1.7：边界合成实验

### 合成观察

输入来自 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-boundary.json`，实现是 `spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py`，断言位于 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization.py`。

| 案例 | 合成边界 | 观察到的候选处理 |
| --- | --- | --- |
| `empty-value` | `empty:` 没有显式值。 | `canonicalize()` 保留该键并返回精确文本 `empty: null\n`；安全加载结果为 `{"empty": None}`，且 `C(C(source)) == C(source)`。 |
| `unicode-codepoint-preservation` | `a` 的值是 U+0065、U+0301 两个码点，`z` 的值是非 BMP 字符 😀（U+1F600）。 | 返回 `a: e\u0301\nz: 😀\n`；测试逐码点断言分解序列和 U+1F600 未改变，并明确排除把前者改为 NFC `é`；结果幂等。 |

现有通用 `safe_load`/`safe_dump` 流程已经产生上述结果，因此本任务只增加命名夹具和显式测试，没有添加边界专用实现分支。2026-12-03 在本地运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 5 项测试，结果为 `OK`。这些只是当前合成输入上的原型观察，不是产品采纳结论。

### 限制

- 本实验没有定义或测试长度、深度、整数或节点数量上限；“边界”仅指空值和所列 Unicode 码点组合。
- 空值案例不覆盖空文档、空 sequence 或空 mapping；Unicode 案例不覆盖孤立代理项、非法标量、双向控制字符、其他规范化形式或跨 PyYAML 版本行为。
- 精确输出断言只证明当前环境下该实现的确定性，不证明不同 YAML 解析器会产生相同文本，也不代表真实项目分布。

### 未验证假设

- 假设空标量显式化为 `null` 是后续比较所需的候选行为；是否应保留原始空标量样式尚未裁决。
- 假设 canonicalization 应保留 Unicode 码点而不执行 NFC/NFD；这一数据等价选择尚未经过真实 authoring 需求验证。
- 后续仍需独立决策这些候选行为是否进入长期契约；本实验不批准 Specry 架构、生产 API 或 YAML 作为最终格式。

## 任务 1.11：固定种子格式变体

本节只记录任务 1.11 的本地合成实验，不扩展为后续注释、未知字段、多行字符串或跨格式往返契约。生成器是 `spikes/spike-12-dataflow-roundtrip/src/generate_topic_01_mutations.py`，夹具是 `spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-01.json`，测试是 `spikes/spike-12-dataflow-roundtrip/tests/test_topic_01_mutations.py`。

### 观察结果（合成实验）

- 固定种子为 `120111`。同一个嵌套 mapping/sequence 合成文档生成 6 个命名 YAML 文本：2 空格基线、4 空格缩进、种子 mapping 键序、反向 mapping 键序、CRLF，以及 Unicode 转义。基线保留字面量 `雪😀` 与 U+0065/U+0301 组成的 `e\u0301`；转义变体只包含 ASCII YAML 文本。
- 种子键序以 `SHA-256(seed、mapping 路径、key)` 的十六进制摘要排序；sequence 不参与重排。`order-reversed` 是独立对照，不由随机选择产生。6 个 `source` 经当前 PyYAML `safe_load()` 后都等于夹具中的 `expected_data`，节点顺序均为 `source` 后 `sink`。
- 6 个 `source` 经当前 `canonicalize()` 后都得到夹具中的同一 `expected_canonical`。该观察只说明本原型对本组合成输入的解析后数据等价与 canonical 文本收敛，不表示保留原始缩进、键序、换行或 Unicode 书写形式。
- 从仓库根目录连续两次运行 `python spikes/spike-12-dataflow-roundtrip/src/generate_topic_01_mutations.py`，两次 stdout 报告的夹具 SHA-256 都是 `62ff29a1c0f738f1d1b53fab1e90c51478ef3d468ad0c2ca730d3906af2ea0e7`。测试另将磁盘字节与两次内存 `render_fixture()` 结果直接比较。
- `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-01.json >/dev/null` 退出码为 0。完整命令 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v` 实际运行 **19 项测试**，结果为 **`OK`**；其中 5 项是本任务新增测试。所有输入均在本地，未调用外部模型、付费 API 或公网服务。

### 限制

- 样本只有一个很小的合成文档、两个 sequence 项、两个 Unicode 片段和 6 个格式变体，不代表真实项目分布，也不产生性能、恢复或跨格式结论。
- “可重复生成”由当前本地环境中的连续运行和逐字节单元测试支持。SHA-256 排序不依赖进程哈希随机化，但精确 YAML 文本仍绑定当前 Python/PyYAML 发射行为；尚未验证其他版本、解析器或操作系统。
- 外层 JSON 将 CRLF 编码为 `\r\n` 转义，解析后 `source` 才含实际 CRLF 码点。`json.tool` 只验证外层 JSON 语法，换行与语义断言由单元测试完成。
- 固定种子只提供可重复的 mapping 键序，不模拟真实键序分布。Unicode 转义、NFC/NFD 需求、非法 Unicode、注释、锚点、多行字符串、未知字段和损坏编码均不在本任务证据范围内。

### 未验证假设

- 假设这 6 个格式变体足以作为后续 YAML round-trip 实验的固定输入起点；它们是否覆盖真实 authoring 工具产生的常见差异仍未验证。
- 假设解析后数据等价与 canonical 文本收敛是本阶段足够的观察指标；原始格式是否必须保留、哪些损失可接受仍待独立产品决策。
- 假设当前种子摘要路径方案适合后续重放；跨 PyYAML 版本的逐字节稳定性尚未验证。本实验不批准 Specry 架构、生产 API 或 YAML 作为最终格式。

## 任务 1.12：注释、未知字段与多行字符串组合 round-trip

本节只记录当前 `canonicalize()` 在一个本地合成 YAML 文档上的往返观察。夹具是 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-roundtrip.json`，测试是 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization_roundtrip.py`，实现沿用 `spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py`，没有新增生产 API。

### 观察结果（合成实验）

- 名为 `comments-unknown-fields-multiline-crlf` 的输入组合了 CRLF、非 canonical 键序、文档/行尾/末尾三处注释、相对任务 1.11 基线文档未知的 `metadata.future_extension`、字面量块 `|2-` 和折叠块 `>-`。所有内容均为合成数据。
- `C(source)` 逐字等于夹具的 `expected_canonical`，且 `C(C(source)) == C(source)`。输入、第一次 canonical 输出和第二次 canonical 输出经同一 `yaml.safe_load()` 后都等于夹具的 `expected_data`；`nodes` 顺序保持为 `source`、`sink`。
- 未知字段在第一次和第二次 canonical 输出中都精确保持为 `{"enabled": True, "limits": [1, 2]}`。字面量值精确保持为 `"first line\nsecond line"`（没有末尾 LF），折叠值精确保持为 `"alpha beta"`。这些是解析后数据保留，不是原始 YAML 表现层保留。
- `document comment`、`inline comment`、`trailing comment` 三段注释文本在第一次和第二次输出中均不存在。字面量块由 `|2-` 改为精确片段 `"  literal: 'first line\n\n    second line'\n"`；折叠块由 `>-` 改为精确片段 `"  folded: alpha beta\n"`。测试还断言输出不含 CR，并通过完整 canonical 文本断言键序和其他排版规范化。
- 2026-12-03 从仓库根目录运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **22 项测试**，结果为 **`OK`**；其中 3 项是本任务新增测试。实验未调用外部模型、付费 API 或公网服务。

### 限制

- 证据仅覆盖一个小型合成 mapping/sequence 文档、三处注释、一个未知嵌套 mapping、两个字多行标量，以及当前本地 Python/PyYAML 环境；不代表真实项目分布、其他解析器或跨版本逐字节稳定性。
- “未知字段”只表示它不在任务 1.11 的 `BASE_DOCUMENT` 中。当前通用 YAML 解析—发射路径没有 schema 白名单，因此该观察不证明任何特定 Specry schema 的前向兼容、校验、迁移或未知字段语义。
- 多行案例只覆盖 strip chomp 下的一个显式缩进字面量块和一个折叠块；没有覆盖 `|`、`|+`、空行、更复杂缩进、非字符串标量或注释与节点的关联。精确的单引号多行输出是当前发射行为，不是通用 YAML 规范结论。
- 本任务没有测试损坏输入、重复 key、锚点/别名、跨格式转换或恢复，也没有判断注释和样式损失是否可接受。

### 未验证假设

- 假设解析后数据等价加未知字段原样通过足以作为本轮 YAML round-trip 的观察标准；它是否满足真实 authoring 和前向兼容需求尚未验证。
- 假设把注释丢失、多行块样式改变与字符串值丢失分开断言有助于后续损失分类；哪些表现层信息必须进入长期契约仍待独立决策。
- 本实验不批准 Specry 架构、生产 API、schema 演进策略或 YAML 作为最终格式。

## 任务 1.13：YAML→JSON→Markdown→YAML 多格式链边界

本节只记录任务 1.13 的本地合成实验。A 是 YAML，B 是 JSON 文本，C 是包含该 JSON 的 Markdown fenced code block，最后一个 A 是从 C 的 JSON payload 重新发射的 YAML。夹具为 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json`，实现为 `spikes/spike-12-dataflow-roundtrip/src/yaml_multiformat_roundtrip.py`，测试为 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_multiformat_roundtrip.py`。

### 观察结果（合成实验）

- `scalar-container-and-markdown-fence` 组合空 mapping、空 sequence、空字符串、`null`、分解 Unicode 序列、非 BMP 字符，以及内含 ```json fence 文本的多行字符串。完整链返回的解析后数据与输入相等，`differences` 为空；JSON、Markdown 和返回 YAML 的测试预言均可从夹具重放，重复运行结果相等。
- `non-string-mapping-keys` 中的整数、布尔和 `null` mapping key 经 JSON object 后成为字符串 key。完整链没有把这些变化当作无损结果：返回的 `differences` 含 4 条 `mapping-key-type-changed`，分别定位到 `$["1"]`、`$["nested"]["7"]`、`$["nested"]["null"]` 和 `$["nested"]["true"]`，并精确记录原类型与 `str`。测试同时断言返回数据确实包含转换后的字符串 key。
- `json-key-collision` 使用两个不同的 YAML key：整数 `1` 与字符串 `"1"`。它们会成为同一个 JSON object key，因此原型在 `$` 返回稳定诊断 `json-key-collision`，不返回部分链结果，也不让后值覆盖前值。重复调用的诊断相等。
- 通用结构比较另有合成测试，确认 mapping 新增/删除、sequence 新增、标量类型变化和值变化分别归为 `mapping-key-added`、`mapping-key-removed`、`sequence-item-added`、`type-changed` 和 `value-changed`，而不是只报告布尔“不相等”。
- 2026-12-03 从仓库根目录运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **26 项测试**，结果为 **`OK`**；其中 4 项是本任务新增测试。`python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json >/dev/null` 退出码为 0。实验未调用外部模型、付费 API 或公网服务。

### 限制

- C 只是包装确定性 JSON 的 Markdown fenced code block，不是自然语言 Markdown、表格或任意 Markdown 数据流语法的解析器。本实验不能证明真实 Markdown 表示具有相同往返行为。
- 样本仅含三个小型本地合成案例和当前 Python/PyYAML/标准库 JSON 环境；不覆盖跨解析器、跨运行时、跨语言整数精度、真实项目分布、性能或恢复策略。
- JSON 转换只实验字符串、布尔、整数、`null`、有限浮点数、list 和 mapping；非字符串 key 仅支持本例涉及的布尔、整数和 `null` 转换。其他类型不属于本任务验证范围。
- 语义比较针对解析后的 Python 数据并使用严格类型检查；注释、排版、原始 mapping key 顺序和 YAML block 样式不在其语义模型中。结构差异分类测试使用直接构造的数据，不是额外一次完整多格式链。
- `mapping-key-type-changed` 是本次实验对 JSON 表示差异的分类，不表示这种 key 强制转换适合生产数据；键碰撞案例反而证明某些转换必须拒绝。

### 未验证假设

- 假设“显式结构差异列表 + 键碰撞拒绝”足以防止本组合成案例中的语义差异被静默丢弃；它是否满足真实工具链的错误恢复和呈现需求尚未验证。
- 假设 JSON object key 字符串化应作为差异报告而不是静默规范化；长期契约应选择允许转换、保留扩展类型还是拒绝所有非字符串 key，仍待独立决策。
- 假设 fenced JSON 是后续比较有用的 Markdown 对照基线；其必要性和可接受的信息损失均未裁决。本实验不批准 Specry 架构、生产 API、格式转换协议或诊断 schema。

## 任务 1.16：损坏输入与错误链接恢复前置校验

本节只记录任务 1.16 的本地合成实验。命名夹具为 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-roundtrip-recovery.json`，候选前置校验为 `spikes/spike-12-dataflow-roundtrip/src/yaml_roundtrip_recovery.py`，测试为 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_roundtrip_recovery.py`。`recover_round_trip()` 接收内存字节，先执行 UTF-8 解码和 YAML 节点校验，再交给现有多格式往返原型；没有文件上传、远程解析或外部模型步骤。

### 观察结果（合成实验）

| 案例 | 合成缺陷 | 精确稳定分类与位置 | 拒绝行为 |
| --- | --- | --- | --- |
| `corrupted-encoding` | 有效 YAML 字节前加入 `0xff`。 | `invalid-utf8`，路径 `$`，消息报告零起始字节偏移 `0`。 | 不解码为替换字符，不进入往返转换。 |
| `duplicate-key` | `nodes[0]` 中重复声明 `id`，后值 `alias` 会覆盖 `source`。 | `duplicate-key`，路径 `$["nodes"][0]`，位置 `3:3`。 | 不采用 PyYAML 默认的后值覆盖结果。 |
| `wrong-link` | `links[0].target` 指向不存在的节点 ID `missing`。 | `missing-link-target`，路径 `$["links"][0]["target"]`，位置 `6:11`。 | 不返回含悬空引用的部分往返结果。 |

- 每个无效案例都精确断言 `code`、`path`、`message`、`line` 和 `column`；同一内存输入连续调用两次，诊断元组和异常字符串完全相等。诊断排序沿用本地 `Diagnostic`/`CanonicalizationError` 的确定性排序。
- 三个无效案例及有效对照都在调用期间禁止 `socket.socket.connect` 和 `connect_ex`；输入字节的快照在调用前后相同。有效 `valid-local-control` 仍完成本地 YAML→JSON→Markdown→YAML 往返，解析后数据等于夹具预言，`differences` 为空，重复结果相等。
- 2026-12-03 从仓库根目录运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **34 项测试**，结果为 **`OK`**；其中 4 项属于本任务。测试和夹具均为本地合成数据，未调用外部模型、付费 API 或公网服务。

### 限制

- 当前候选行为是**拒绝整个无效输入并提供诊断**，不是自动修复、容错解码、重复 key 合并或部分图恢复；测试没有证明这些其他恢复策略可行。
- 样本只覆盖起始位置的非法 UTF-8 字节、一个嵌套字符串 key 重复和一个缺失 target；没有覆盖所有编码损坏位置、非标量或复杂 key、缺失 source、多个错误同时出现、跨文件引用或真实项目分布。
- 错误链接检查仅针对本夹具的 `nodes[].id` 与 `links[].source/target` 结构。它不构成任务 1.17 所需的跨格式 unit ID、node ID 与 source link 一致性证据。
- socket 拦截和字节快照只约束被测调用的网络入口与内存输入不变性，不是通用安全沙箱，也不证明其他代码或解析器没有副作用。精确行列对应当前本地 Python/PyYAML 环境。

### 未验证假设

- 假设这三个诊断码和字段足以支持本轮可重复比较；真实恢复界面是否需要其他严重级别、修复建议或多诊断聚合尚未验证。
- 假设在往返前拒绝重复 key 和悬空链接比静默覆盖或输出部分结果更适合本实验；长期交互与恢复契约仍待独立决策。
- 尚未验证不同 Python/PyYAML 版本、其他 YAML 解析器或真实 authoring 数据上的诊断位置和分类一致性。本实验不批准 Specry 架构、生产 API、诊断 schema 或恢复策略。

## 任务 1.17：跨格式引用一致性纵向用例

本节只记录任务 1.17 的本地合成实验。命名夹具为 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-reference-consistency.json`，测试为 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_reference_consistency.py`；转换沿用 `spikes/spike-12-dataflow-roundtrip/src/yaml_multiformat_roundtrip.py`，没有新增生产 API 或修改既有转换行为。

### 观察结果（合成实验）

- `unit-node-source-link-vertical-trace` 使用两个合成 unit、四个合成 node 和三条合成 link。node 以 `unit_id` 指向 unit，link 以 `source`/`target` 指向 node；`link.normalize_write` 跨 unit 连接 `unit.collect` 与 `unit.publish`，另外两条 link 覆盖 unit 内部引用。输入故意采用非排序的 mapping/sequence 声明次序，追溯表则按 ID 排序，以便把引用检查与文本顺序分开。
- 测试分别解析 YAML 输入、JSON 文本、Markdown fenced JSON payload 和返回 YAML，而不是只检查最终 `document`。每个阶段都与同一份夹具 `expected_trace` 精确比较：`unit_to_nodes`、`node_to_unit`、`node_to_source_links`，以及逐 link 的 `source_node_id`、`source_unit_id`、`target_node_id`、`target_unit_id`。因此可从 unit 找到 node 和 outgoing source link，也可从 source link 找回 source/target node 及所属 unit。
- 测试断言各阶段 ID 数量与原始列表长度一致，避免索引构造静默覆盖重复 ID；对 node 所属 unit、link 两端 node 及其 unit 反向成员关系也逐项断言。四个阶段的解析后文档相等，完整链 `differences` 为空，重复调用结果相等。
- 2026-12-03 从仓库根目录运行 `python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-reference-consistency.json >/dev/null`，退出码为 0；运行 `python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v`，实际执行 **35 项测试**，结果为 **`OK`**，其中 1 项是本任务新增测试。输入和代码均在本地，本任务未调用外部模型、付费 API 或公网服务。

### 限制

- 这是一个有效输入的纵向案例，不证明无效 unit 引用、重复 ID、缺失 source/target、跨文件引用或自动恢复行为；任务 1.16 的错误链接诊断也不因本测试而扩展到 unit 引用。
- 本例的 `source link` 仅指合成数据流图中的 `links[].source` 关系，不是文件系统路径、URI、源码位置或外部资源链接；测试没有读取或解析任何外部链接目标。
- Markdown 阶段仍是固定标题中的完整 JSON payload，不是自然语言 Markdown、表格或任意 Markdown 引用语法。四个阶段由同一原型生成和解析，不能推出其他转换器、解析器、运行时或真实项目具有相同行为。
- 追溯帮助函数位于单元测试中，仅服务于该固定合成结构；它不是通用图索引、schema 校验器或 Specry 数据模型。ID 数量检查只防止本例索引覆盖，不构成全局身份或命名空间方案。

### 未验证假设

- 假设 `units[].id`、`nodes[].id/unit_id`、`links[].id/source/target` 足以表达本轮引用一致性实验；这些字段只是合成夹具约定，真实 Specry 是否需要相同结构尚未裁决。
- 假设由 `unit_to_nodes` 与 `node_to_source_links` 组合出的反向追溯满足本阶段验收；长期模型是否需要显式反向字段、稳定链接身份或跨文档作用域仍未验证。
- 尚未验证真实 authoring 数据中的引用分布、ID 迁移、别名、版本升级及跨解析器一致性。本实验不批准 Specry 架构、生产 API、引用 schema 或任何格式作为最终格式。
