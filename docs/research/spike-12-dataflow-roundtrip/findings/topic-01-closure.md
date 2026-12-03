# Topic 01 closure：round-trip 保证与边界

本文对应任务 1.18，归纳 YAML canonicalization 主题的本地 round-trip 证据。它是可替换的 Phase-0 Spike 总结，不是已批准的 Specry 数据模型、格式转换协议、生产 API 或架构决定。所有输入均为仓库内的合成数据；本任务未调用外部模型、付费 API 或公网服务，也未修改原型、测试、fixture 或 OpenSpec 任务状态。

下文“保证”仅指当前原型在指定 fixture 上由本地测试精确断言的行为，不表示对任意 YAML、JSON 或 Markdown 输入的通用契约。记 `C` 为 `canonicalize()` 的 YAML 自身规范化，记 `R` 为 YAML → JSON → 固定 Markdown fenced JSON → YAML 的多格式链，记 `P` 为先做恢复预检再调用 `R` 的 `recover_round_trip()`。

## Fixture 与可执行断言索引

| ID | 命名 fixture | 覆盖范围与断言入口 |
| --- | --- | --- |
| [F1] | `fixtures/mutations/topic-01.json` | 固定种子 `120111` 的 6 个格式变体；[T1] 逐字节重放 fixture，并断言解析数据、canonical 文本、sequence 顺序、CRLF 与 Unicode。 |
| [F2] | `fixtures/yaml-canonicalization-roundtrip.json` | 注释、未知字段、多行字符串和 CRLF；[T2] 断言两次 `C` 的精确文本、数据等价、幂等、保留项和丢失项。 |
| [F3] | `fixtures/yaml-multiformat-roundtrip.json` | `R` 的标量/容器、Markdown fence 文本、非字符串 mapping key 与 JSON key 碰撞；[T3] 断言中间 JSON/Markdown、返回数据、结构差异及稳定拒绝。 |
| [F4] | `fixtures/yaml-roundtrip-recovery.json` | 损坏 UTF-8、重复 key、错误 target link 和有效本地对照；[T4] 断言精确诊断、输入 bytes 不变、重复调用一致及禁止 socket 连接时仍可执行。 |
| [F5] | `fixtures/yaml-reference-consistency.json` | 2 个 unit、4 个 node、3 个 link 的纵向引用；[T5] 在 YAML 输入、JSON、Markdown payload、YAML 输出四阶段逐一对照 `expected_trace`。 |

逐格式损失归因另见 [topic-01-loss-matrix.md](../comparisons/topic-01-loss-matrix.md)；早期 canonicalization 基线见 [yaml-canonicalization.md](yaml-canonicalization.md)。这两份材料不扩大本文以 [F1]—[F5] 为边界的结论。

## 观察结果：可重放的 round-trip 保证

| ID | 仅适用于所列 fixture 的保证 | 证据 |
| --- | --- | --- |
| G1 | 对 2/4 空格缩进、declared/seeded/reversed mapping 键序、LF/CRLF、字面量/转义 Unicode 的 6 个变体，解析数据均等于 `expected_data`，`C(source)` 均等于同一 `expected_canonical`；`nodes` 顺序保持 `source`、`sink`，`雪😀` 与分解序列 `e\u0301` 的码点保持。磁盘 fixture 还与两次内存生成结果逐字节相同。 | [F1]、[T1] |
| G2 | 对含注释、未知字段和多行标量的输入，`C(source) == expected_canonical` 且 `C(C(source)) == C(source)`；原文及两次输出经同一 PyYAML loader 均等于 `expected_data`。`metadata.future_extension`、两个字串值、Unicode 数据和 `nodes` 顺序按 fixture 保留。 | [F2]、[T2] |
| G3 | 对 `scalar-container-and-markdown-fence`，完整 `R` 的 `differences == ()`，返回 document 与输出 YAML 的解析数据均等于 `expected_data`。空 mapping、空 sequence、空字符串、`null`、Unicode、多行值及字符串值内的 `json` fence 标记文本均保留；JSON、固定 Markdown 包装和重复调用结果也被精确断言。 | [F3] 的同名 case、[T3] |
| G4 | 对 `valid-local-control`，`P` 返回 `expected_data` 且 `differences == ()`，重复结果相等，输入 bytes 不变；该成功路径在 `socket.connect` 与 `connect_ex` 被替换为抛错的测试条件下完成。 | [F4] 的同名 case、[T4] |
| G5 | 对纵向引用 case，YAML 输入、JSON、Markdown fenced JSON payload、YAML 输出四阶段的解析 document 完全相同，且每阶段都精确重建 `expected_trace` 中的 unit→nodes、node→unit、node→source links 与 source-link trace；完整 `R` 为 `differences == ()`。 | [F5]、[T5] |

