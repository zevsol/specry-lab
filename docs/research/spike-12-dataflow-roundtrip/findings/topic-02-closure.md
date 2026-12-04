# Topic 02 closure：round-trip 保证与边界

本文对应任务 2.18，归纳 JSON canonicalization 主题的本地 round-trip 证据。它是可替换的 Phase-0 Spike 总结，不是已批准的 Specry 数据模型、格式转换协议、生产 API 或架构决定。所有输入均为仓库内的合成数据；本任务未调用外部模型、付费 API 或公网服务，也未修改原型、测试、fixture 或 OpenSpec 任务状态。

下文“保证”仅指当前原型在指定 fixture 上由本地测试精确断言的行为，不表示对任意 JSON、YAML 或 Markdown 输入的通用契约。记 `C` 为 `canonicalize()` 的 JSON 自身规范化，记 `R` 为 JSON → YAML → 固定 Markdown fenced YAML → JSON 的多格式链，记 `P` 为先做 UTF-8、JSON 与 link 预检再调用 `R` 的 `recover_round_trip()`；三者分别由 [F2]、[F3]、[F4] 及其测试约束。

## Fixture 与可执行断言索引

| ID | 命名 fixture | 覆盖范围与断言入口 |
| --- | --- | --- |
| [F1] | `fixtures/mutations/topic-02.json` | 固定种子 `120211` 的 6 个格式变体；[T1] 逐字节重放 fixture，并断言解析数据、canonical 文本、array 顺序、CRLF 与 Unicode。 |
| [F2] | `fixtures/json-canonicalization-roundtrip.json` | 注释状字符串、未知字段、多行字符串值、CRLF，以及实际注释和字面换行反例；[T2] 断言两次 `C` 的精确文本、数据等价、幂等、保留项、丢失项和拒绝诊断。 |
| [F3] | `fixtures/json-multiformat-roundtrip.json` | `R` 的标量/容器、数值边界、Markdown fence 文本、转义等价重复 key、非有限数及显式故障注入；[T3] 断言中间 YAML/Markdown、返回 JSON、结构差异和稳定拒绝。 |
| [F4] | `fixtures/json-roundtrip-recovery.json` | 损坏 UTF-8、重复 key、错误 source/target link 和有效本地对照；[T4] 断言精确诊断、输入 bytes 不变、重复调用一致及禁止 socket 连接时仍可执行。 |
| [F5] | `fixtures/json-reference-consistency.json` | 2 个 unit、4 个 node、3 个 link 的纵向引用；[T5] 在 JSON 输入、YAML、Markdown payload、JSON 输出四阶段逐一对照 `expected_trace`。 |

逐格式损失归因另见 [topic-02-loss-matrix.md](../comparisons/topic-02-loss-matrix.md)；分任务基线见 [json-canonicalization.md](../topics/json-canonicalization.md)。这两份材料不扩大本文以 [F1]—[F5] 为边界的结论。

## 观察结果：可重放的 round-trip 保证

| ID | 仅适用于所列 fixture 的保证 | 证据 |
| --- | --- | --- |
| G1 | 对 2/4 空格缩进、declared/seeded/reversed object 键序、LF/CRLF、字面量/转义 Unicode 的 6 个变体，解析数据均等于 `expected_data`，`C(source)` 均等于同一 `expected_canonical`；`nodes` 顺序保持 `source`、`sink`，`雪😀` 与分解序列 `e\u0301` 的码点保持。磁盘 fixture 还与两次内存生成结果逐字节相同。 | [F1]、[T1] |
| G2 | 对含注释状字符串、未知字段和多行字符串值的输入，`C(source) == expected_canonical` 且 `C(C(source)) == C(source)`；原文及两次输出经同一 JSON loader 均等于 `expected_data`。`metadata.future_extension`、两个多行字符串值、注释状字符串、Unicode 数据和 `nodes` 顺序按 fixture 保留。 | [F2]、[T2] |
| G3 | 对 `scalar-containers-unicode-and-markdown-fence` 与 `numeric-type-and-value-boundaries`，完整 `R` 的 `differences == ()`，返回 document 与输出 JSON 的解析数据均等于 `expected_data`，中间 YAML、固定 Markdown 包装和最终 JSON 均被逐字断言，重复调用相等。所列空容器、标量、Unicode、多行值、数值类型、负零符号、大整数值及字符串值内的 `yaml` fence 标记文本在当前运行时保持。 | [F3] 的前两个 case、[T3] |
| G4 | 对 `valid-local-control`，`P` 返回 `expected_data` 且 `differences == ()`，重复结果相等，输入 bytes 不变；该成功路径在 `socket.connect` 与 `connect_ex` 被替换为抛错的测试条件下完成。 | [F4] 的同名 case、[T4] |
| G5 | 对纵向引用 case，JSON 输入、YAML、Markdown fenced YAML payload、JSON 输出四阶段的解析 document 完全相同，且每阶段都精确重建 `expected_trace` 中的 unit→nodes、node→unit、node→source links 与 source-link trace；完整 `R` 为 `differences == ()`，重复调用相等。 | [F5]、[T5] |

