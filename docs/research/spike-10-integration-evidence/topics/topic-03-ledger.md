# Topic 03 Evidence Ledger：身份和引用键交接

> 本文仅完成 Spike-10 任务 3.11，是 `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md` 的可替换 Phase-0 增量。它整理来源、推断、未知和冲突，不批准 Specry 架构、生产 API、全局身份模型、默认失败策略或跨 Spike 集成决策。

## 记账口径

- **事实（F）**：可由当前仓库文件直接复核的内容，或明确标为“历史记录”的既有本地合成实验结果。历史记录不在本任务中升级为当前重跑结果。
- **推断（I）**：由事实得到的有限解释；推断不是仓库已作出的产品决定。
- **未知（U）**：现有材料没有回答、需要补充证据或独立裁决的问题。
- **冲突（C）**：来源之间的契约/实现差距、候选语义竞争或局部行为与未决规则之间的张力。每项保留双侧来源和处理状态，不静默选取一侧覆盖另一侧。
- 所有来源均使用仓库相对路径；行号只帮助定位，路径存在不证明内容真实、新鲜、完整或适用于其他场景。

## 事实（Fact）

| ID | 事实与证据类型 | 来源路径 | 证据边界 |
| --- | --- | --- | --- |
| F01 | **候选契约。**交接表根对象含 `handoffs` 数组；每项含 `handoff_id`、`source_path`、`source_id`、`reference_key`、`target_id` 五个必填字段。`handoff_id` 在当次输入中唯一，`source_path` 被描述为定位现有文件的仓库相对路径；有效输出按 `handoff_id` 的 Unicode 码点升序排列，保留字段原值且 `diagnostics` 为 `[]`，不生成规范 ID、映射方向或解析状态。 | `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43` | 这是任务 3.1 的候选最小契约，不是完整 Schema、生产 API、全局身份模型或跨 Spike 映射决定。 |
| F02 | **当前代码。**`build_handoff_table` 直接读取 `document["handoffs"]`，显式检查五个字段是否严格等于空字符串以及非空 `handoff_id` 是否重复；诊断按 `(location, code, message)` 排序。有诊断时返回空 `handoffs`，否则按原始 `handoff_id` 字符串排序。代码中没有文件存在性、仓库相对路径安全性、字段类型、完整根结构、`reference_key` 解析或 `target_id` 目标解析。 | `spikes/spike-10-integration-evidence/src/身份和引用键交接.py:1-60` | 这是静态代码观察，不是本任务新增的运行结果；未显式处理的行为不能被描述为已有稳定拒绝或解析契约。 |
| F03 | **当前夹具与测试断言。**有效夹具逆序放置一条 Task→Flow 和一条 Slice→Operation 合成引用；无效夹具仅把首项 `target_id` 改为 `""`；另两个夹具分别表示空交接表和三个非排序 Unicode ID。测试断言有效项排序及字段保留、空目标的精确诊断、重复 ID 与空来源诊断的稳定顺序、空表结果，以及原始 Unicode 码点排序且不合并 NFC 等价 ID。 | `spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json:1-18`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json:1-18`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-boundary-empty.json:1-3`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-boundary-unicode.json:1-25`；`spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py:13-162` | 夹具只覆盖选定合成输入；把不同 Spike 的记录放在同一数组不建立它们之间的映射。测试文件中的断言不是本任务的重跑结果，也不证明目标存在或所有 Unicode 行为。 |
| F04 | **历史合成策略比较记录。**任务 3.8 对四个固定夹具比较整表拒绝与保留无当前诊断记录两种策略；记录称只有“有诊断且仍有有效 sibling”的无效夹具产生不同交接表输出，前者返回空表，后者保留 `spike-01.slice-to-operation`，两者诊断相同。 | `docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:19-43`；`spikes/spike-10-integration-evidence/src/compare_身份和引用键交接.py:17-54` | 本任务未重放该实验。“无当前诊断”不等于来源、引用或目标有效；一个无效夹具及测试内重复 ID 案例不能裁决策略优劣、生产默认原子性或真实消费者影响。 |
| F05 | **历史规模计数记录。**任务 3.9 使用规模 1、10、100、1000 的字段完整、ID 唯一且逆序的有效合成交接表；代码只输出记录数、诊断数、不同 `reference_key` 数和排序检查，既有总结记录各规模计数守恒、诊断数为零且输出已排序。 | `spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:11-59`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:30` | 本任务未重放基准。1000 是采样点而非上限；这些计数不证明耗时、吞吐量、内存、复杂度、真实分布或身份解析能力。 |
| F06 | **历史测试与引用检查记录。**任务 3.10 记录 2026-12-03 的完整测试命令结果为 `Ran 53 tests`、`OK`、退出状态为 0，并记录一次检查 23 个引用文件且缺失数为 0 的结果。 | `docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:32-42` | 这些数字属于该次历史记录，不是任务 3.11 的当前测试通过声明或持续引用完整性保证；报告耗时也不是交接处理性能指标。 |
| F07 | **现有实现的标识与引用作用域不同。**Spike-01 在其文档加载器中用跨三类集合共享的 `first_definitions` 检查重复 ID，并按指定目标集合解析引用；Spike-02 按 `(直接父目录, identifier)` 查重；Spike-03 按各对象集合建立目标 ID 集合并解析内部引用，`skillRefs`、`platformRefs` 调用时没有目标集合。 | `spikes/spike-01-yaml-projector/loader.py:128-187,189-232`；`spikes/spike-02-path-linter/path_linter.py:59-90`；`spikes/spike-03-decomposer-contract/validator.py:86-114,144-177,258-292` | 这些是当前实现的局部规则，不是共同身份语义。Spike-01 的共享查重不代表跨文件全局唯一，Spike-02 的父目录不证明业务所有权，Spike-03 无目标集合的外部引用不证明已解析。 |
| F08 | **既有跨材料身份缺口。**Spike-05 明确记录同名 `REQ-001` 不表示同一需求，技能 ID、语义路径和稳定 ID 缺少共同映射与生命周期规则；集成地图把技能 ID→路径/作用域、Flow/Task→切片/操作映射及 ID 治理列为待决定问题。 | `docs/research/spike-05-integration-map/evidence-inventory.md:214-228`；`docs/research/spike-05-integration-map/integration-map.md:176-189` | 这些是缺口和待裁决问题，不支持“相同字符串即同一实体”“两套对象必须一对一映射”或“跨 Spike 身份交接已完成”。 |