## 观察结果：损失、变化与拒绝边界

| ID | 已观察行为 | 证据 |
| --- | --- | --- |
| B1 | `C` 不是原文无损往返：三处作者注释均消失，CRLF 变为 LF，mapping 键序被排序，字面量块 `|2-` 与折叠块 `>-` 的原始样式不保留；与此同时，[G2] 所述解析后字符串值仍保留。 | [F2]、[T2] |
| B2 | `R` 将 case 中的整数 `1`、`7`，布尔 `true` 和 `null` mapping key 转为字符串，并分别产生 4 条带路径的 `mapping-key-type-changed`；该损失不会在后续 Markdown/YAML 阶段逆转。 | [F3] 的 `non-string-mapping-keys`、[T3] |
| B3 | 当整数 key `1` 与字符串 key `"1"` 都将成为 JSON key `"1"` 时，`R` 以 `$` 路径的 `json-key-collision` 拒绝，重复调用诊断相同，而非静默覆盖其中一个值。 | [F3] 的 `json-key-collision`、[T3] |
| B4 | `P` 对 byte offset 0 的 `0xff` 前缀报 `invalid-utf8`；对重复 `id` 报 `$["nodes"][0]`、`3:3` 的 `duplicate-key`；对不存在的 target `missing` 报 `$["links"][0]["target"]`、`6:11` 的 `missing-link-target`。三种情况均整体拒绝、重复诊断一致且输入 bytes 不变；这些是拒绝行为，不是自动修复。 | [F4] 的前三个 case、[T4] |

因此，[F2] 与 [F3] 共同支持的窄结论是：**当前实验可以区分“指定数据模型在链后等价”“结构差异被显式报告”和“原始 YAML 文本完全保留”三件不同的事；`differences == ()` 不能单独作为原文无损的证明。**

## 限制

- **语义 oracle 有限。** [F1]—[F5] 的 YAML 数据等价均依赖当前本地 PyYAML 路径；同一 loader 不能发现它对输入与输出的共同误解释。结构差异也不包含注释、原始键序、换行和标量样式，[F2] 的表现层损失依靠专门文本断言才能看见。
- **Markdown 范围很窄。** [F3] 与 [F5] 只覆盖原型自行生成的固定标题加一个 `json` fenced block，并从该包装内取回 JSON payload；它们不证明任意 Markdown、自然语言、表格、多个代码块或其他 fence 变体可往返。
- **变体覆盖不是完整 YAML 子集。** [F1] 只有 6 个固定组合和 2 个节点；[F2] 只增加所列注释、未知字段和两种多行样式。锚点/别名、自定义 tag、多文档、其他标量类型、非法 Unicode 及深度/大小上限没有在这些 fixture 中形成保证。
- **键转换边界限于所列案例。** [F3] 只证明整数、布尔、`null` key 的 4 次字符串化和 `1`/`"1"` 的一种碰撞；它没有验证其他 key 类型、跨语言整数精度、非有限数或所有碰撞组合。
- **恢复保证只属于 `P` 的所列预检路径。** [F4] 的重复 key 测试同时显示普通 `yaml.safe_load` 会保留后一个值，因此不能把 `P` 的 `duplicate-key` 拒绝直接套用到未做该预检的裸 `R`。错误链接也只实际断言了一个 missing target，不覆盖 missing source、重复 ID、非法 unit 引用或修复策略。
- **引用追踪只覆盖一个有效小型图。** [F5] 的 2 units / 4 nodes / 3 links 不证明真实项目中的大型图、循环、重复 ID、跨文件引用或损坏引用都能被追踪或恢复。
- **规模与性能未被本 closure 提升为保证。** [F1] 和 [F5] 分别只有 2 个和 4 个节点；[topic-01-scale.py](../../../../spikes/spike-12-dataflow-roundtrip/benchmarks/topic-01-scale.py) 的 10/100/1000 节点输入在运行时生成，并非上述命名 fixture。其行数和损失计数不建立真实分布、性能目标、内存上限或生产规模结论。

