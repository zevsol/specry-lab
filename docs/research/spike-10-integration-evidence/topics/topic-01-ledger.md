# Topic 01 Evidence Ledger：能力与证据目录

> 本文仅完成 Spike-10 任务 1.11，是 `docs/research/spike-10-integration-evidence/topics/能力与证据目录.md` 的可替换 Phase-0 增量。它整理来源、推断、未知和冲突，不批准 Specry 架构、生产 API、跨 Spike 身份规则或集成决策。

## 记账口径

- **事实（F）**：可由当前仓库文件直接复核的内容，或明确标为“历史记录”的既有本地合成实验结果。历史记录不在本任务中升级为当前重跑结果。
- **推断（I）**：由事实得到的有限解释；推断不是仓库已作出的产品决定。
- **未知（U）**：现有材料没有回答、需要补充证据或独立裁决的问题。
- **冲突（C）**：来源之间的契约/实现差距、候选语义竞争或时点状态差异。每项均保留双侧来源和处理状态，不静默选取一侧覆盖另一侧。
- 所有来源均使用仓库相对路径；行号只帮助定位，路径存在不证明内容真实、新鲜、完整或适用于其他场景。

## 事实（Fact）

| ID | 事实与证据类型 | 来源路径 | 证据边界 |
| --- | --- | --- | --- |
| F01 | **候选契约。**目录项含 `capability_id`、`source_path`、`input_contract`、`output_contract`、`evidence_status` 五个必填字段；`source_path` 被描述为定位存在文件的仓库相对路径，状态限定为 `observed` 或 `proposed`。 | `docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:20-41` | 这是任务 1.1 的候选最小契约，不是完整 Schema、生产 API 或跨 Spike 共同语义。 |
| F02 | **当前代码。**`build_catalog` 显式检查空字符串字段和重复的非空 ID；有诊断时返回空 `capabilities`，否则按原始 `capability_id` 字符串排序。代码中没有文件存在性、仓库相对路径安全性或 `evidence_status` 枚举成员检查。 | `spikes/spike-10-integration-evidence/src/能力与证据目录.py:10-62` | 这是静态代码观察，不是本任务新增的运行结果；未列出的输入行为不能由“有两个诊断码”外推。 |
| F03 | **当前夹具与测试断言。**有效夹具的两项均标为 `observed`；无效夹具把首项 `source_path` 设为 `""`。测试断言有效项排序与字段保留、空来源的精确诊断、重复 ID 诊断顺序、空目录及三个 Unicode ID 的码点排序。 | `spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json:1-18`；`spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json:1-18`；`spikes/spike-10-integration-evidence/tests/test_能力与证据目录.py:13-155` | 夹具中的 `observed` 是继承来源记录的标签，不证明证据当前新鲜；测试文件中的断言不是本任务的重跑结果。 |
| F04 | **历史合成实验记录。**任务 1.8 记录了整目录拒绝与保留无诊断条目两种策略；在首个 `source_path` 为空且仍有有效 sibling 的夹具上，两者诊断相同，但目录输出分别为空和保留有效项。 | `docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:19-43`；`spikes/spike-10-integration-evidence/src/compare_能力与证据目录.py:17-54` | 本任务未重放该实验。一个无效夹具不能裁决策略优劣、默认原子性或真实消费者影响。 |
| F05 | **历史规模计数记录。**任务 1.9 记录固定规模 1、10、100、1000 的有效逆序合成目录；文档称各规模输入/输出条目数相等、诊断数为零且输出已排序，并明确只记录计数而非性能。 | `spikes/spike-10-integration-evidence/benchmarks/bench_能力与证据目录.py:11-60`；`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:185-226` | 本任务未重放基准。1000 是采样点而非上限；这些计数不证明耗时、内存、真实分布、引用完整性或证据新鲜度。 |
| F06 | **时点事实。**Spike-05 在提交 `063a092f278659f141975c13ace51e13bfdcb035` 的基线中只观察到 Spike-01 至 Spike-04 的预留 README，并明确要求其他分支合并后重查；当前工作树则存在四个 Spike 的实现文件。 | `docs/research/spike-05-integration-map/integration-map.md:5-8,193-196`；`docs/research/spike-05-integration-map/findings.md:146-158`；`spikes/spike-01-yaml-projector/projector.py`；`spikes/spike-02-path-linter/path_linter.py`；`spikes/spike-03-decomposer-contract/validator.py`；`spikes/spike-04-capability-runners/core.py` | “仅预留 README”只描述旧基线；当前文件存在只证明代码可定位，不证明本任务已重跑其测试或验证跨 Spike 交接。 |
| F07 | **既有跨材料缺口。**Spike-05 把同名 ID、状态、验收和错误语义列为不能直接当成共同契约的项目，并要求逐边区分已有证据、提案假设和待验证。 | `docs/research/spike-05-integration-map/evidence-inventory.md:214-228`；`docs/research/spike-05-integration-map/findings.md:160-177` | 这些缺口不支持“四个 Spike 已集成”；当前目录中相似字段名也不构成共同语义。 |