## 观察结果：损失、变化与拒绝边界

| ID | 已观察行为 | 证据 |
| --- | --- | --- |
| B1 | `C` 不是原文无损往返：CRLF 和展示性空白消失，object 键被排序，Unicode 转义及 `alpha\u000abeta` 的换行转义书写改为另一等价形式；与此同时，[G2] 所述解析后字符串值仍保留。`R` 也不保留原始 JSON 排版、object 键序或数字词法，且会改变 YAML 引号、多行样式和数字拼写；这些表现层变化不计入 `differences`。 | [F1]、[F2]、[F3] 的前两个 case；[T1]—[T3] |
| B2 | 实际 `//` 或 `/* */` 注释前缀在 `1:1` 以 `invalid-json` 整体拒绝，字符串内未转义换行在 `1:20` 以同码拒绝；它们不是被静默删除后成功往返。相反，[F2] 中作为字符串数据的注释状文本按 [G2] 保留。 | [F2] 的 `comment_prefixes`、`comment_rejection`、`literal_newline_*`；[T2] |
| B3 | `R` 对转义等价的 `"a"`/`"\u0061"` 重复 key 报 `$`、`1:14` 的 `duplicate-key`，对 `1e400` 产生的非有限运行时浮点数报 `$["value"]` 的 `non-finite-number`；两者均不返回部分链结果，不能与成功往返后的损失混算。 | [F3] 的后两个 case、[T3] |
| B4 | `P` 对 byte offset 0 的 `0xff` 前缀报 `invalid-utf8`；对重复 `id` 报 `$["nodes"][0]`、`1:26` 的 `duplicate-key`；对不存在的 source/target 分别报对应逻辑路径的 `missing-link-source`/`missing-link-target`，且这两类 link 诊断没有源行列。四种情况均整体拒绝、重复诊断一致且输入 bytes 不变；这些是预检拒绝，不是自动修复。 | [F4] 的前四个 case、[T4] |
| B5 | `semantic_difference_probe` 的 7 条差异来自测试对 YAML 返回值的显式故障注入，覆盖 mapping/sequence 增删、值变化和两类类型变化；它只证明 `R` 会返回并分类这些差异，不证明转换器会自然产生它们。 | [F3] 的 `semantic_difference_probe`、[T3] |

因此，[F1]—[F5] 共同支持的窄结论是：**当前实验可以区分“指定数据模型在链后等价”“结构差异被显式报告”和“原始 JSON 文本完全保留”三件不同的事；`differences == ()` 不能单独作为原文无损的证明。** 其中成功案例、拒绝案例和故障注入必须分别解释，不能合并为一个通用无损率。

## 限制

- **语义 oracle 有限。** [F1]、[F2]、[F3] 与 [F5] 的数据等价均依赖当前本地 Python/PyYAML 路径；同一运行时不能发现它对输入与输出的共同误解释。结构差异不包含原始 object 键序、CRLF、空白、引号、数字词法和转义拼写，[F2] 与 [F3] 的表现层变化依靠专门文本断言才能看见。
- **样本与 JSON 子集有限。** [F1]—[F4] 只覆盖所列小型合成文档和边界；没有形成真实项目分布、任意深度/大小、非法 Unicode、所有控制字符或跨语言精度保证。[F3] 的大整数、负零、最小正次正规数和最大有限浮点数只证明当前运行时结果，`1e400` 的分类发生在标准库已产生无穷值之后，并未恢复原始十进制精度。
- **未知字段不等于 schema 演进保证。** [F2] 的 `metadata.future_extension` 只表示它不在 [F1] 的合成基线中；当前通用 JSON 路径没有 schema 白名单，不能据此推出任何 Specry schema 的前向兼容、校验或迁移保证。
- **Markdown 范围很窄。** [F3] 与 [F5] 只覆盖原型自行生成的固定标题加一个 `yaml` fenced block，并从该包装内取回完整 YAML payload；它们不证明任意 Markdown、自然语言、表格、多个代码块或其他 fence 变体可往返。字符串中出现 fence 样文本的 [F3] 案例也不等于实现了通用 Markdown 解析器。
- **恢复保证只属于 `P` 的所列预检路径。** [F4] 证明的是严格 UTF-8、重复 key 和两种缺失 link 的整体拒绝，不是自动修复、多错误恢复或部分结果；裸 `R` 没有执行 [F4] 的 link 预检。socket mock 只约束当前进程内两个连接入口，不是操作系统网络沙箱，输入 bytes 相等也不覆盖可变输入或文件系统写入。
- **引用追踪只覆盖一个有效小型图。** [F5] 的 2 units / 4 nodes / 3 links 不证明大型图、循环、重复 ID、无效 unit 引用、跨文件引用或损坏引用都能被追踪或恢复；其中 `source link` 仅指 `links[].source` 数据关系，不是 URI、文件路径或源码位置。
- **规模与性能未被本 closure 提升为保证。** [F1] 和 [F5] 分别只有 2 个和 4 个节点；[topic-02-scale.py](../../../../spikes/spike-12-dataflow-roundtrip/benchmarks/topic-02-scale.py) 的 10/100/1000 节点输入在运行时生成，并非上述命名 fixture。其行数和损失计数不建立真实分布、性能目标、内存上限或生产规模结论，[F3] 的零差异案例也不能外推到任意规模。

