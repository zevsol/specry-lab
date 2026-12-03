# JSON canonicalization：支持证据、假设与未决项

本文对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md` 的任务 2.10，汇总任务 2.1—2.9 的本地证据。所有路径均相对仓库根目录。该工作是可替换的 Phase-0 Spike；以下结论只适用于所列源码和合成输入，不是已批准的 Specry 数据模型、生产 API、最终格式选择、外部 canonical JSON 标准兼容声明或架构决定。实验未调用外部模型、付费 API 或公网服务。

## 范围化结论

在当前原型和固定合成样本上，递归排序 object key、保持 array 顺序，再以紧凑分隔符、`ensure_ascii=False` 和单个末尾 LF 发射的候选策略，使所测试的 object 键序、展示性空白、CRLF/LF 和 `雪` 的 Unicode 转义书写变体收敛到相同文本，并保持同一加载器下的解析后数据相等和自身幂等。所测试的显式 `null`、空 object、空 array、空字符串、分解 Unicode 码点序列及非 BMP 字符得到保留。一个根 object 重复 key 输入被拒绝为带路径和行列位置的稳定 `duplicate-key` 诊断；一个缺失值输入被分类为 `invalid-json`。

这些结果只支持一个窄结论：**若目标是让本实验所定义的同数据文本变体收敛，递归键排序优于保序发射。** 排序策略会改变原始 object 键序，两种策略都会改变所测试的空白、换行和字符串转义书写，因此当前结果不是逐字无损 JSON 往返证据，也不构成产品采纳建议。

## 支持证据

### 仓库观察

以下来自 `docs/research/spike-12-dataflow-roundtrip/topics/json-canonicalization.md` 的源码基线，不是本 Spike 已具备生产 JSON canonicalization 能力的证明。

| ID | 来源 | 观察及其支持边界 |
| --- | --- | --- |
| R1 | `spikes/dataflow-sandbox/json_graph.py:99-136,169-174`；`docs/research/dataflow-paradigms.md:32-42,86-98` | 既有 toy 原型以 `version`、`nodes`、`relations` 表示内存 JSON 图谱，`JsonGraph.serialize()` 使用 `sort_keys=True` 和 `ensure_ascii=False`。这支持“排序键可用于确定性序列化”的窄观察；它不处理 JSON 源文本，也未定义空白、末尾换行、重复 key、数字等价或解析后幂等契约。 |
| R2 | `spikes/dataflow-sandbox/tests/test_json_graph.py:56-66,247-268` | 既有测试将序列化结果交给 `json.loads()`，并断言同一对象重复序列化及同一合成变更的独立运行文本相等。这些测试没有排列输入键序、断言完整 canonical 文本或验证 `C(C(source))`，不能推出通用往返保证。 |
| R3 | `spikes/spike-04-capability-runners/cli.py:11-33`；`spikes/spike-04-capability-runners/tests/test_cli.py:21-79` | 既有 CLI 从 stdin 读取一个 JSON 值，以根路径 `$` 的 `invalid_json` 报告 malformed JSON，并用紧凑分隔符、排序键和末尾 LF 输出。这是传输适配器的局部先例，不是重复 key、完整数值域、Unicode 或数据等价规则已经定义的证据。 |
| R4 | `openspec/changes/spike-12-dataflow-roundtrip/specs/dataflow-format-roundtrip/spec.md:9-52`；`openspec/changes/spike-12-dataflow-roundtrip/design.md:21-24` | 当前契约要求命名本地夹具、可复现结果、稳定诊断和本地 `unittest`；这些是实验约束，不是行为已经实现的证据。 |

### 本地合成观察

| ID | 夹具、实现与断言 | 实际支持的观察 | 不能直接推出的结论 |
| --- | --- | --- | --- |
| S1 | `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-valid.json`；`spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py:32-54`；`spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization.py:38-63` | 两个仅 object 键序、空白、CRLF/LF 和 `雪` 的转义书写不同的输入均得到精确文本 `{"a":{"empty":null,"snow":"雪"},"z":[2,1]}\n`；输入及输出经同一拒绝重复 key 的加载器解析后等于预期数据，array 保持 `[2,1]`，重复规范化文本不变。 | 不证明任意同语义 JSON 都收敛，也不证明跨解析器语义等价或表现层无损。 |
| S2 | `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-invalid.json`；`spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py:32-47,57-151`；`spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization.py:94-161` | 根 object 第二次出现的键 `a` 产生精确 `duplicate-key`、路径 `$`、`1:10` 位置和固定消息，重复调用诊断相等；`{"a": }` 产生 `invalid-json` 和 `1:7`。直接构造的诊断还按位置、代码、路径和消息稳定排序。 | 只覆盖一个重复 key 和一种语法错误；排序测试不等于解析器能收集多个语法错误，也不覆盖全部重复 key 形态。 |
| S3 | `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-boundary.json`；`spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization.py:65-92` | 显式 `null` 输出为 `{"empty":null}\n` 且幂等；U+0065/U+0301 分解序列未改成 NFC `é`，U+1F600 保持，输出不强制使用这两个字符的 ASCII `\u` 转义。 | 不覆盖缺失字段、非法 UTF-8、孤立代理项、其他 Unicode 规范化形式或输入大小和深度上限。 |
| S4 | `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-comparison.json`；`spikes/spike-12-dataflow-roundtrip/src/json_canonicalization_comparison.py:21-60`；`spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization_comparison.py:32-114` | 6 个固定有效输入在 `preserve_order` 与 `sorted_keys` 下共 12 个组合均为 `data_equal=true`、`idempotent=true`。只有后者让两个平坦等价变体收敛；两者的 nested array 顺序均未改变。两者都保留所测试的 `null`、空容器和空字符串，也都不保留原始空白、换行和 Unicode 转义书写；排序策略另改变原始 object 键序。 | 保序策略的幂等不等于跨变体收敛；同一加载器的数据相等检查不是独立语义 oracle，也不证明键序或排版可安全丢弃。 |
| S5 | `spikes/spike-12-dataflow-roundtrip/benchmarks/bench_json_canonicalization.py:14-70`；`spikes/spike-12-dataflow-roundtrip/tests/test_bench_json_canonicalization.py:18-72`；`docs/research/spike-12-dataflow-roundtrip/benchmarks/json-canonicalization.md` | 基准以同一合成节点形状提供 10、100、1000 节点阶梯，每档调用 3 次并输出机器可读计数、字节数、行数和纳秒耗时；测试还覆盖空规模、负规模拒绝及非计时字段的重复一致性。 | 单次本地耗时不是确定性结果，不能建立性能目标、复杂度结论或生产负载外推。 |

更完整的逐案例输出和取舍见 `docs/research/spike-12-dataflow-roundtrip/comparisons/json-canonicalization.md`；候选输入/输出契约及基线未知项见 `docs/research/spike-12-dataflow-roundtrip/topics/json-canonicalization.md`。它们是本总结的证据来源，而不是额外扩大的保证。

## 未验证假设

- 假设“同一加载器下的解析后数据等价 + 精确文本幂等”足以作为首轮 canonicalization 的等价标准；原始 object 键序、空白、换行和字符串转义书写是否必须保留，尚无真实 authoring 需求证据。
- 假设“同数据的不同 object 键序应归一到同一文本”符合后续 diff 和往返需要；object 键序是否承载作者意图尚未裁决。
- 假设重复 key 应作为硬错误，而不是采用先值、后值或其他恢复策略；该选择是否满足真实项目交换和恢复需求尚未验证。
- 假设保留显式 `null`、空容器及空字符串，而不是省略或合并相应状态，适合后续数据流实验；它们与缺失字段的产品语义尚未裁决。
- 假设保留 Unicode 码点而不执行 NFC/NFD，并直接输出非 ASCII 字符，是合适的数据等价和文本表示选择；跨工具显示、搜索、签名及规范化需求未验证。
- 假设 `duplicate-key`、`invalid-json` 和当前诊断排序足以支持后续实验；真实恢复流程所需错误细分、多诊断及跨版本位置稳定性未验证。
- 假设递归键排序及节点数规模阶梯对更大数据流文档仍有研究价值；真实文档分布、可审查 diff、成本和代表性未验证。

## 限制

- 样本是少量手工固定合成输入，不代表真实项目、多人编辑、跨文件合并、版本迁移或错误分布。
- 精确输出绑定当前本地 Python 3.14.4 和标准库 JSON 路径；未验证其他 Python 版本、其他 JSON 解析器或发射器，也未验证与 JCS 或其他外部 canonicalization 方案的兼容性。
- `data_equal` 使用同一个 Python JSON 加载器检查输入和输出，不是独立语义 oracle；通用 `==` 比较本身也不严格区分 `True` 与 `1`。个别精确文本和 `assertIs` 断言不能消除其他未测类型混淆的风险。
- `idempotent` 只覆盖各策略对自身本次输出的再次处理；保序策略的幂等不表示不同键序输入会收敛。
- 已观察到原始 object 键序、展示性空白、换行和字符串转义书写不被完整保留，因此不得把当前原型称为逐字无损往返。
- 候选基线中的根 object、整数子集和孤立代理项排除等约束尚未形成完整、显式的验证与测试；当前总结不把未测输入的接受或拒绝描述为已保证契约。分数、指数、非有限浮点数、大整数、负零、精度及跨运行时数值等价均未验证。
- 无效输入证据仅覆盖根 object 的一个重复 key 和一处缺失值；嵌套或转义等价重复 key、多个重复 key、非法 UTF-8、孤立代理项、多值流、深度/大小边界和恢复行为没有形成同等级证据。诊断排序测试直接构造诊断，不证明可收集多个语法错误。
- 本任务没有重跑 dataflow-sandbox 或 Spike-04 的测试；R1—R3 是既有源码基线观察。本任务的实际测试范围见下文，不用历史通过记录替代本次结果。
- 基准没有预热、独立批次、统计离散度或对照实现，也未测量内存、无效输入诊断或跨格式往返。

## 未决项

| 未决问题 | 作出决定前仍需要的证据 |
| --- | --- |
| canonicalization 的等价目标是什么？ | 对 object 键序、空白、换行、字符串转义、显式空值和未知字段逐项记录保留或丢失，再由有权决策者判定必须保留的信息。 |
| 完整 JSON number 的支持与等价规则是什么？ | 用固定合成分数、指数、大整数、高精度值、负零和非有限值记录解析类型、精确输出及往返差异，明确 `1`、`1.0`、`1e0` 是否应收敛以及跨运行时精度要求。 |
| 支持子集和拒绝边界是什么？ | 为根值类型、重复 key 形态、孤立代理项、非法编码、多值输入及深度/大小边界增加明确输入、稳定诊断和测试，不能从当前少量案例推断完整验证能力。 |
| 结果能否跨工具稳定复现？ | 在独立解析器及明确的运行时版本矩阵中比较解析后数据、类型和精确文本，并单独验证是否需要兼容某个外部 canonical JSON 标准。 |
| 键排序是否改善真实审查流程？ | 使用经授权且具代表性的本地或合成项目样本评估 diff、作者意图及合并冲突，而非从当前小微样本外推。 |
| 诊断是否足以支持恢复？ | 验证错误细分、首次与重复出现位置、多错误收集、输入保持策略及跨版本稳定性。 |
| 是否进入长期 Specry 设计？ | 需要独立架构与产品决策；本 Spike 不批准 JSON 为最终格式，也不批准当前函数、诊断 schema 或排序策略为生产契约。 |

## 本地复现命令

从仓库根目录运行。前三组命令分别检查夹具 JSON 包装、输出两种策略的比较 JSON、输出固定规模阶梯 JSON；最后一组是完整验收测试。比较与基准的精确文本/计数字段可检查，基准耗时不应要求逐次相等。

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-valid.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-invalid.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-boundary.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-comparison.json >/dev/null

PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/src/json_canonicalization_comparison.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/benchmarks/bench_json_canonicalization.py
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

## 任务 2.10 实际验证

2026-12-03 在仓库根目录、Python 3.14.4 环境实际运行上述四组夹具语法检查及两个重放脚本，退出码均为 0。随后实际运行：

```bash
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

实际结果为退出码 0、`Ran 52 tests in 0.072s`、`OK`：其中 JSON canonicalization 6 项、策略比较 6 项、基准 5 项，其余 35 项是当前套件中的其他 Spike-12 测试。耗时只是本次运行记录，不是测试门槛。另以 `test -f` 逐一核验本文引用的 4 个本 Spike 夹具、2 个实现文件、1 个基准脚本、3 个测试文件、R1—R3 的 4 个既有源码/测试文件以及相关研究和契约文档，命令退出码为 0，均存在。文件存在性只证明引用可定位，不扩大上述行为结论。
