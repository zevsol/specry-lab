# Spike-05 任务 1.1：候选输入、输出、标识与假设证据清单

## 1. 范围与标注规则

本清单对应提交 `063a092f278659f141975c13ace51e13bfdcb035`，只完成 `openspec/changes/spike-05-integration-map/tasks.md` 的任务 1.1。来源为当前仓库已有的 Phase-0 研究，以及 Spike-01 至 Spike-04 的提案、设计和 spec delta；不依赖其他分支的未合并发现。

- **已有证据**：当前 Phase-0 文档记录的本地 toy 原型、确定性脚本或测试观察。它只证明对应合成实验中的行为，不证明生产适用性，也不表示本次重新运行了那些测试。
- **提案假设**：只出现在 Spike-01 至 Spike-04 的 OpenSpec 提案、设计或 spec delta 中的候选契约。提案中的 `MUST` 是待实现要求，不是已实现或已测试的事实。
- **待验证**：来源明确留下的开放问题，或不同材料之间尚无共同契约的标识、语义和假设；需要后续证据或有权的人决定。
- 行号（如 `OBS-T01`）只是本清单的索引，不是 Specry 的对象标识。来源均使用当前仓库相对路径和行号。

四个工程 Spike 的原型入口仍分别写明“reserved for”未来原型，研究入口也只是记录约定，未提供可审查的实现结果：`spikes/spike-01-yaml-projector/README.md:1-3`、`spikes/spike-02-path-linter/README.md:1-3`、`spikes/spike-03-decomposer-contract/README.md:1-3`、`spikes/spike-04-capability-runners/README.md:1-3`，以及 `docs/research/spike-01-yaml-projector/README.md:1-3`、`docs/research/spike-02-path-linter/README.md:1-3`、`docs/research/spike-03-decomposer-contract/README.md:1-3`、`docs/research/spike-04-capability-runners/README.md:1-3`。因此第 3 节的候选均不升格为已有证据。

## 2. 观察结果：Phase-0 已有证据

### 2.1 能力组合拓扑与外部壳子

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OBS-T01 | 输入 | 共用夹具版本 `fixture-2026.12.02`、合成需求 `REQ-001`，以及成功样本 `function`/`class`、失败样本 `empty`/`unknown`。 | `docs/research/topology-comparison.md:25-34` | 已有证据 |
| OBS-T02 | 输入 | 五个实验动作 `parse_code`、`classify_fragment`、`summarize_fragment`、`suggest_tests`、`validate_input`；`raw` 是 Skills 组合的初始就绪键。 | `docs/research/topology-comparison.md:27-34`；`docs/research/skills-topology.md:30-40` | 已有证据 |
| OBS-T03 | 输入 | Skills 边界实验使用最小目录、Mock 动作、缺失动作 `ghost`、不可满足依赖/环及同名替换；Blackboard 边界实验使用最小订阅图、Mock 订阅者和 `RuntimeError` 失败注入。 | `docs/research/skills-edge-cases.md:21-37`；`docs/research/blackboard-edge-cases.md:19-32` | 已有证据 |
| OBS-T04 | 输入 | 四类壳子分别消费命令请求、逐轮对话、图节点选择和 IDE 检查事件，统一调用可注入的 `analyze_fragment(raw)`。 | `docs/research/shell-adapters.md:25-43` | 已有证据 |
| OBS-T05 | 输出 | 三拓扑成功分支的 `final_state` 均含 `raw`、`normalized`、`fragment_kind`、`summary`、`tests` 且 `ok=true`；失败分支共享 `raw`、`normalized`、`fragment_kind` 和相同 `error`，但 Skills 不产出空 `summary`/`tests`。 | `docs/research/topology-comparison.md:177-184` | 已有证据 |
| OBS-T06 | 输出 | Pipeline 暴露 `connection_order`、阶段 `trajectory`、`error` 和失败前缀轨迹；Blackboard 暴露 `event_log`、实际消费 `trajectory`、`failures`、`error`。 | `docs/research/topology-comparison.md:46-48,64-69,76-108` | 已有证据 |
| OBS-T07 | 输出 | Skills 暴露 `selected`、`skipped`、`rationale`、依赖推导顺序和 `CompositionCost(catalog_size, selected_count, skipped_count, dependency_edges)`。 | `docs/research/topology-comparison.md:118-154`；`docs/research/skills-edge-cases.md:68-92` | 已有证据 |
| OBS-T08 | 输出 | 壳子实验输出请求/响应信封、助手轮次、节点输出或诊断列表，并记录声明的 `conversion_points`；同一核心在四壳子中的成功语义和失败文案可对照。 | `docs/research/shell-adapters.md:79-104` | 已有证据 |
| OBS-T09 | 标识 | `REQ-001` 在本拓扑实验中表示“代码片段理解与测试建议”；`fixture-2026.12.02` 指向 `spikes/topology-lab/fixtures.py` 的夹具版本。 | `docs/research/topology-comparison.md:25-34` | 已有证据 |
| OBS-T10 | 标识 | 状态键包括 `raw`、`normalized`、`fragment_kind`、`summary`、`tests`、`error`；它们只是 toy 动作的输入/输出键。 | `docs/research/topology-comparison.md:73-87,177-184` | 已有证据 |
| OBS-T11 | 标识 | 阶段名、订阅者名和技能名分别用于顺序轨迹、fire-once 去重及按名替换；同名订阅者/动作的去重并非已解决语义。 | `docs/research/topology-comparison.md:46-55,80-100,127-143` | 已有证据 |
| OBS-T12 | 标识 | 图壳子使用“节点 id → 内部动词”的 `NODE_VERBS`；IDE 壳子使用 `didOpen`、`didChange`、`workspace/check` 事件名和 LSP 风格 `range`。 | `docs/research/shell-adapters.md:62-77` | 已有证据 |

