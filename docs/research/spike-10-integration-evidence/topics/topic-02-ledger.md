# Topic 02 Evidence Ledger：数据格式选择矩阵

> 本文仅完成 Spike-10 任务 2.11，是 `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md` 的可替换 Phase-0 增量。它整理来源、推断、未知和冲突，不选择默认数据格式，也不批准 Specry 架构、生产 API、失败策略或跨 Spike 集成决策。

## 记账口径

- **事实（F）**：可由当前仓库文件直接复核的内容，或明确标为“历史记录”的既有本地合成实验结果。历史记录不在本任务中升级为当前重跑结果。
- **推断（I）**：由事实得到的有限解释；推断不是仓库已作出的产品决定。
- **未知（U）**：现有材料没有回答、需要补充证据或独立裁决的问题。
- **冲突（C）**：来源之间的契约/实现差距、候选语义竞争或证据与未决规则之间的张力。每项保留双侧来源和处理状态，不静默选取一侧覆盖另一侧。
- 所有来源均使用仓库相对路径；行号只帮助定位，路径存在不证明内容真实、新鲜、完整或适用于其他场景。

## 事实（Fact）

| ID | 事实与证据类型 | 来源路径 | 证据边界 |
| --- | --- | --- | --- |
| F01 | **候选契约。**矩阵根对象含 `formats` 数组；每项含 `format_id`、`source_path`、`input_contract`、`output_contract` 四个必填字段。`format_id` 在当次输入中唯一，`source_path` 被描述为定位现有文件的仓库相对路径；有效输出按 `format_id` 的 Unicode 码点升序排列，保留字段原值且 `diagnostics` 为 `[]`，不生成评分、排名或推荐。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:20-41` | 这是任务 2.1 的候选最小契约，不是完整 Schema、生产 API、格式选择决定或跨 Spike 共同语义。 |
| F02 | **当前代码。**`build_matrix` 直接读取 `document["formats"]`，显式检查四个字段是否严格等于空字符串以及非空 `format_id` 是否重复；诊断按 `(location, code, message)` 排序。有诊断时返回空 `formats`，否则按原始 `format_id` 字符串排序。代码中没有文件存在性、仓库相对路径安全性、字段类型或完整根结构检查。 | `spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:1-59` | 这是静态代码观察，不是本任务新增的运行结果；未显式处理的行为不能被描述为已有稳定拒绝契约。 |
| F03 | **当前夹具与测试断言。**有效夹具以 `yaml`、`json` 逆序放置两项；无效夹具仅把首项 `source_path` 改为 `""`；另两个夹具分别表示空矩阵和三个非排序 Unicode ID。测试断言有效项排序及字段保留、空来源的精确诊断、重复 ID 与空来源诊断的稳定顺序、空矩阵结果，以及原始 Unicode 码点排序且不合并 NFC 等价 ID。 | `spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json:1-16`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json:1-16`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-boundary-empty.json:1-3`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-boundary-unicode.json:1-22`；`spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py:13-159` | 夹具只覆盖选定合成输入；测试文件中的断言不是本任务的重跑结果，也不证明真实格式转换、身份规则或所有 Unicode 行为。 |
| F04 | **历史合成策略比较记录。**任务 2.8 对四个固定夹具比较整矩阵拒绝与保留无诊断条目两种策略；记录称只有“有诊断且仍有有效 sibling”的无效夹具产生不同矩阵输出，前者返回空矩阵，后者保留 `json` 项，两者诊断相同。 | `docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:32-56`；`spikes/spike-10-integration-evidence/src/compare_数据格式选择矩阵.py:17-53`；`spikes/spike-10-integration-evidence/tests/test_compare_数据格式选择矩阵.py:20-139` | 本任务未重放该实验。一个无效夹具及测试内重复 ID 案例不能裁决策略优劣、生产默认原子性或真实消费者影响。 |
| F05 | **历史规模计数记录。**任务 2.9 使用规模 1、10、100、1000 的字段完整、ID 唯一且逆序的有效合成矩阵；文档记录各规模输入/输出条目数相等、诊断数为零、输出已排序且结果可重复，并明确只记录计数而非性能。 | `spikes/spike-10-integration-evidence/benchmarks/bench_数据格式选择矩阵.py:11-55`；`spikes/spike-10-integration-evidence/tests/test_bench_数据格式选择矩阵.py:14-53`；`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:59-99` | 本任务未重放基准。1000 是采样点而非上限；这些计数不证明耗时、吞吐量、内存、复杂度、真实分布或格式序列化成本。 |
| F06 | **历史测试与引用检查记录。**任务 2.10 记录 2026-12-03 的完整测试命令结果为 `Ran 32 tests`、`OK`、退出状态为 0，并记录一次检查 23 个引用文件且缺失数为 0 的结果。 | `docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:33-43` | 这些数字属于该次历史记录，不是任务 2.11 的当前测试通过声明或持续引用完整性保证；报告耗时也不是矩阵处理性能指标。 |
| F07 | **既有跨材料证据边界。**主题基线分别记录 Spike-01 的合成 YAML、Spike-02/03 的合成 JSON 和 Spike-04 的纯数据核心；这些输入目标与样本不同。Spike-05 将同名 ID、状态、验收和错误语义列为不能直接当成共同契约的项目，并要求分支合并后重新记录文件、命令、退出状态和结果。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:7-18`；`docs/research/spike-05-integration-map/evidence-inventory.md:214-228`；`docs/research/spike-05-integration-map/findings.md:146-177` | 这些材料支持定位已有观察和缺口，不支持“格式已统一”“跨格式可无损互换”或“跨 Spike 已集成”。 |

## 推断（Inference）

| ID | 有边界的推断 | 依据路径 | 不可推出的结论 |
| --- | --- | --- | --- |
| I01 | 当前实现与 F01 的候选契约不是完全等价的验证边界；即使既有测试按历史记录通过，也只能支持已断言的窄行为，不能支持“引用完整性已验证”或“所有无效输入均被稳定拒绝”。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:27-41`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:45-50` | 不能由此自动决定应在处理器内补哪项校验，也不能宣称当前实现已满足完整候选契约。对应 C01、C02、U02、U05。 |
| I02 | 有效输出中 `json` 排在 `yaml` 前只反映确定性排序，不是格式评分或默认格式推荐；基线明确禁止由处理器增加排名和推荐，当前实验也没有同语义载荷的跨格式往返对照。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:34-49,66-111`；`spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py:14-49` | 不能推断 JSON 优于 YAML、Specry 已选择交换格式，或任何格式转换无损。对应 U01。 |
| I03 | F04 的输出差异暴露的是失败呈现与消费语义选择，而不是格式优劣或策略正确性胜负；在消费者规则未知时，两种策略都只能保留为实验选项。 | `docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:32-56`；`spikes/spike-10-integration-evidence/src/compare_数据格式选择矩阵.py:17-32` | 不能选择生产默认策略，也不能把被排除条目解释为对应格式无效或不受支持。对应 C03、U03。 |
| I04 | 当前 Unicode 案例证明的至多是原型保留原始字符串并按码点排序；NFC 等价 ID 被区分是局部实现行为，不是长期身份规则。 | `spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-boundary-unicode.json:1-22`；`spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py:121-159`；`docs/research/spike-05-integration-map/findings.md:138-140` | 不能推断所有规范化形式、本地化排序、显示宽度、格式版本或跨 Spike 身份语义已经解决。对应 C04、U04。 |
| I05 | F05 的可重复计数只能支持固定合成输入上的结果整理与排序观察，不能替代性能实验；规模 1 还天然同时满足正序和逆序，不能单独证明重排。 | `spikes/spike-10-integration-evidence/benchmarks/bench_数据格式选择矩阵.py:31-55`；`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:76-99` | 不能推断容量上限、性能随规模的变化或真实项目最坏情况。对应 U07。 |