## 推断（Inference）

| ID | 有边界的推断 | 依据路径 | 不可推出的结论 |
| --- | --- | --- | --- |
| I01 | 当前实现与 F01 的候选契约不是完全等价的验证边界；现有测试即使按历史记录通过，也只能支持已断言的窄行为，不能支持“引用完整性已验证”或“非法状态已拒绝”。 | `docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:27-41`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24,26-62`；`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-51` | 不能由此自动决定应在处理器内补哪项校验，也不能宣称当前实现已满足完整候选契约。对应 C01、C02、U02、U05。 |
| I02 | `observed` 更适合作为“来源记录了合成观察”的来源标签，而不是“当前有效”的新鲜度判定；路径和状态两个字段不足以判断修订、重跑时间或来源变化后的过期状态。 | `docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:33,43-56`；`spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json:3-16`；`docs/research/spike-05-integration-map/findings.md:146-158` | 不能把现有条目标记为新鲜、跨 Spike 兼容或已批准。对应 U01。 |
| I03 | F04 的输出差异暴露的是失败呈现与消费语义选择，而不是性能或正确性胜负；在消费者规则未知时，两种策略都只能保留为实验选项。 | `docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:32-56`；`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:57-61,68-69` | 不能选择生产默认策略，也不能把被排除条目解释为能力不存在。对应 C03、U03。 |
| I04 | Spike-05 的旧“仅提案/仅预留 README”状态与当前实现文件并存可由基线时点解释，因此不应被当作当前内容矛盾，也不能机械沿用为当前状态。 | `docs/research/spike-05-integration-map/integration-map.md:5-8,193-196`；`docs/research/spike-05-integration-map/findings.md:146-158`；F06 列出的四个当前实现路径 | 不能用新文件存在倒推旧基线记录错误，也不能用旧状态否定当前独立能力证据。对应 C04。 |

## 未知（Unknown）

| ID | 未知项 | 已有线索与来源路径 | 解除未知所需内容 |
| --- | --- | --- | --- |
| U01 | **证据新鲜度。**目录项是否应携带来源修订、观察时间、精确命令、退出状态及重跑门槛，来源变化后如何标记过期，尚未确定。 | `docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:43-49`；`docs/research/spike-05-integration-map/findings.md:146-158`；`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:64-67` | 独立裁决字段与责任边界，并用会过期、重跑成功和重跑失败的本地合成案例验证；本任务不作选择。 |
| U02 | **来源校验范围与所有权。**文件存在、仓库相对性、路径越界、内容摘要和行号范围应由目录处理器还是独立流程检查，尚未确定。 | `docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-47,64-68`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24` | 明确检查所有权、失败诊断和安全边界，再用存在、缺失、绝对路径及越界路径等本地合成案例验证。对应 C01。 |
| U03 | **失败原子性与消费规则。**任一诊断是否阻断整份目录，或部分结果需要何种“不完整”标记及消费约束，尚未裁决。 | `docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:41-56`；`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:68-69` | 需要消费者契约、误读风险案例和恢复语义；当前 A/B 输出差异本身不足。对应 C03。 |
| U04 | **身份与 Unicode。**`capability_id` 的作用域、全局唯一性、Unicode 规范化及显示排序规则尚未确定；Spike-05 也保留大小写、Unicode 和稳定 ID 的跨 Spike 问题。 | `docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:59-60,69-70`；`docs/research/spike-05-integration-map/evidence-inventory.md:207-208,220-228`；`docs/research/spike-05-integration-map/findings.md:138-140` | 需要跨作用域同名、NFC 等价、改名、拆分/合并等合成案例及独立身份裁决；当前码点行为不能代替。 |
| U05 | **完整无效输入契约。**缺失字段、错误类型、空白、非法枚举、根级错误及跨项错误的诊断与排序仍未定义。 | `docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-49,70-71`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:10-62` | 需要明确各类输入边界、稳定诊断和精确测试；不能从现有两个诊断码推断其他输入会被安全拒绝。对应 C02。 |

## 冲突项（Conflicts）

### C01：`source_path` 候选约束与实现检查不一致

- **来源 A：**候选契约要求 `source_path` 是非空、定位存在文件的仓库相对路径（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:27-31`）。
- **来源 B：**当前实现只把 `""` 识别为 `empty_required_field`，没有文件存在性或路径安全检查（`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24`）；既有总结也明确记录这一差距（`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-47`）。
- **判断与状态：****已确认的契约/实现差距，未解决。**本 ledger 不把目录测试或一次性路径存在性检查写成处理器的引用完整性保证。是否及在哪里补校验属于 U02；任务 1.11 不修改实现。