### 2.2 事实源与数据流

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OBS-D01 | 输入 | 共用数据流夹具含 3 条需求事实、3 条实现标记、1 条变更和 1 条冲突；变更修改 `REQ-002.acceptance_criteria` 并显式携带 `related_marker_ids=("IMPL-002",)`。 | `docs/research/dataflow-paradigms.md:44-64` | 已有证据 |
| OBS-D02 | 输入 | JSON 图谱以 `nodes` + `relations` 和对象变更为输入；Markdown 混合以散文及 `<!-- specry:... -->` 注释元数据为输入；对话流以有序事件流和修正事件为输入。 | `docs/research/dataflow-paradigms.md:32-42` | 已有证据 |
| OBS-D03 | 输入 | 对话流边界输入覆盖 `fact_add`、`marker_add`、`change`、`conflict`、`fact_correct`、`marker_correct`，以及重复、乱序和目标始终缺失的事件。 | `docs/research/dataflow-paradigms-conversation-log-edges.md:45-68` | 已有证据 |
| OBS-D04 | 输出 | 三方案都能派生可对照的 `state_view`，固定键顺序序列化可重复得到相同字节；三者都不访问网络或调用模型。 | `docs/research/dataflow-paradigms.md:86-98` | 已有证据 |
| OBS-D05 | 输出 | 变更轨迹暴露 `propagated` 或 `manual_edits_required`、`missing_relations`、`explicit_edit_count`；运行器另报 `maintenance_action_count`。 | `docs/research/dataflow-paradigms.md:66-82,100-115` | 已有证据 |
| OBS-D06 | 输出 | 漂移视图分别报告 `stale_markers`、`drifted_markers`、`missing_markers`、`conflicts`；冲突保留 `needs_confirmation`，维护动作找不到目标时返回 `updated=False`。 | `docs/research/dataflow-paradigms.md:149-160,190-205` | 已有证据 |
| OBS-D07 | 输出 | JSON 变更建立 `modifies`（change→requirement）和 `affects`（change→marker）边，仅传播到显式关联标记，并显式暴露未知引用和悬空边。 | `docs/research/dataflow-paradigms-json-graph-edges.md:8-42` | 已有证据 |
| OBS-D08 | 输出 | Markdown 的 `text_marker_conflicts` 同时保留结构化 `requirement_id` 与散文 `heading_id`，只呈现冲突而不覆盖任一层。 | `docs/research/dataflow-paradigms-markdown-hybrid-edges.md:45-68` | 已有证据 |
| OBS-D09 | 输出 | 对话流重放可挂起后应用乱序修正，并把永久缺失目标的修正列入 `dangling_corrections`，再折叠进 `missing_relations`。 | `docs/research/dataflow-paradigms-conversation-log-edges.md:45-68` | 已有证据 |
| OBS-D10 | 标识 | 数据流夹具中的 `REQ-001`、`REQ-002`、`REQ-003` 分别表示事实来源追溯、可重复序列化和变更影响传播；实现标记为 `IMPL-001` 至 `IMPL-003`，变更为 `CHG-001`，冲突为 `CONFLICT-001`。 | `docs/research/dataflow-paradigms.md:48-60` | 已有证据 |
| OBS-D11 | 标识 | 实验状态词仅为 `synced`、`stale`、`missing`，冲突状态为 `needs_confirmation`；这些不是生产状态机。 | `docs/research/dataflow-paradigms.md:62-64` | 已有证据 |
| OBS-D12 | 标识 | 漂移检查依赖显式 `requirement_id`、`related_marker_ids` 和 `status`；JSON 关系名包括 `modifies`、`affects`。 | `docs/research/dataflow-paradigms.md:162-177`；`docs/research/dataflow-paradigms-json-graph-edges.md:26-33` | 已有证据 |
| OBS-D13 | 标识 | 对话流按 `change_id`、事实/标记 id 和冲突 id 对账或去重；事件类型包括 `change`、`fact_correct`、`marker_correct`。 | `docs/research/dataflow-paradigms-conversation-log-edges.md:45-68` | 已有证据 |
| OBS-D14 | 标识 | Markdown 窄子集同时用注释中的 `id="..."` 和标题 `## <id> <title>` 表示需求 id，两者可能漂移。 | `docs/research/dataflow-paradigms-markdown-hybrid-edges.md:45-59` | 已有证据 |