## 未知（Unknown）

| ID | 未知项 | 已有线索与来源路径 | 解除未知所需内容 |
| --- | --- | --- | --- |
| U01 | **默认格式与往返语义。**Specry 是否需要默认交换格式，以及同一语义载荷跨 JSON、YAML 或纯数据边界时必须保留哪些字段、注释、键顺序、显式 ID、未决状态、Unicode、数值精度和诊断位置，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-49`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:65-68` | 需要同一语义载荷的本地合成往返对照、明确保留规则和独立格式决策；当前排序结果不能代替。对应 I02。 |
| U02 | **来源校验范围与所有权。**文件存在、仓库相对性、路径越界、内容摘要和行号范围应由矩阵处理器还是独立流程检查，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:29-31,41`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:13-23`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:47-49,67-70` | 明确检查所有权、失败诊断和安全边界，再用存在、缺失、绝对路径及越界路径等本地合成案例验证。对应 C01。 |
| U03 | **失败原子性与消费规则。**任一诊断是否阻断整份矩阵，或部分结果需要何种“不完整”标记及消费约束，尚未裁决。 | `docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:41-56`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:69-71` | 需要消费者契约、误读风险案例、根级/跨项诊断处理和恢复语义；当前 A/B 输出差异本身不足。对应 C03。 |
| U04 | **身份、版本与 Unicode。**`format_id` 的作用域、全局唯一性、格式版本表达、Unicode 规范化及显示排序规则尚未确定；Spike-05 也保留稳定 ID、大小写和 Unicode 的跨 Spike 问题。 | `docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:70-72`；`docs/research/spike-05-integration-map/evidence-inventory.md:220-228`；`docs/research/spike-05-integration-map/findings.md:138-140` | 需要跨作用域同名、NFC 等价、版本、改名及拆分/合并等合成案例和独立身份裁决；当前码点行为不能代替。对应 C04。 |
| U05 | **完整无效输入契约。**根对象或 `formats` 缺失/类型错误、必填字段缺失、非字符串值、空白字符串、非法来源及跨项错误的诊断码、位置和排序仍未定义；位置字符串字典序与自然数索引顺序的差异也未裁决。 | `spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:45-50,71-73` | 需要明确各类输入边界、稳定诊断、自然数或字符串排序规则及精确测试；不能从现有两个诊断码推断其他输入会被安全拒绝。对应 C02。 |
| U06 | **证据新鲜度与来源充分性。**矩阵项是否需要来源修订、精确命令、实际退出状态、观察时间和重跑门槛，来源变化后如何标记过期，以及输入输出摘要是否足以支持选择，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-56`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:54-59,67-70`；`docs/research/spike-05-integration-map/findings.md:146-158` | 需要来源元数据候选契约、过期与重跑案例，以及证据充分性的独立评审；路径存在不等于内容新鲜或适用。 |
| U07 | **真实性与性能验证。**真实但可公开使用的数据范围、性能指标、测试环境、规模选择和可接受阈值均未定义，固定计数无法回答这些问题。 | `docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:89-99`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:72-73` | 需要另行定义测量方法、环境、原始数据保存方式和审查目标；1000 条采样及重复计数不能代替。对应 I05。 |

## 冲突项（Conflicts）

### C01：`source_path` 候选约束与实现检查不一致

- **来源 A：**候选契约要求 `source_path` 是非空、定位现有文件的仓库相对路径（`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:29-31`）。
- **来源 B：**当前实现只把 `""` 识别为 `empty_required_field`，没有文件存在性或路径安全检查（`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:13-23`）；既有总结也明确记录这一差距（`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:47-49`）。
- **判断与状态：****已确认的契约/实现差距，未解决。**本 ledger 不把矩阵测试或一次性路径存在性检查写成处理器的引用完整性保证。是否及在哪里补校验属于 U02；任务 2.11 不修改实现。

### C02：字段与根结构候选约束尚未形成等价的实现诊断

- **来源 A：**候选契约规定根对象含 `formats` 数组，每项四个必填字段具有非空字符串等约束，并要求重复 ID、空字段和不可定位来源的拒绝行为由后续实验明确（`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:20-41`）。
- **来源 B：**当前代码直接索引 `document["formats"]`，只显式诊断严格空字符串和重复的非空 ID，没有为缺失字段、错误类型、空白或根级错误定义稳定结果（`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`）；既有总结将这些行为列为未覆盖范围（`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:45-50,71-73`）。
- **判断与状态：****已确认的覆盖差距，未解决。**这里不声称所有未覆盖输入都会被接受或都会抛出同一种异常，只记录缺少明确、稳定的处理契约；完整语义留在 U05。

### C03：整矩阵拒绝与保留有效 sibling 的语义竞争

- **来源 A：**主 `build_matrix` 在存在任一诊断时返回空矩阵（`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:48-59`）。
- **来源 B：**比较原型 `retain_valid_entries` 排除有定位诊断的条目并保留其余项，同时保留诊断（`spikes/spike-10-integration-evidence/src/compare_数据格式选择矩阵.py:17-32`）；固定无效夹具上两者输出不同（`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:32-43`）。
- **判断与状态：****有意并存的实验方案，不是代码互相矛盾；默认语义未决。**前者可能抑制有效 sibling，后者要求消费者理解非空诊断下的部分结果。没有消费者证据前不选优劣，见 I03、U03。

### C04：当前 Unicode 行为与长期身份规则之间仍有张力

- **来源 A：**当前边界测试明确断言原始码点排序，并要求 NFC 等价的组合序列与预组字符保持为两个独立 ID（`spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py:121-159`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-boundary-unicode.json:1-22`）。
- **来源 B：**主题总结将 `format_id` 的作用域、版本、Unicode 规范化和显示排序列为未决项（`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:70-72`）；Spike-05 也要求用大小写、Unicode 等案例重新验证稳定 ID（`docs/research/spike-05-integration-map/findings.md:138-140,163-168`）。
- **判断与状态：****局部已实现行为与未决产品规则并存，不是测试内部矛盾；长期语义未解决。**保留当前合成行为，不把它提升为跨 Spike 身份或格式版本决定，见 I04、U04。