## 推断（Inference）

| ID | 有边界的推断 | 依据路径 | 不可推出的结论 |
| --- | --- | --- | --- |
| I01 | 当前实现与 F01 的候选契约不是完全等价的验证边界；即使既有测试按历史记录通过，也只能支持已断言的窄行为，不能支持“来源完整性已验证”“引用已解析”或“所有无效输入均被稳定拒绝”。 | `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43`；`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-53` | 不能由此自动决定应在处理器内补哪项校验，也不能宣称当前实现已满足完整候选契约。对应 C01、C02、U02、U03、U06。 |
| I02 | 有效输出中 Spike-01 记录排在 Spike-03 记录前只反映确定性排序；保留 `source_id`、`reference_key`、`target_id` 原值至多是交接索引整理，不是 Task/Flow 与 Slice/Operation 的映射或等价判断。 | `spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json:1-18`；`spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py:14-47`；`docs/research/spike-05-integration-map/integration-map.md:186-187` | 不能推断目标实体相同、映射方向或基数已确定，也不能推断跨 Spike 引用已经连通。对应 U01、U02。 |
| I03 | F04 的输出差异暴露的是失败呈现与消费语义选择，而不是身份正确性或策略优劣；在消费者规则未知时，两种策略都只能保留为实验选项。 | `docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:32-57`；`spikes/spike-10-integration-evidence/src/compare_身份和引用键交接.py:17-32` | 不能选择生产默认策略，也不能把被排除记录解释为目标不存在，或把保留记录解释为引用有效。对应 C03、U04。 |
| I04 | 当前 Unicode 案例证明的至多是原型保留原始字符串并按码点排序；NFC 等价 ID 被区分是局部实现行为，不是长期身份规则。 | `spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-boundary-unicode.json:1-25`；`spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py:121-162`；`docs/research/spike-05-integration-map/evidence-inventory.md:207-208` | 不能推断所有规范化形式、本地化排序、显示宽度或跨 Spike 身份等价已经解决。对应 C04、U05。 |
| I05 | F07 的作用域差异意味着重复、缺失或同名字符串必须连同命名空间和目标集合解释；把它们直接压平成五字段字符串会丢失判断身份等价所需的上下文。 | `spikes/spike-01-yaml-projector/loader.py:128-187`；`spikes/spike-02-path-linter/path_linter.py:77-90`；`spikes/spike-03-decomposer-contract/validator.py:86-114,144-177,280-292`；`docs/research/spike-05-integration-map/evidence-inventory.md:220-224` | 不能据此认定某一 Spike 的作用域应成为全局标准，也不能认定五字段契约必然不足或必须立即扩展；所需上下文仍待裁决。对应 C05、U01、U02。 |
| I06 | F05 的可重复计数只能支持固定合成输入上的结果整理与排序观察，不能替代性能实验；规模 1 还天然同时满足正序和逆序，不能单独证明重排。 | `spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:32-59`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:30,51-52` | 不能推断容量上限、性能随规模的变化、引用解析成本或真实项目最坏情况。对应 U07。 |

## 未知（Unknown）

| ID | 未知项 | 已有线索与来源路径 | 解除未知所需内容 |
| --- | --- | --- | --- |
| U01 | **跨 Spike 身份等价与生命周期。**不同 Spike 中同值或不同值 ID 何时表示同一实体，Flow/Task 与切片/操作是否映射、映射方向和基数，以及 ID 生成、持久化、改名、拆分、合并和迁移规则，尚未裁决。 | `docs/research/spike-05-integration-map/evidence-inventory.md:220-224`；`docs/research/spike-05-integration-map/integration-map.md:186-187`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:66-69` | 需要双向引用、同名不同实体、改名和拆分/合并等本地合成案例，以及独立身份治理裁决；当前排序和字段保留不能代替。对应 I02、I05。 |
| U02 | **引用键语义与目标解析。**`reference_key` 是否需要统一位置语法、目标类型、来源版本或解析状态，JSON Pointer 与数组下标等形式如何互操作，以及技能/平台等外部字符串引用如何解析，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:32-34,58-61`；`spikes/spike-03-decomposer-contract/validator.py:280-292`；`docs/research/spike-05-integration-map/integration-map.md:182,186` | 需要可定位与不可定位引用、跨格式位置、缺失目标、外部目标和来源变化案例，并明确解析责任与诊断；当前不透明字符串保留不能代替。 |
| U03 | **来源校验范围、新鲜度与所有权。**文件存在、仓库相对性、路径越界、内容摘要、行号范围和来源修订应由交接处理器还是独立流程检查，来源变化后如何标记过期，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:30-31,51-55`；`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:14-24`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-48,68-70` | 明确检查所有权、元数据、失败诊断和安全边界，再用存在、缺失、绝对路径、越界、过期及重跑等本地合成案例验证。对应 C01。 |
| U04 | **失败原子性与消费规则。**任一诊断是否阻断整份交接表，或部分结果需要何种“不完整”标记及消费约束，尚未裁决。 | `docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:41-57`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:49-50,70-71` | 需要消费者契约、误读风险案例、根级/跨记录诊断处理、部分结果标记和恢复语义；当前 A/B 输出差异本身不足。对应 C03。 |
| U05 | **身份作用域与 Unicode。**`handoff_id`、`source_id`、`target_id` 各自的作用域、唯一性边界、Unicode 规范化、等价 ID 冲突处理及显示排序规则尚未确定。 | `docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:55-63,71-72`；`docs/research/spike-05-integration-map/evidence-inventory.md:207-208,220-224`；`spikes/spike-02-path-linter/path_linter.py:77-90` | 需要跨作用域同名、NFC 等价、大小写、改名及拆分/合并等合成案例和独立身份裁决；当前码点行为与任一局部查重规则都不能代替。对应 C04、C05。 |
| U06 | **完整无效输入契约。**根对象或 `handoffs` 缺失/类型错误、必填字段缺失、非字符串值、空白字符串、非法来源、目标缺失和引用不可解析的诊断码、位置及排序仍未定义；位置字符串字典序与自然数索引顺序的差异也未裁决。 | `spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-50,72-73` | 需要明确各类输入边界、稳定诊断、自然数或字符串排序规则及精确测试；不能从现有两个诊断码推断其他输入会被安全拒绝。对应 C02。 |
| U07 | **真实性与性能验证。**真实但可公开使用的数据范围、性能指标、测试环境、规模选择和可接受阈值均未定义，固定计数无法回答这些问题。 | `spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:11-59`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:51-52,73-74` | 需要另行定义测量方法、环境、原始数据保存方式和审查目标；1000 条采样及重复计数不能代替。对应 I06。 |

## 冲突项（Conflicts）

### C01：`source_path` 候选约束与实现检查不一致

- **来源 A：**候选契约要求 `source_path` 是非空、定位现有文件的仓库相对路径（`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:30-31`）。
- **来源 B：**当前实现只把 `""` 识别为 `empty_required_field`，没有文件存在性或路径安全检查（`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:14-24`）；既有总结也明确记录这一差距（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-48`）。
- **判断与状态：****已确认的契约/实现差距，未解决。**本 ledger 不把交接表测试或一次性路径存在性检查写成处理器的引用完整性保证。是否及在哪里补校验属于 U03；任务 3.11 不修改实现。