### 2.3 UX 形态脚本

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OBS-U01 | 输入 | 共用脚本情境包含一条 Mock 需求、两个解释选项、一个待确认影响、四个关联节点和一个风险信号。 | `docs/research/ux-form-factors.md:3-13` | 已有证据 |
| OBS-U02 | 输入 | 对话/CLI 默认选择 `OPT-B` 并确认，后台护栏以 `OPT-A` 为候选；脚本另含拒绝、取消、缺失回答、未知命令、节点选择/展开及风险复核/延后/忽略动作。 | `docs/research/ux-form-factors.md:12-22` | 已有证据 |
| OBS-U03 | 输出 | 对话分诊输出逐轮需求/节点/选项、选择确认和风险摘要；CLI 输出摘要、关系、选项、变更预览、确认结果及命令错误/用法。 | `docs/research/ux-form-factors.md:15-20` | 已有证据 |
| OBS-U04 | 输出 | 节点画布输出节点/边、直接关系、可见/隐藏清单和无效关联反馈；后台护栏输出触发依据、可选提示及复核/延后/忽略记录，重复风险事件被去重。 | `docs/research/ux-form-factors.md:21-22` | 已有证据 |
| OBS-U05 | 标识 | CLI 情境显式使用需求 ID、选项 ID、确认 ID；`OPT-A`、`OPT-B` 是本轮两个解释选项标识。 | `docs/research/ux-form-factors.md:12,28-33,39-42` | 已有证据 |
| OBS-U06 | 标识 | 节点画布以节点和边表达需求及关联，后台护栏以风险事件和触发依据组织记录；脚本未给出生产级命名或 ID 协议。 | `docs/research/ux-form-factors.md:21-22,39-42` | 已有证据 |

### 2.4 最小工作单元与命名/索引

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OBS-M01 | 输入 | 每情境规模为 4、8、16、32，`seed=0`，情境为 `personal`、`team`、`japan-regulated`；候选类型为 `feature-slice`、`state-node`、`skill-id`、`interface-contract`。 | `docs/research/minimal-unit-study.md:11-22` | 已有证据 |
| OBS-M02 | 输入 | 固定名称/跨语种别名池、范围池和循环 Mock 关联生成对象；另有独立 `boundary_units()` 覆盖跨范围同名、同范围同名和跨语种别名。 | `docs/research/minimal-unit-study.md:24-50` | 已有证据 |
| OBS-M03 | 输入 | 查询由样本显示名/别名加 `__missing__` 构成；改名/重排只把首对象追加 ` Renamed` 并移到末尾。 | `docs/research/minimal-unit-study.md:109-119,178-197` | 已有证据 |
| OBS-M04 | 输出 | 索引实验分别输出冲突对象数/冲突率、不同标识数、精确命中、未命中、歧义查询/候选数和候选扫描量。 | `docs/research/minimal-unit-study.md:98-119` | 已有证据 |
| OBS-M05 | 输出 | 改名/重排输出顺序号重分配与旧引用碰撞、语义路径改名与旧路径未解析、不透明 ID 变化与旧 ID 未解析、旧显示名查询候选。 | `docs/research/minimal-unit-study.md:109-119,178-197` | 已有证据 |
| OBS-M06 | 输出 | 失败样例可复现同范围路径冲突、顺序号旧引用错指、语义路径改名后的未解析/错指、稳定 ID 的旧名遗忘，以及 NFKC + `casefold()` 归一化碰撞。 | `docs/research/minimal-unit-study.md:211-247` | 已有证据 |
| OBS-M07 | 标识 | 原始对象 ID 为 `{scenario}-{四位递增序号}`，从 `0001` 开始；它是实验对象身份，不是已选定的产品 ID。 | `docs/research/minimal-unit-study.md:11-22` | 已有证据 |
| OBS-M08 | 标识 | 四个候选类型标签为 `feature-slice`、`state-node`、`skill-id`、`interface-contract`；算法对它们执行相同规则，没有类型专属验证。 | `docs/research/minimal-unit-study.md:56-65` | 已有证据 |
| OBS-M09 | 标识 | 层级顺序号格式为 `{scope}#{三位局部序号}`，按原始范围和输入出现顺序分配。 | `docs/research/minimal-unit-study.md:67-79` | 已有证据 |
| OBS-M10 | 标识 | 语义路径格式为 `{scope}/{display_name}`，整条路径以 NFKC + `casefold()` 比较；范围可含 `/`，未定义转义或持久化协议。 | `docs/research/minimal-unit-study.md:80-88` | 已有证据 |
| OBS-M11 | 标识 | 不透明 ID 是原始 `unit.id` 的 SHA-256 前 12 个十六进制字符；显示名/别名另建 NFKC + `casefold()` 索引并保留原始值。 | `docs/research/minimal-unit-study.md:89-96`；`docs/research/minimal-unit-study.md:243-247` | 已有证据 |