## 未验证假设

- 假设“解析后数据等价 + 显式结构差异 + 单独文本断言”足以作为本轮等价口径；真实 authoring 是否必须保留 [F1]—[F3] 中变化的 object 键序、空白、转义、数字词法和 YAML 样式尚未验证。
- 假设递归 object 键排序、array 保序、紧凑分隔符与 LF 是有用的候选 canonical 形式；[F1] 与 [F2] 没有提供真实项目 diff、合并冲突、作者意图或外部 canonical JSON 标准兼容性的证据。
- 假设固定 fenced YAML 是有意义的 Markdown 对照基线；[F3] 与 [F5] 未验证它是否满足真实 Markdown 使用场景，也未裁决哪些 Markdown 内容应进入语义模型。
- 假设严格区分 `bool`/`int`、保留当前运行时数值类型与负零符号、拒绝非有限数可作为研究基线；[F3] 没有验证长期 JSON number 等价、任意精度和跨运行时互操作规则。
- 假设 [F4] 的硬拒绝、诊断码、逻辑路径和位置足以支持后续恢复实验；真实工作流所需的多错误收集、恢复建议、跨版本位置稳定性和输入持久化策略尚未验证。
- 假设 [F5] 的 `unit_id`、node ID 和 link source/target 足以表达本轮纵向追踪；它没有验证或批准长期 Specry schema、身份命名空间或跨文档作用域。

## 未决产品选择

| 未决项 | 作出决定前仍需要的证据 |
| --- | --- |
| round-trip 的必须保留集合 | 基于 [F1]—[F3] 的已观察变化，补充真实或经授权的代表性样本，逐项裁决 object 键序、空白、转义、数字词法与中间 YAML 样式是否属于语义。 |
| 注释、重复 key 与数值策略 | 基于 [F2] 的语法拒绝和 [F3] 的重复 key/非有限数案例，比较带注释 JSON、任意精度表示、全部拒绝或显式扩展编码的产品后果；当前测试不替决策者选型。 |
| Markdown 的支持范围 | 以 [F3]、[F5] 的固定包装为基线，另行定义并测试任意输入、多个 block、说明文字和链接是否需要进入数据流语义。 |
| 恢复与引用契约 | 以 [F4]、[F5] 为起点，补充其他非法编码、重复 ID、无效 unit 引用、跨文件链接及多诊断场景，再决定拒绝、修复和追踪 API。 |

以上选择均未由本 Spike 批准；是否需要进入长期 Specry 设计仍需独立架构与产品决策。

## 本地复现与任务 2.18 实际验收

从仓库根目录运行完整 suite：

```bash
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-04 本任务实际运行结果为：**退出码 0，`Ran 76 tests`，`OK`**。该 discovery 实际读取并执行 [F1]—[F5] 对应的 [T1]—[T5] 共 20 个测试方法，同时通过本 Spike 其余 56 项既有测试；不是只检查外层 JSON 语法，也没有以历史结果替代本次运行。耗时不是验收门槛，本任务只新增本 closure 文档，没有新增测试或修改任何 fixture、原型及 OpenSpec 任务状态。

[F1]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-02.json
[F2]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-roundtrip.json
[F3]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json
[F4]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/json-roundtrip-recovery.json
[F5]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/json-reference-consistency.json
[T1]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_topic_02_mutations.py
[T2]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization_roundtrip.py
[T3]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_json_multiformat_roundtrip.py
[T4]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_json_roundtrip_recovery.py
[T5]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_json_reference_consistency.py