### C02：字段、根结构与引用约束尚未形成等价的实现诊断

- **来源 A：**候选契约规定根对象含 `handoffs` 数组，每项五个必填字段具有非空字符串等约束，并把不可定位来源及后续拒绝行为留给显式实验（`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43`）。
- **来源 B：**当前代码直接索引 `document["handoffs"]`，只显式诊断严格空字符串和重复的非空 ID，没有为缺失字段、错误类型、空白、根级错误、不可解析引用或缺失目标定义稳定结果（`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`）；既有总结将这些行为列为未覆盖范围（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-50,72-73`）。
- **判断与状态：****已确认的覆盖差距，未解决。**这里不声称所有未覆盖输入都会被接受或都会抛出同一种异常，只记录缺少明确、稳定的处理契约；完整语义留在 U02、U03、U06。

### C03：整表拒绝与保留无当前诊断 sibling 的语义竞争

- **来源 A：**主 `build_handoff_table` 在存在任一诊断时返回空交接表（`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:49-60`）。
- **来源 B：**比较原型 `retain_valid_entries` 排除有定位诊断的记录并保留其余项，同时保留诊断（`spikes/spike-10-integration-evidence/src/compare_身份和引用键交接.py:17-32`）；固定无效夹具上两者输出不同（`docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:32-43`）。
- **判断与状态：****有意并存的实验方案，不是代码互相矛盾；默认语义未决。**前者可能抑制无当前诊断的 sibling，后者要求消费者理解非空诊断下的部分结果。没有消费者证据前不选优劣，见 I03、U04。

### C04：当前 Unicode 行为与长期身份规则之间仍有张力

- **来源 A：**当前边界测试明确断言原始码点排序，并要求 NFC 等价的组合序列与预组字符保持为两个独立 `handoff_id`（`spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py:121-162`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-boundary-unicode.json:1-25`）。
- **来源 B：**主题总结将身份作用域、唯一性、Unicode 规范化和显示排序列为未决项（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:59-63,71-72`）；Spike-05 也保留大小写和 Unicode 规范化问题（`docs/research/spike-05-integration-map/evidence-inventory.md:207-208`）。
- **判断与状态：****局部已实现行为与未决产品规则并存，不是测试内部矛盾；长期语义未解决。**保留当前合成行为，不把它提升为跨 Spike 身份等价或显示排序决定，见 I04、U05。

### C05：各来源的 ID 唯一性与引用解析作用域不同

- **来源 A：**Spike-01 在当前文档的三类集合间共享重复 ID 检查，并按显式目标集合解析引用（`spikes/spike-01-yaml-projector/loader.py:128-187,189-232`）；Spike-02 则只在相同直接父目录内查重（`spikes/spike-02-path-linter/path_linter.py:77-90`）。
- **来源 B：**Spike-03 按对象集合维护目标 ID，内部引用带目标集合而 `skillRefs`、`platformRefs` 不带目标集合（`spikes/spike-03-decomposer-contract/validator.py:86-114,144-177,258-292`）；当前交接原型只在单份输入内查重 `handoff_id`，并把来源和目标 ID、引用键作为不透明字符串保留（`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:26-60`）。Spike-05 明确尚未建立这些标识的共同映射（`docs/research/spike-05-integration-map/evidence-inventory.md:220-224`）。
- **判断与状态：****已确认的作用域与语义差异，共同交接规则未解决。**这些差异不自动构成任一局部实现的缺陷，也不能靠选择其中一个作用域静默消除。交接记录需要保留哪些命名空间、目标类型和解析上下文属于 U01、U02、U05；见 I05。

## 限制

- 本增量只做本地仓库材料复核和证据记账，没有创建或修改原型、夹具或测试，也没有重跑 Spike-01 至 Spike-05 或 Spike-10 的命令。因此 F03 是当前断言内容，F04—F06 仅是历史实验记录，均不是本任务新增的测试通过声明。
- 本任务未进行真实项目研究、用户研究、跨 Spike 引用解析、身份映射、性能测量、安全评估、网络兼容性测试或端到端验证。既有测试数量、计数和 `OK` 不能外推到这些范围（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-53`）。
- 当前文件和行号反映本次阅读时的工作树；ledger 没有建立自动过期检测、内容摘要或持续引用完整性保证。后续引用检查、cross-spike 交接和反例清单属于独立任务，不在此预先宣称完成。
- 本任务未调用外部模型、付费 API 或公网服务，也未使用外部链接作为事实依据。