### 2.5 失败模式探针

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OBS-F01 | 输入 | 过度拆解：非空 `leaf_tasks` 及布尔 `independent_acceptance`，至少两个叶任务且全部无独立验收价值时命中。 | `docs/research/failure-modes-mitigation.md:16-30` | 已有证据 |
| OBS-F02 | 输出 | 过度拆解：返回叶任务证据位置、`medium` 置信标记及样例 `leaf-open`、`leaf-insert`、`leaf-save`；混合样例只要一项可独立验收即无信号。 | `docs/research/failure-modes-mitigation.md:27-40` | 已有证据 |
| OBS-F03 | 输入 | 交接上下文丢失：上游 `required_fields` 与交接对象 `handoff`；只检查声明字段的键存在性。 | `docs/research/failure-modes-mitigation.md:51-65` | 已有证据 |
| OBS-F04 | 输出 | 交接上下文丢失：报告 `input.handoff.constraints`、`input.handoff.decisions` 等缺失路径，不补造原内容。 | `docs/research/failure-modes-mitigation.md:57-75` | 已有证据 |
| OBS-F05 | 输入 | 规格/实现漂移：`spec_markers` 与 `implementation_markers` 的同名字段值及单侧缺失。 | `docs/research/failure-modes-mitigation.md:86-99` | 已有证据 |
| OBS-F06 | 输出 | 规格/实现漂移：返回两侧证据路径和原值，如 `output_format=json` 对 `yaml`；相同字段不告警。 | `docs/research/failure-modes-mitigation.md:92-109` | 已有证据 |
| OBS-F07 | 输入 | 循环依赖：显式有向节点和依赖列表；未知依赖返回信息不足。 | `docs/research/failure-modes-mitigation.md:120-134` | 已有证据 |
| OBS-F08 | 输出 | 循环依赖：返回环路径、环节点、直接/传递阻塞集合及依赖证据路径；样例环为 `build -> package -> test -> build`。 | `docs/research/failure-modes-mitigation.md:124-143` | 已有证据 |
| OBS-F09 | 输入 | 静默假设：`confirmed=false`、`status=decision` 的解释记录及 `affected_artifacts`。 | `docs/research/failure-modes-mitigation.md:154-168` | 已有证据 |
| OBS-F10 | 输出 | 静默假设：返回状态证据、解释原文和声明的受影响产物；`status=open` 的未确认解释不命中。 | `docs/research/failure-modes-mitigation.md:160-178` | 已有证据 |
| OBS-F11 | 输入 | 并行修改冲突：补丁的 `file`、`field`、显式 `value`，按 `(file, field)` 分组比较异值。 | `docs/research/failure-modes-mitigation.md:189-203` | 已有证据 |
| OBS-F12 | 输出 | 并行修改冲突：保留全部补丁 ID 和原始值（样例 `patch-a=30`、`patch-b=60`），不自动合并。 | `docs/research/failure-modes-mitigation.md:195-213` | 已有证据 |
| OBS-F13 | 输入 | 证据过期：`evidence_input_version`、`current_input_version`、结论 ID 和证据路径。 | `docs/research/failure-modes-mitigation.md:224-238` | 已有证据 |
| OBS-F14 | 输出 | 证据过期：返回结论 ID、两侧版本和旧证据路径；只判断字符串不一致，不推断版本先后。 | `docs/research/failure-modes-mitigation.md:230-248` | 已有证据 |
| OBS-F15 | 输入 | 验证假绿：测试状态、显式验收的 `covered` 与证据列表，以及 `completion.claimed` 和完成证据。 | `docs/research/failure-modes-mitigation.md:259-273` | 已有证据 |
| OBS-F16 | 输出 | 验证假绿：分别报告验收未覆盖、验收缺证据、声明完成但缺完成证据；测试失败/跳过不属于此“假绿”规则。 | `docs/research/failure-modes-mitigation.md:265-283` | 已有证据 |
| OBS-F17 | 输出 | 八类探针共用 `detected`、`no_signal`、`insufficient_information`；命中时返回证据位置，无信号不等于风险不存在。 | `docs/research/failure-modes-mitigation.md:9-14` | 已有证据 |
| OBS-F18 | 标识 | 八类局部规则标识为 `overdecomposition`、`context_loss`、`spec_drift`、`dependency_cycle`、`silent_assumption`、`parallel_conflict`、`stale_evidence`、`false_green`。 | `docs/research/failure-modes-mitigation.md:16,51,86,120,154,189,224,259` | 已有证据 |
| OBS-F19 | 标识 | 证据新鲜度样例使用 `v1`/`v2` 或任意相同标签 `release-a`；标签身份不等于内容真实性。 | `docs/research/failure-modes-mitigation.md:224-248` | 已有证据 |

## 3. 四个工程 Spike 的提案假设