## 未验证假设

- 假设“解析后数据等价 + 显式结构差异 + 单独文本断言”足以作为本轮等价口径；真实 authoring 是否必须保留 [F2] 中丢失的注释、键序和多行样式尚未验证。
- 假设递归 mapping 键排序与 LF 是有用的候选 canonical 形式；[F1] 与 [F2] 没有提供真实项目 diff、合并冲突或作者意图证据。
- 假设固定 fenced JSON 是有意义的 Markdown 对照基线；[F3] 与 [F5] 未验证它是否满足真实 Markdown 使用场景，也未裁决哪些 Markdown 内容应进入语义模型。
- 假设把 [F3] 的非字符串 key 字符串化并报告差异可作为研究基线；长期契约应转换、拒绝还是保留扩展类型仍未验证。
- 假设 [F4] 的诊断码、路径和行列足以支持后续恢复实验；真实用户工作流所需的多错误收集、恢复建议、跨版本位置稳定性和输入持久化策略尚未验证。
- 假设 [F5] 的 `unit_id`、node ID 和 link source/target 足以表达本轮纵向追踪；它没有验证或批准长期 Specry schema。

## 未决产品选择

| 未决项 | 作出决定前仍需要的证据 |
| --- | --- |
| round-trip 的必须保留集合 | 基于 [F2] 的已观察损失，补充真实或经授权的代表性样本，逐项裁决注释、键序、引号、换行与多行样式是否属于语义。 |
| 非字符串 key 与碰撞策略 | 基于 [F3] 的转换和拒绝案例，比较全部拒绝、显式扩展编码或允许转换的产品后果；当前测试不替决策者选型。 |
| Markdown 的支持范围 | 以 [F3]、[F5] 的固定包装为基线，另行定义并测试任意输入、多个 block、说明文字和链接是否需要进入数据流语义。 |
| 恢复与引用契约 | 以 [F4]、[F5] 为起点，补充缺失 source、重复 ID、unit 引用错误、跨文件链接及多诊断场景，再决定拒绝、修复和追踪 API。 |

以上选择均未由本 Spike 批准；是否需要进入长期 Specry 设计仍需独立架构与产品决策。

## 本地复现与任务 1.18 实际验收

从仓库根目录运行完整 suite：

```bash
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-03 本任务实际运行结果为：**退出码 0，`Ran 35 tests`，`OK`**。该 discovery 实际读取并执行 [F1]—[F5] 对应的 [T1]—[T5]，同时通过本 Spike 其余既有测试；不是只检查外层 JSON 语法，也没有以历史结果替代本次运行。耗时不是验收门槛，本任务没有新增测试或修改任何 fixture。

[F1]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/mutations/topic-01.json
[F2]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-roundtrip.json
[F3]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/yaml-multiformat-roundtrip.json
[F4]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/yaml-roundtrip-recovery.json
[F5]: ../../../../spikes/spike-12-dataflow-roundtrip/fixtures/yaml-reference-consistency.json
[T1]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_topic_01_mutations.py
[T2]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization_roundtrip.py
[T3]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_yaml_multiformat_roundtrip.py
[T4]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_yaml_roundtrip_recovery.py
[T5]: ../../../../spikes/spike-12-dataflow-roundtrip/tests/test_yaml_reference_consistency.py