## 未验证假设

- **H01：五字段交接表足以支持证据索引。**来源命名空间、修订、目标类型、映射方向、解析状态和生命周期信息是否必须进入契约，尚无支持；这与 I02 的窄解释不能混同，仍由 U01—U03 跟踪（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:55-60`）。
- **H02：不透明引用键足以支持后续交接。**推迟位置语法统一是否仍能支持改名、失效追踪、目标解析和跨格式交接，尚未验证；不能由字段原值保留推断（`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:58-61`）。
- **H03：当前失败策略有消费者收益。**整表拒绝能避免误读，或保留无当前诊断记录能提高审查效率，都没有真实消费者证据；不能由 C03 的合成输出差异推断（`docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:52-57`）。
- **H04：当前身份与排序行为适合长期语义。**接受空交接表、区分 NFC 等价 ID、采用原始码点排序及位置字符串排序是否满足未来需求仍未验证；局部测试不能将其提升为跨 Spike 身份或诊断排序决定（`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:55-63`）。
- **H05：固定规模阶梯可代表后续实验需求。**1、10、100、1000 的阶梯、逆序输入和统一字段模板是否足以选择后续性能实验规模仍未验证；它们不代表真实分布、最坏情况或性能目标（`spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:11-59`）。

## 本增量的结论边界

事实支持审阅者定位候选契约、当前代码、合成断言、历史实验以及不同 Spike 的局部身份规则；推断只帮助解释差距与冲突；未知继续阻止跨 Spike 身份等价、引用解析、来源新鲜度、失败原子性、长期 Unicode 规则和性能结论。本文不支持“相同 ID 即相同实体”“不同 Spike 已完成身份交接”“某失败策略更优”“某冲突已由产品裁决”或“Specry 已批准该架构”。