### 3.1 Spike-01：YAML 项目投影器

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| PROP-1I01 | 输入 | 有说明的合成 YAML 夹具，至少两个业务切片可引用同一个操作 ID，并引用操作和数据节点。 | `openspec/changes/spike-01-yaml-projector/proposal.md:7-11`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:9-17` | 提案假设 |
| PROP-1I02 | 输入 | 缺失 ID、重复 ID、未解析引用、格式错误记录和过长切片等无效/边界夹具。 | `openspec/changes/spike-01-yaml-projector/design.md:7-12`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:19-27` | 提案假设 |
| PROP-1I03 | 输入 | 被标记为已变更的操作，以及可配置的切片规模阈值；默认拟验证 50 行上限假设。 | `openspec/changes/spike-01-yaml-projector/design.md:20-25`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:29-37` | 提案假设 |
| PROP-1O01 | 输出 | 可序列化、重复运行等价的操作树，共享操作只出现一次并关联两个切片。 | `openspec/changes/spike-01-yaml-projector/design.md:20-25`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:9-17` | 提案假设 |
| PROP-1O02 | 输出 | 可序列化、稳定的数据流节点/边列表，不包含图形渲染结果。 | `openspec/changes/spike-01-yaml-projector/design.md:20-25` | 提案假设 |
| PROP-1O03 | 输出 | 有边界的影响范围列表，列出直接影响的切片和下游节点，并区分显式声明关系与推导关系。 | `openspec/changes/spike-01-yaml-projector/design.md:27-31`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:29-37` | 提案假设 |
| PROP-1O04 | 输出 | 通过源位置或记录标识定位格式错误、重复 ID、缺失 ID 和未解析引用，不编造缺失实体。 | `openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:19-27` | 提案假设 |
| PROP-1D01 | 标识 | 以稳定 ID 关联业务切片、操作和数据节点，展示名称不作引用键；操作 ID 用于跨切片共享。 | `openspec/changes/spike-01-yaml-projector/design.md:20-24`；`openspec/changes/spike-01-yaml-projector/specs/yaml-projector-spike/spec.md:13-17` | 提案假设 |

### 3.2 Spike-02：语义路径与命名检查器

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| PROP-2I01 | 输入 | 临时目录树或字典夹具，检查器只读扫描，不修改真实仓库路径。 | `openspec/changes/spike-02-path-linter/proposal.md:23-27`；`openspec/changes/spike-02-path-linter/design.md:19-24` | 提案假设 |
| PROP-2I02 | 输入 | 显式配置或纯函数参数，包括标识格式、指定作用域、作用域内重复规则和可配置路径长度限制。 | `openspec/changes/spike-02-path-linter/design.md:19-24`；`openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:19-26` | 提案假设 |
| PROP-2I03 | 输入 | 正例、边界例、冲突例，以及同一标识出现在两个不同已配置作用域的样例。 | `openspec/changes/spike-02-path-linter/design.md:7-11`；`openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:19-26` | 提案假设 |
| PROP-2O01 | 输出 | 稳定、可定位的诊断，包含相对路径、规则 ID 和简短说明，且夹具路径保持不变。 | `openspec/changes/spike-02-path-linter/design.md:7-11`；`openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:9-17` | 提案假设 |
| PROP-2O02 | 输出 | 标识格式、作用域内重复和路径长度规则的通过与拒绝示例，同时给出阈值解释。 | `openspec/changes/spike-02-path-linter/design.md:19-24`；`openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:19-26` | 提案假设 |
| PROP-2O03 | 输出 | 将机械规则发现与需要人工判断的命名问题分开；语义不明时输出待确认，而不宣称语义正确。 | `openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:28-36` | 提案假设 |
| PROP-2D01 | 标识 | `SK-XX` 仅作样例技能标识符；规则 ID 用作诊断标识，相对路径用作定位信息。 | `openspec/changes/spike-02-path-linter/proposal.md:7-11`；`openspec/changes/spike-02-path-linter/design.md:19-24` | 提案假设 |
| PROP-2D02 | 标识 | 标识唯一性以已配置作用域为边界，不预设全局唯一；具体作用域标识格式尚未给出。 | `openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:19-26` | 提案假设 |

### 3.3 Spike-03：拆解结果契约

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| PROP-3I01 | 输入 | 固定 JSON 夹具表达 Idea → Architecture → Flow → Task，各阶段对象带稳定 ID 和显式引用关系。 | `openspec/changes/spike-03-decomposer-contract/proposal.md:7-11`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:9-17` | 提案假设 |
| PROP-3I02 | 输入 | 分开记录已确认决定、待复核假设/问题及其状态，保留原始意图和未决假设。 | `openspec/changes/spike-03-decomposer-contract/design.md:7-11,19-24`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:19-27` | 提案假设 |
| PROP-3I03 | 输入 | 任务可声明依赖、可选技能/平台字符串 ID，以及至少一项可观察的验收断言。 | `openspec/changes/spike-03-decomposer-contract/design.md:19-24`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:29-36` | 提案假设 |
| PROP-3I04 | 输入 | 缺字段、缺失阶段链接、悬空依赖/引用和无验收断言等无效夹具。 | `openspec/changes/spike-03-decomposer-contract/design.md:7-11`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:9-17,29-36` | 提案假设 |
| PROP-3O01 | 输出 | JSON Schema 文档，以及标准库最小结构/引用校验的实验结果；不是生产 API。 | `openspec/changes/spike-03-decomposer-contract/design.md:13-24`；`openspec/changes/spike-03-decomposer-contract/proposal.md:23-27` | 提案假设 |
| PROP-3O02 | 输出 | 从任务沿引用识别所属流程和来源想法的追踪结果；缺失链接必须报告，不能静默推断。 | `openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:9-17` | 提案假设 |
| PROP-3O03 | 输出 | 缺字段、悬空引用、无效依赖和无验收断言的可定位诊断，包含受影响任务 ID 和原因。 | `openspec/changes/spike-03-decomposer-contract/design.md:7-11`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:29-36` | 提案假设 |
| PROP-3O04 | 输出 | 未批准假设仍保留未决状态，与已确认架构决定分离。 | `openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:19-27` | 提案假设 |
| PROP-3D01 | 标识 | 想法、架构决定、流程和任务使用稳定 ID，并以其显式引用表示阶段关系。 | `openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:9-17` | 提案假设 |
| PROP-3D02 | 标识 | 外部技能和平台只保存字符串 ID，不复制定义；任务 ID 也用于诊断定位。 | `openspec/changes/spike-03-decomposer-contract/design.md:19-24`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:29-36` | 提案假设 |

### 3.4 Spike-04：Headless 能力与多入口 Runner

| 行号 | 类别 | 候选内容 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| PROP-4I01 | 输入 | 同一份有效纯数据分别经 CLI 参数和本地 HTTP 请求提交；核心输入不依赖任一传输对象。 | `openspec/changes/spike-04-capability-runners/design.md:7-12,20-25`；`openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:9-17` | 提案假设 |
| PROP-4I02 | 输入 | 同一份无效数据分别经两个适配器提交，用于比较底层错误类别和传输失败状态。 | `openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:19-27` | 提案假设 |
| PROP-4I03 | 输入 | 本地合成数据、回环地址临时端口和测试后的服务器关闭；不访问外部网络或产生持久副作用。 | `openspec/changes/spike-04-capability-runners/proposal.md:23-27`；`openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:29-37` | 提案假设 |
| PROP-4O01 | 输出 | CLI 和 HTTP 返回等价的纯数据能力结果，并调用同一个核心函数。 | `openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:9-17` | 提案假设 |
| PROP-4O02 | 输出 | 两个入口暴露相同的稳定底层错误码/错误类别，同时保留合适的 HTTP 状态码或 CLI 退出码。 | `openspec/changes/spike-04-capability-runners/design.md:20-25`；`openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:19-27` | 提案假设 |
| PROP-4O03 | 输出 | 记录 HTTP 入口映射到未来 MCP 工具定义仍缺的内容；不输出完整 MCP 传输、会话或发现协议。 | `openspec/changes/spike-04-capability-runners/design.md:7-18,27-31`；`docs/research/spike-04-capability-runners/README.md:1-3` | 提案假设 |
| PROP-4O04 | 输出 | 可观察的测试清理结果：HTTP 服务器停止，Spike 目录外不留下进程或文件。 | `openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:29-37` | 提案假设 |
| PROP-4D01 | 标识 | 稳定错误码是跨入口对齐的候选标识；传输状态码/退出码是各入口自己的失败标识。 | `openspec/changes/spike-04-capability-runners/design.md:20-25`；`openspec/changes/spike-04-capability-runners/specs/headless-capability-runner-spike/spec.md:19-27` | 提案假设 |

## 4. 已确认的限制（不是未决假设）

这些行只记录来源明确说明的实验边界。“已有证据”指限制本身有文档和对应 toy 范围支撑，不代表缺失能力已经补齐。

| 行号 | 类别 | 限制 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| LIM-01 | 拓扑限制 | 拓扑实验只有 5 个动作、4 个样本、单线程且无持久化、真实并发、重试、优先级或权限；计数不能外推生产性能或维护成本。 | `docs/research/topology-comparison.md:203-218` | 已有证据 |
| LIM-02 | Blackboard 限制 | fire-once 把去重和终止绑定，不支持值变重算；无人订阅者/滞留状态不告警，同名订阅者去重未测。 | `docs/research/blackboard-edge-cases.md:36-57,74-81` | 已有证据 |
| LIM-03 | Skills 限制 | 选择规则是硬编码分支映射，不是自然语言规划器；选择阶段静默求交而组合阶段显式报错，成本模型只计声明数量。 | `docs/research/skills-topology.md:89-97`；`docs/research/skills-edge-cases.md:41-57,94-103` | 已有证据 |
| LIM-04 | 壳子限制 | 壳子探针只有纯 Mock 适配；对话历史、IDE 增量同步/精确位置、认证、流式、取消、异步和多文档均未建模。 | `docs/research/shell-adapters.md:95-104` | 已有证据 |
| LIM-05 | 数据流限制 | 数据流实验只有 3 事实、3 标记、1 变更、1 冲突，无 I/O 或持久化；显式编辑和维护计数不能外推真实工时。 | `docs/research/dataflow-paradigms.md:225-235` | 已有证据 |
| LIM-06 | 漂移探针限制 | 只检查已登记关联，不解析或运行真实代码；未登记依赖及代码行为一致性不可见。 | `docs/research/dataflow-paradigms.md:162-188` | 已有证据 |
| LIM-07 | Markdown 限制 | 只解析窄 `key="value"` 子集；两层一致性探针只覆盖需求 id，不能发现标题、描述、验收等散文语义漂移。 | `docs/research/dataflow-paradigms-markdown-hybrid-edges.md:70-80`；`docs/research/dataflow-paradigms.md:237-248` | 已有证据 |
| LIM-08 | 对话流限制 | 事件由结构化 Mock 显式提供，真实对话抽取质量被排除；无界增长虽受去重键抑制，但真实存储成本未测。 | `docs/research/dataflow-paradigms.md:232-248`；`docs/research/dataflow-paradigms-conversation-log-edges.md:70-81` | 已有证据 |
| LIM-09 | UX 限制 | 本轮只是文本/JSON 脚本，不是真实 UI，没有真人、真实 IDE 监听或 watcher，也没有耗时、误报、漏报、任务完成率等指标。 | `docs/research/ux-form-factors.md:3-13` | 已有证据 |
| LIM-10 | UX 对照限制 | 四形态默认路径不是相同完成状态，不能按步数、事件数或结束状态排名，也不能据此选择、合并或排除产品形态。 | `docs/research/ux-form-factors.md:12-13,98-100` | 已有证据 |
| LIM-11 | 索引样本限制 | 三情境共享同一种子和名称/范围序列，不是真实团队或对日流程；构造的重名率、查询分布和 4–32 规模不可统计外推。 | `docs/research/minimal-unit-study.md:52-54,249-260` | 已有证据 |
| LIM-12 | 索引指标限制 | 精确命中不等于正确命中，候选扫描不是性能测试；语义路径“旧路径未解析=0”仍可能掩盖旧引用错指。 | `docs/research/minimal-unit-study.md:178-197,231-241,249-260` | 已有证据 |
| LIM-13 | 失败探针限制 | 八类案例非穷尽，探针只看显式 Mock 字段，不能验证字段来源、动态关系、真实模型行为或证据伪造，也不会自动实施缓解项。 | `docs/research/failure-modes-mitigation.md:3-14,294-298` | 已有证据 |

## 5. 未验证假设与证据缺口

### 5.1 Phase-0 来源明确留下的未决项

| 行号 | 类别 | 未决假设或问题 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OPEN-P001 | 未决假设 | 硬编码的 Skills 分支选择能否升级为可解释的需求驱动规划，且不显著增加复杂度。 | `docs/research/topology-comparison.md:212-228` | 待验证 |
| OPEN-P002 | 未决假设 | 同名动作/订阅者、真实并发、重试、多可行执行顺序和更大目录规模下的语义仍未验证。 | `docs/research/skills-topology.md:89-97`；`docs/research/blackboard-edge-cases.md:74-81`；`docs/research/topology-comparison.md:220-228` | 待验证 |
| OPEN-P003 | 未决假设 | Skills 失败分支不产出 `summary`/`tests` 应被视为有意选择还是需要统一的缺陷，尚无产品语义决定。 | `docs/research/topology-comparison.md:220-230` | 待验证 |
| OPEN-P004 | 未决假设 | 四种真实壳子中的接入成本是否仍与内部拓扑无关，以及会话生命周期、IDE 增量同步和精确位置如何处理。 | `docs/research/topology-comparison.md:215-228`；`docs/research/shell-adapters.md:95-104` | 待验证 |
| OPEN-P005 | 未决假设 | 三种事实源与统一数据模型/目录规范的关系未评估，当前没有选择默认事实源。 | `docs/research/dataflow-paradigms.md:207-223,237-251` | 待验证 |
| OPEN-P006 | 未决假设 | 真实项目规模是否会改变维护操作对照，JSON 自动 `synced→stale` 是否因误判增加回滚成本。 | `docs/research/dataflow-paradigms.md:237-248` | 待验证 |
| OPEN-P007 | 未决假设 | 真实 Markdown 解析噪声、真实对话到事件的漏记/错记，以及未登记依赖由谁保证和补登。 | `docs/research/dataflow-paradigms.md:237-248` | 待验证 |
| OPEN-P008 | 未决假设 | 功能切片、状态机节点、技能 ID、接口契约中是否有任何一个应成为全局最小工作单元，当前没有证据裁决。 | `docs/research/minimal-unit-study.md:56-65,262-269` | 待验证 |
| OPEN-P009 | 未决假设 | 语义路径的解析/转义/持久化、范围迁移、批量改名和旧引用错指修复尚无契约。 | `docs/research/minimal-unit-study.md:80-88,231-235,249-260` | 待验证 |
| OPEN-P010 | 未决假设 | 不透明 ID 的生成治理、12 位摘要碰撞、对象拆分/合并、跨系统导入和旧别名维护尚未验证。 | `docs/research/minimal-unit-study.md:89-96,237-260` | 待验证 |
| OPEN-P011 | 未决假设 | 真实查询、权限/范围过滤、跨语种检索，以及追加-only 序号、UUID、内容寻址等替代策略尚未比较。 | `docs/research/minimal-unit-study.md:243-260` | 待验证 |
| OPEN-P012 | 未决假设 | 四类 UX 与人群/情境的匹配均是待真人验证假设，不是用户分类结论。 | `docs/research/ux-form-factors.md:24-33` | 待验证 |
| OPEN-P013 | 未决假设 | 等价任务下的理解、回退、可访问性、自由输入、图规模、提醒打扰/漏看、信任及形态切换需求仍需真人证据。 | `docs/research/ux-form-factors.md:73-96` | 待验证 |
| OPEN-P014 | 未决假设 | 八类失败规则的误报/漏检、隐式语义、字段可信度、真实授权和残余风险需受控输入与人工复核，不能以 `no_signal` 放行。 | `docs/research/failure-modes-mitigation.md:9-14,294-298` | 待验证 |
| OPEN-P015 | 未决假设 | 各失败模式的人类决策点——任务合并、权威上下文/规格、拆环、确认权限、补丁合并、证据例外和完成批准——均未由探针决定。 | `docs/research/failure-modes-mitigation.md:42-49,77-84,111-118,145-152,180-187,215-222,250-257,285-292` | 待验证 |

### 5.2 四个工程 Spike 的未决假设

| 行号 | 类别 | 未决假设或问题 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OPEN-S101 | 未决假设 | Spike-01 未选择 YAML、其他 DSL 或图数据库；业务切片与操作节点的粒度仍未确定。 | `openspec/changes/spike-01-yaml-projector/design.md:14-18,27-31` | 待验证 |
| OPEN-S102 | 未决假设 | Spike-01 的版本迁移、多人编辑、局部覆盖、显式/推导影响关系及 50 行阈值是否合适仍需验证。 | `openspec/changes/spike-01-yaml-projector/design.md:20-31` | 待验证 |
| OPEN-S201 | 未决假设 | Spike-02 不能仅凭字符串验证语义名称；相同名称在不同父目录是否合法及全局唯一检查的误报边界需人工规则。 | `openspec/changes/spike-02-path-linter/design.md:26-30`；`openspec/changes/spike-02-path-linter/specs/semantic-path-linter-spike/spec.md:28-36` | 待验证 |
| OPEN-S202 | 未决假设 | Spike-02 的自然语言选择、路径长度阈值、大小写、Unicode 规范化和平台差异均未冻结为规则。 | `openspec/changes/spike-02-path-linter/proposal.md:23-27`；`openspec/changes/spike-02-path-linter/design.md:13-17,24-30` | 待验证 |
| OPEN-S301 | 未决假设 | Spike-03 的技能 ID、平台列表和断言格式尚不稳定，断言执行语义与责任主体仍待产品讨论。 | `openspec/changes/spike-03-decomposer-contract/design.md:13-17,26-30` | 待验证 |
| OPEN-S302 | 未决假设 | Spike-03 单 JSON 是否适合大型项目增量变更、字段是否造成表单负担，以及最小契约能否保留原始意图均未验证。 | `openspec/changes/spike-03-decomposer-contract/design.md:7-11,26-30` | 待验证 |
| OPEN-S401 | 未决假设 | Spike-04 本地 HTTP 调用不能代表 MCP 工具发现和生命周期；未来 MCP 工具名称/标识及定义映射尚未给出。 | `openspec/changes/spike-04-capability-runners/design.md:7-18,27-31` | 待验证 |
| OPEN-S402 | 未决假设 | Spike-04 对含文件系统状态能力的适用性、纯函数边界是否足够，以及可复用单元大小仍待验证。 | `openspec/changes/spike-04-capability-runners/design.md:27-31` | 待验证 |

### 5.3 跨材料不能直接当成共同契约的标识与语义

以下只记录任务 1.1 可见的命名/证据缺口，不提出集成关系或选择架构。

| 行号 | 类别 | 未决假设或冲突 | 来源 | 状态 |
| --- | --- | --- | --- | --- |
| OPEN-X01 | 标识冲突 | `REQ-001` 在拓扑研究中是“代码片段理解与测试建议”，在数据流研究中却是“事实来源可追溯”；同名不能视为同一需求。 | `docs/research/topology-comparison.md:27-32`；`docs/research/dataflow-paradigms.md:48-55` | 待验证 |
| OPEN-X02 | 标识冲突 | `fixture-2026.12.02` 分别标注 topology-lab 与 dataflow-sandbox 的不同夹具；相同版本字符串不证明共享事实源或命名空间。 | `docs/research/topology-comparison.md:25-34`；`docs/research/dataflow-paradigms.md:44-64` | 待验证 |
| OPEN-X03 | 标识映射 | Phase-0 的 `skill-id` 候选、Spike-02 的 `SK-XX` 样例和 Spike-03 的外部技能字符串 ID 没有已验证的格式或身份映射。 | `docs/research/minimal-unit-study.md:56-65`；`openspec/changes/spike-02-path-linter/design.md:19-24`；`openspec/changes/spike-03-decomposer-contract/design.md:19-24` | 待验证 |
| OPEN-X04 | 标识映射 | Phase-0 的 `{scope}/{display_name}` 语义路径与 Spike-02 的作用域检查没有共同解析、转义、归一化或改名协议。 | `docs/research/minimal-unit-study.md:80-88`；`openspec/changes/spike-02-path-linter/design.md:19-30` | 待验证 |
| OPEN-X05 | 标识映射 | Phase-0 的顺序号/语义路径/12 位摘要与 Spike-01、Spike-03 的“稳定 ID”没有共同生成、持久化、拆分/合并或迁移规则。 | `docs/research/minimal-unit-study.md:67-96,249-260`；`openspec/changes/spike-01-yaml-projector/design.md:20-24`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:9-17` | 待验证 |
| OPEN-X06 | 状态语义 | Phase-0 的 `needs_confirmation`、`confirmed=false`、`status=open`/`status=decision` 与 Spike-03 的“已决策/待确认”表示尚无共同状态枚举或授权语义。 | `docs/research/dataflow-paradigms.md:58-64`；`docs/research/failure-modes-mitigation.md:154-187`；`openspec/changes/spike-03-decomposer-contract/design.md:19-24` | 待验证 |
| OPEN-X07 | 验收语义 | 数据流的 `acceptance_criteria`、失败探针的 `covered`/证据列表与 Spike-03 的“可观察验收断言”没有共同字段、执行或证据契约。 | `docs/research/dataflow-paradigms.md:51-60`；`docs/research/failure-modes-mitigation.md:259-292`；`openspec/changes/spike-03-decomposer-contract/specs/decomposer-contract-spike/spec.md:29-36` | 待验证 |
| OPEN-X08 | 错误语义 | Phase-0 的 `error`、`failures`、`missing_relations` 和 `insufficient_information` 与 Spike-01/03 诊断、Spike-04 稳定错误码之间没有共同错误分类或映射。 | `docs/research/topology-comparison.md:177-184`；`docs/research/dataflow-paradigms.md:153-160`；`docs/research/failure-modes-mitigation.md:9-14`；`openspec/changes/spike-04-capability-runners/design.md:20-25` | 待验证 |
| OPEN-X09 | 工作单元映射 | Phase-0 的四类最小单元候选与 Spike-03 的 Idea/Architecture/Flow/Task 阶段对象没有已验证的一对一或包含关系。 | `docs/research/minimal-unit-study.md:56-65,262-269`；`openspec/changes/spike-03-decomposer-contract/proposal.md:7-11` | 待验证 |

## 6. 本次结论边界

- 本文件是来源清单，不是集成测试证据、候选依赖图、耦合方案比较或已批准的 Specry 架构。
- Phase-0 的观察仅对各自公开的合成夹具和 toy 规则负责；本次任务未要求重放其测试，因此没有新增测试通过声明。
- 四个工程 Spike 的输入、输出和标识均保留为提案假设；在其实现和研究结果可审查前，不把任何 `MUST` 改述为实际行为。
- 限制与未决假设分列；后续即使补齐字段，也仍需验证字段来源、真实语义、证据充分性和人工批准边界。
