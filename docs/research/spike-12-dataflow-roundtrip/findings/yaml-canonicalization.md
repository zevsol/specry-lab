# YAML canonicalization：支持证据、假设与未决项

本文对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md` 的任务 1.10，汇总任务 1.1—1.9 的本地证据。所有路径均相对仓库根目录。该工作是可替换的 Phase-0 Spike；以下结论只适用于所列源码和合成输入，不是已批准的 Specry 数据模型、生产 API、最终格式选择或架构决定。实验未调用外部模型、付费 API 或公网服务。

## 范围化结论

在当前原型和固定合成样本上，`safe_load` 后递归排序 mapping key、再以 LF 和 `allow_unicode=True` 发射的候选策略，使所测试的键序及 CRLF/LF 变体收敛到相同文本，并保持解析后数据相等和自身幂等。所测试的 sequence 顺序、分解 Unicode 码点序列及非 BMP 字符得到保留；空值被显式发射为 `null`。一个未闭合 flow sequence 被转换为稳定、带根路径和行列位置的 `invalid-yaml` 诊断。

这些结果只支持一个窄结论：**若目标仅是所定义数据模型上的文本收敛，递归键排序在这组合成案例中优于保序发射。** 两种策略都会丢失所测试的注释和部分标量排版，排序策略还会改变原始 mapping 键序，因此当前结果不是无损 YAML 往返证据，也不构成产品采纳建议。

## 支持证据

### 仓库观察

以下来自 `docs/research/spike-12-dataflow-roundtrip/topics/yaml-canonicalization.md` 的源码基线，不是本 Spike 已具备生产 YAML 能力的证明。

| ID | 来源 | 观察及其支持边界 |
| --- | --- | --- |
| R1 | `spikes/spike-01-yaml-projector/loader.py:40-78` | 既有原型以 PyYAML `SafeLoader` 读取单个 UTF-8 YAML 文档，并有 `invalid-yaml` 语法诊断；该路径没有 YAML 发射或 canonicalization 步骤。 |
| R2 | `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml` | 既有合成数据流以显式 ID 和引用关联 operations、data nodes 与 slices，可作为语义样例；它不是 canonical YAML 或表现层往返样例。 |
| R3 | `spikes/spike-01-yaml-projector/projector.py:18-26,62-85` | 既有投影器对操作、切片、节点和边作稳定排序，支持“确定性排序可用于实验”的窄观察；它不证明 YAML 文本排序、语义保持或幂等性。 |
| R4 | `openspec/changes/spike-12-dataflow-roundtrip/specs/dataflow-format-roundtrip/spec.md:9-52`；`openspec/changes/spike-12-dataflow-roundtrip/design.md:21-24` | 当前契约要求命名本地夹具、可复现结果、稳定诊断和本地 `unittest`；这些是实验约束，不是行为已经实现的证据。 |

### 本地合成观察

| ID | 夹具、实现与断言 | 实际支持的观察 | 不能直接推出的结论 |
| --- | --- | --- | --- |
| S1 | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-valid.json`；`spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py:30-44`；`spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization.py:27-47` | 两个仅键序和换行不同的输入均得到精确文本 `a: 雪\nz: 2\n`；输入及输出经同一 `safe_load` 后等于预期数据，且重复规范化文本不变。 | 不证明任意同语义 YAML 都收敛，也不证明跨解析器语义等价。 |
| S2 | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json`；`spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py:32-37,47-74`；`spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization.py:75-120` | 未闭合 flow sequence 产生精确 `invalid-yaml`、路径 `$`、`2:1` 位置和固定消息；重复调用诊断相等。直接构造的诊断还按位置、代码、路径和消息稳定排序。 | 只覆盖一种语法错误；排序测试不等于解析器能在一次运行中收集多个语法错误。 |
| S3 | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-boundary.json`；`spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization.py:49-73` | `empty:` 变为 `empty: null\n` 且幂等；U+0065/U+0301 分解序列未被改成 NFC `é`，U+1F600 字符保持，相关输出数据及精确文本符合夹具。 | 不覆盖空文档、空集合、非法 Unicode、其他规范化形式或输入大小上限。 |
| S4 | `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-comparison.json`；`spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization_comparison.py:14-49`；`spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization_comparison.py:21-82` | 6 个固定有效输入在 `preserve_order` 与 `sorted_keys` 下共 12 个组合均为 `data_equal=true`、`idempotent=true`。只有后者让两个平坦键序变体收敛；两者的 nested sequence 顺序均未改变。两者都丢失所测试的作者注释并移除 `雪` 的双引号，空值均显式化为 `null`。 | 保序策略的幂等不等于跨变体收敛；同一加载器的数据相等检查不能发现加载器共同误解释，也不证明注释或排版可安全丢弃。 |
| S5 | `spikes/spike-12-dataflow-roundtrip/benchmarks/bench_yaml_canonicalization.py:14-67`；`spikes/spike-12-dataflow-roundtrip/tests/test_bench_yaml_canonicalization.py:18-64`；`docs/research/spike-12-dataflow-roundtrip/benchmarks/yaml-canonicalization.md` | 基准以同一合成节点形状提供 10、100、1000 节点阶梯，每档调用 3 次并输出机器可读计数、字节数、行数和纳秒耗时；测试还覆盖空规模、负规模拒绝及非计时字段的重复一致性。 | 单次本地耗时不是确定性结果，不能建立性能目标、复杂度结论或生产负载外推。 |