## 限制

- 本增量只做本地仓库材料复核和证据记账，没有创建或修改原型、夹具或测试，也没有重跑 Spike-01 至 Spike-05 或 Spike-10 的命令。因此 F03 是当前断言内容，F04—F06 仅是历史实验记录，均不是本任务新增的测试通过声明。
- 本任务未进行真实项目研究、用户研究、格式解析或序列化往返、性能测量、安全评估、网络兼容性测试或跨 Spike 端到端验证。既有测试数量、计数和 `OK` 不能外推到这些范围（`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:45-52`）。
- 当前文件和行号反映本次阅读时的工作树；ledger 没有建立自动过期检测、内容摘要或持续引用完整性保证。后续引用检查、cross-spike 交接和反例清单属于独立任务，不在此预先宣称完成。
- 本任务未调用外部模型、付费 API 或公网服务，也未使用外部链接作为事实依据。

## 未验证假设

- **H01：摘要与排序足以支持格式选择。**只保留 `source_path`、输入输出摘要和排序后的 `format_id` 是否足以支持长期选择，尚无支持；跨格式语义与来源适用性仍由 U01、U06 跟踪（`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-49`）。
- **H02：当前失败策略有消费者收益。**整矩阵拒绝能避免误读，或保留无诊断条目能提高审查效率，都没有真实消费者证据；不能由 C03 的合成输出差异推断（`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:52-57`）。
- **H03：当前身份行为适合长期语义。**接受空矩阵、区分 NFC 等价 ID、采用原始码点排序及位置字符串排序是否满足未来需求仍未验证；局部测试不能将其提升为跨 Spike 身份或诊断排序决定（`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:54-63`）。
- **H04：固定规模阶梯可代表后续实验需求。**1、10、100、1000 的阶梯、逆序输入和统一字段模板是否足以选择后续性能实验规模仍未验证；它们不代表真实分布、最坏情况或性能目标（`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:96-99`）。

## 本增量的结论边界

事实支持审阅者定位候选契约、当前代码、合成断言、历史实验和 Spike-05 的跨材料缺口；推断只帮助解释差距与冲突；未知继续阻止默认格式、无损往返、引用完整性、证据新鲜度、失败原子性、长期身份和性能结论。本文不支持“JSON 或 YAML 更优”“跨 Spike 已兼容”“某冲突已由产品裁决”或“Specry 已批准该架构”。