### C02：`evidence_status` 枚举约束与实现检查不一致

- **来源 A：**候选契约把 `evidence_status` 限定为 `observed` 或 `proposed`（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:32-34`）。
- **来源 B：**当前代码仅对五个字段检查 `== ""`，没有任何枚举成员判断（`spikes/spike-10-integration-evidence/src/能力与证据目录.py:1-24`）；既有总结将非法枚举列为未覆盖行为（`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-49`）。
- **判断与状态：****已确认的契约/实现差距，未解决。**本 ledger 不声称其他状态值已被接受或拒绝为稳定契约，只记录代码缺少对应检查；完整无效输入语义留在 U05。

### C03：整目录拒绝与保留有效 sibling 的语义竞争

- **来源 A：**主 `build_catalog` 在存在任一诊断时返回空目录（`spikes/spike-10-integration-evidence/src/能力与证据目录.py:49-62`）。
- **来源 B：**比较原型 `retain_valid_entries` 排除有定位诊断的条目并保留其余项，同时保留诊断（`spikes/spike-10-integration-evidence/src/compare_能力与证据目录.py:17-32`）；固定无效夹具上两者输出不同（`docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:32-43`）。
- **判断与状态：****有意并存的实验方案，不是代码互相矛盾；默认语义未决。**前者可能抑制有效 sibling，后者要求消费者理解非空诊断下的部分结果。没有消费者证据前不选优劣，见 I03、U03。

### C04：Spike-05 旧基线状态与当前工作树文件状态不同

- **来源 A：**Spike-05 对指定旧提交记录“只有预留 README”，并将“仅提案”限定于该基线（`docs/research/spike-05-integration-map/integration-map.md:5-8,41-50,193-196`）。
- **来源 B：**当前工作树已有 `spikes/spike-01-yaml-projector/projector.py`、`spikes/spike-02-path-linter/path_linter.py`、`spikes/spike-03-decomposer-contract/validator.py` 和 `spikes/spike-04-capability-runners/core.py`；Spike-05 自身也要求合并后不要沿用旧状态（`docs/research/spike-05-integration-map/findings.md:146-158`）。
- **判断与状态：****可由证据时点解释，已限定，不作为当前未决矛盾。**本 ledger 对旧记录保留其提交边界，对当前只承认文件可定位；既不宣称旧观察错误，也不把当前文件存在升级为测试通过、跨 Spike 兼容或架构批准。

## 限制

- 本增量只做本地仓库材料复核和证据记账，没有创建或修改原型、夹具或测试，也没有重跑 Spike-01 至 Spike-05 或 Spike-10 的命令。因此 F04、F05 仅是历史实验记录，F03 是当前断言内容，均不是本任务新增的测试通过声明。
- 本任务未进行真实项目研究、用户研究、性能测量、安全评估、网络兼容性测试或跨 Spike 端到端验证。既有测试数量、计数和 `OK` 不能外推到这些范围（`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-51`）。
- 当前文件和行号反映本次阅读时的工作树；ledger 没有建立自动过期检测、内容摘要或持续引用完整性保证。后续引用检查属于独立任务，不在此预先宣称完成。
- 本任务未调用外部模型、付费 API 或公网服务，也未使用外部链接作为事实依据。

## 未验证假设

- **H01：路径与状态足以支持集成判断。**假设仅凭 `source_path` 和 `evidence_status` 就能判断当前有效性，尚无支持；这与 I02 的窄解释不能混同，仍由 U01 跟踪（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:43-56`）。
- **H02：当前失败策略有消费者收益。**整目录拒绝能避免误读，或保留无诊断条目能提高审查效率，都没有真实消费者证据；不能由 C03 的合成输出差异推断（`docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:52-56`）。
- **H03：当前身份行为适合长期语义。**接受空目录、区分 NFC 等价 ID、采用原始码点排序是否满足未来需求仍未验证；局部测试不能将其提升为跨 Spike 身份决定（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:177-183`）。

## 本增量的结论边界

事实支持审阅者定位候选契约、当前代码、合成断言、历史实验和 Spike-05 时点材料；推断只帮助解释差距与冲突；未知继续阻止新鲜度、完整性、失败原子性和跨 Spike 身份结论。本文不支持“证据已新鲜”“能力已跨 Spike 兼容”“某冲突已由产品裁决”或“Specry 已批准该架构”。