更完整的逐案例输出和取舍见 `docs/research/spike-12-dataflow-roundtrip/comparisons/yaml-canonicalization.md`；基线中的候选输入/输出契约见 `docs/research/spike-12-dataflow-roundtrip/topics/yaml-canonicalization.md`。它们是本总结的证据来源，而不是额外扩大的保证。

## 未验证假设

- 假设“解析后数据等价”足以作为首轮 canonicalization 的等价标准；真实作者是否要求保留注释、原始键序、引号、多行样式或锚点/别名尚未验证。
- 假设“同数据的不同 mapping 键序应归一到同一文本”符合后续 diff 和往返需要；mapping 键序是否承载作者意图尚未裁决。
- 假设显式 `null` 比保留空标量排版更适合作为候选 canonical 输出；这一取舍没有真实 authoring 需求证据。
- 假设保留 Unicode 码点而不执行 NFC/NFD 是合适的数据等价选择；跨工具显示、搜索及规范化需求未验证。
- 假设单一 `invalid-yaml` 分类和当前诊断排序足以支持后续实验；真实恢复流程所需细分、多诊断和跨版本位置稳定性未验证。
- 假设递归键排序及节点数规模阶梯对更大数据流文档仍有研究价值；真实文档分布、可审查 diff、成本和代表性未验证。

## 限制

- 样本是少量手工固定合成输入，不代表真实项目、多人编辑、跨文件合并、版本迁移或错误分布。
- 精确输出绑定当前本地 Python/PyYAML 路径；未验证其他版本、其他 YAML 解析器或发射器。
- `data_equal` 使用同一个 PyYAML 加载器检查输入和输出，不是独立语义 oracle；`idempotent` 也只覆盖各策略对自身本次输出的再次处理。
- 已观察到注释、部分引号样式和原始 mapping 键序不被完整保留，因此不得把当前原型称为无损往返。
- 无效输入证据仅覆盖未闭合 flow sequence；重复 key、非字符串 key、多文档、自定义 tag、损坏编码、锚点/别名、多行字符串和恢复行为没有形成同等级证据。实现也没有针对基线所列全部候选支持子集及排除项建立显式、完整的验证测试。
- 本任务没有重跑 Spike-01 的测试；R1—R3 是既有源码基线观察。本任务的实际测试范围见下文，不用历史通过记录替代本次结果。
- 基准没有预热、独立批次、统计离散度或对照实现，也未测量内存、无效输入诊断或跨格式往返。

## 未决项

| 未决问题 | 作出决定前仍需要的证据 |
| --- | --- |
| canonicalization 的等价目标是什么？ | 对注释、未知字段、键序、标量/多行样式和锚点逐项记录保留或丢失，再由有权决策者判定必须保留的信息。 |
| 支持子集和拒绝边界是什么？ | 为重复 key、非字符串 key、多文档、自定义 tag、别名、损坏编码及深度/大小边界增加明确输入、稳定诊断和测试；不能仅依赖当前 `safe_load`/`safe_dump` 路径推断。 |
| 结果能否跨工具稳定复现？ | 在独立解析器及明确的 Python/PyYAML 版本矩阵中比较解析后数据和精确文本，并记录差异。 |
| 键排序是否改善真实审查流程？ | 使用经授权且具代表性的本地或合成项目样本评估 diff、作者意图及合并冲突，而非从当前小微样本外推。 |
| 诊断是否足以支持恢复？ | 验证错误细分、位置语义、多错误收集及输入保持策略，并确认跨版本稳定性。 |
| 是否进入长期 Specry 设计？ | 需要独立架构与产品决策；本 Spike 不批准 YAML 为最终格式，也不批准当前函数为生产 API。 |

## 本地复现命令

从仓库根目录运行。前三组命令分别检查夹具 JSON 包装、输出两种策略的比较 JSON、输出固定规模阶梯 JSON；最后一组是完整验收测试。比较与基准的精确文本/计数字段可检查，基准耗时不应要求逐次相等。

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-valid.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-invalid.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-boundary.json >/dev/null
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-comparison.json >/dev/null

PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization_comparison.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/benchmarks/bench_yaml_canonicalization.py
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

## 任务 1.10 实际验证

2026-12-03 在仓库根目录实际运行：

```bash
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

实际结果为退出码 0、`Ran 14 tests in 0.036s`、`OK`：其中 YAML canonicalization 5 项、策略比较 5 项、基准 4 项。耗时只是本次运行记录，不是测试门槛。另以 `test -f` 逐一核验本文引用的 4 个本 Spike 夹具、2 个实现文件、1 个基准脚本、3 个测试文件及 R1—R3 的 3 个 Spike-01 源码/夹具路径，命令退出码为 0，均存在。文件存在性只证明引用可定位，不扩大上述行为结论。
