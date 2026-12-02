# 数据流事实源形态对照：JSON 图谱 / Markdown 混合 / 对话流增量（toy 实验报告）

> 本文是 `spikes/dataflow-sandbox/` toy prototype 的汇总研究报告，只记录可复核的本地
> 观察，**不构成架构决定，也不选择默认事实源**。文中出现的事实源形态、元数据字段、
> 状态词汇与目录结构全部是**可替换假设**，仅用于让三种方案拥有相同输入输出以便对照，
> 不代表 Specry 已确认的事实源、文档清单或生产目录规范。
>
> 可复核方式：`python -m unittest discover -s spikes/dataflow-sandbox/tests -v`（本报告
> 撰写时 251 项测试全部通过）；在 `spikes/dataflow-sandbox/` 目录内运行 `python cli.py`
> 可并列输出三种方案的归一化结果（`--format json` 输出固定顺序的 JSON）。

## 标注约定

- **【证据】**：由 `spikes/dataflow-sandbox/` 代码与单测直接固化，可用上述命令复核。
- **【推断】**：由 toy 观察外推，未经更大样例或真实仓库验证。
- **【未决】**：当前原型未覆盖，需后续补证。

## 问题 / 假设与输入

### 要回答的问题

Specry 的事实源数量、格式及人与 AI 之间的数据流尚未确定，提前选定文档或数据库形态会
把想法锁进未经验证的维护负担。本实验用同一份 Mock 需求与一次变更事件对照三种事实源
路径，逐项回答五个问题，但**不**把任何一条路径提前定为默认：

1. **事实写入/修改成本**：一次变更需要的人工编辑或确认步骤数是多少？
2. **视图派生方式**：当前状态视图是自动投影、人工重复维护，还是事件重放重建？
3. **变更影响传播**：修改一条事实后，如何找到受影响的实现标记？
4. **漂移可见性**：哪些不一致能被显式关联发现，哪些仍然不可见？
5. **维护啰嗦度**：阅读/编辑成本与失败情形的处理方式各自如何？

### 三种待比较假设

- **JSON 图谱**（`json_graph.py`）：用内存 JSON 对象（`nodes` + `relations`）保存事实与
  显式关系，再由事实自动投影出只读视图；修改通过对象更新**自动传播**到受影响标记。
- **Markdown 混合**（`markdown_hybrid.py`）：用普通文本段落表达事实、用局部结构化元数据
  （HTML 注释 `<!-- specry:... -->`）表达可提取的关系与状态，人可直接编辑散文；**不自动
  传播**，需人工改标记状态。
- **对话流增量**（`conversation_log.py`）：事实源是一条**有序事件流**，当前状态在需要时
  **按需重放重建**，不在事件之外另存事实表；**不自动传播**，需人工追加修正事件。

三者消费完全相同的事实与变更事件，只在事实源形态与传播机制上不同【证据】。

## 共同样例

### 基线内容

共同 Mock 输入来自 `spikes/dataflow-sandbox/fixture.py`，版本标签
`fixture-2026.12.02`，包含【证据：`fixture.py`、`test_fixture.py`】：

- **3 条需求事实**：`REQ-001`（事实来源可追溯）、`REQ-002`（事实源可重复序列化）、
  `REQ-003`（变更影响传播），各带验收标准列表。
- **3 条实现标记**：`IMPL-001`（→`REQ-001`，`synced`）、`IMPL-002`（→`REQ-002`，
  `synced`，但注释注明已被 `CHG-001` 修改验收标准、实际已过期——**刻意不一致项**）、
  `IMPL-003`（→`REQ-003`，`missing`）。
- **1 项修改事件**：`CHG-001` 修改 `REQ-002` 的 `acceptance_criteria`，并显式携带
  `related_marker_ids=("IMPL-002",)`。
- **1 条冲突记录**：`CONFLICT-001` 描述「实现标记 IMPL-002 仍为 synced，但修改事件
  CHG-001 显示 REQ-002 验收标准已修改，标记与事实脱节」，`resolution` 固定为
  `needs_confirmation`。

状态词汇只有 `synced` / `stale` / `missing`，冲突取值只有 `needs_confirmation`；这些
都是本实验的**可替换假设**，不是生产状态机。样例只用于确保相同输入，禁止从样例规模
推导现实项目实体数量【证据：`fixture.py` 模块注释】。

### 人工操作计数口径

三种方案的 `apply_change` 轨迹都报告 `explicit_edit_count`，表示**本次变更后仍需人工
显式编辑/确认的对象数**，统一口径为【证据：`runner.py`、各 `*_edges.py` 测试】：

```text
explicit_edit_count = (propagated 或 manual_edits_required 的对象数) + len(missing_relations)
```

- JSON 方案把仍为 `synced` 却受影响的标记自动置为 `stale`，计入 `propagated`；
  Markdown / 对话流不自动传播，把同样的标记计入 `manual_edits_required`。二者每项各
  计 1，语义一致。
- `missing_relations`：引用但事实源中不存在的需求/标记 id（未知引用），每项计 1。
- 事实字段本身由本次变更直接写入，是变更动作本身，**不重复计入**。

此外 `runner.py` 另计 `maintenance_action_count`——为消除漂移而**额外**执行的人工维护
动作数。两种计数都只表示本实验中的显式修改步骤，**不外推生产工时**。

## 方案对照

### 三种事实源的机制差异

| 维度 | JSON 图谱 | Markdown 混合 | 对话流增量 |
| --- | --- | --- | --- |
| 事实形态 | 内存 `nodes` + `relations` | 散文 + `<!-- specry:... -->` 注释元数据 | 有序事件流（`fact_add`/`marker_add`/`change`/`conflict` 等） |
| 当前状态 | 一份可变对象 | 一份可解析文档 | 无事实表，按需重放重建 |
| 视图派生 | 自动投影（`state_view`） | 解析文档后投影 | 重放事件后投影 |
| 重复写入 | 按 id 去重，关系不重复加边 | 按 id 去重更新 | 按事件键去重（重复事件不无限增长） |
| 冲突处理 | `conflict` 节点保留，`needs_confirmation` | 注释元数据保留，`needs_confirmation` | `conflict` 事件保留，`needs_confirmation` |
| 额外探针 | 无 | `text_marker_conflicts`（标题 id 与注释 id 不一致） | `dangling_corrections`（目标始终未出现的修正事件） |

三者都不访问网络、不调用 LLM 或付费 API；序列化固定键顺序，重复序列化得到相同字节
【证据：各模块 docstring 与 `test_*` 的确定性用例】。

### 变更传播

`runner.py` 对同一份 fixture 与同一条 `CHG-001` 并列运行三种方案，实测结果【证据：
`python cli.py` 输出、`test_comparison.py`】：

| 字段 | JSON 图谱 | Markdown 混合 | 对话流增量 |
| --- | --- | --- | --- |
| 传播方式 | `automatic` | `manual` | `manual` |
| 受影响同步标记 | 自动置 `stale`（`IMPL-002`） | 报告 `manual_edits_required`（`IMPL-002`） | 报告 `manual_edits_required`（`IMPL-002`） |
| `explicit_edit_count` | 1 | 1 | 1 |
| `maintenance_action_count` | 0 | 1 | 1 |

关键差异：JSON 在 `apply_change` 内就把「仍 synced 却被 affects」的 `IMPL-002` 自动置为
`stale`；Markdown 与对话流**不自动传播**，只把 `IMPL-002` 报告为待人工编辑，由人通过
`update_marker_status` / `record_marker_status` 消除漂移【证据：三个 `apply_change` 的
docstring 与轨迹字段】。

### 维护啰嗦度

- **JSON**：单份对象，事实与关系集中，视图是只读投影；缺点是事实源面向机器，人直接
  阅读/编辑自然语言事实不如 Markdown 直观【推断】。自动传播让「改事实→标记过期」一步
  完成，本次变更后无需额外状态维护（`maintenance_action_count=0`），但被置 `stale` 的
  标记仍需人去改真实实现并重新同步——这步不在事实源探针范围内【证据/未决】。
- **Markdown**：散文人可直接读/改，但同一事实同时存在于**散文标题**与**注释元数据**
  两层，两层会各自漂移（`inspect_state` 用 `text_marker_conflicts` 显式呈现、不覆盖任何
  一层）。每次变更后需额外一次 `update_marker_status`，维护更啰嗦【证据】。
- **对话流**：事实源是追加式事件流，读当前状态必须重放；编辑＝追加新事件，历史完整但
  阅读啰嗦度最高。修正事件可能先于目标到达，重放时挂起、目标始终未出现则记入
  `dangling_corrections`，不静默丢弃【证据：`conversation_log.py`、`test_conversation_edges.py`】。

三者遇到冲突都不默默覆盖不同来源的信息，统一以 `needs_confirmation` 呈现，交由人工
判断【证据：`fixture.RESOLUTION_NEEDS_CONFIRMATION`】。

## 维护步骤

### 消除漂移所需的额外动作

以共同 `CHG-001`（修改 `REQ-002` 验收标准、关联 `IMPL-002`）为例，三种方案在
`apply_change` 之后各自还需要的人工维护步骤【证据：`runner._run_maintenance`】：

- **JSON 图谱**：`apply_change` 已自动把 `IMPL-002` 置为 `stale`，**无需额外状态维护
  动作**（`maintenance_action_count=0`）。剩余事项是人工修改真实实现后把标记重新置回
  `synced`，属于事实源之外的实现同步，探针不覆盖。
- **Markdown 混合**：需 1 次人工维护——对 `manual_edits_required` 中的 `IMPL-002` 调用
  `update_marker_status("IMPL-002", "stale")`，把文档里该标记的状态改掉。
- **对话流增量**：需 1 次人工维护——对 `IMPL-002` 调用
  `record_marker_status("IMPL-002", "stale")`，追加一条 `marker_correct` 事件；重放后
  状态视图反映为 `stale`。

维护之后三者都收敛为 `stale_markers=["IMPL-002"]`、`drifted_markers=[]`；`IMPL-003`
（`missing`）与 `CONFLICT-001`（`needs_confirmation`）在三者中均原样保留，不因本次维护
被动清除【证据：CLI 输出的「维护后漂移」三段一致】。

### 失败情形与不静默覆盖

- 引用不存在的需求/标记：三种方案都记入 `missing_relations`，**不崩溃、不静默跳过**
  【证据：各 `*_edges.py` 的未知引用用例】。
- 目标缺失时的维护动作：`update_marker_status` / `record_marker_status` 在找不到标记时
  返回 `updated=False`，不伪造成功【证据】。
- 冲突与脱节：从不自动覆盖，统一进入 `needs_confirmation` / 探针可见项，等待人工确认
  【证据】。

## 代码脱节

### 漂移探针能看到的

漂移探针（`drift_probe.py` 与三个 `inspect_state`）**只检查被登记的显式关联**——实现
标记的 `requirement_id`/`status` 与变更事件的 `related_marker_ids`——不解析、不运行真实
代码。它能发现三类问题【证据：`test_drift_probe.py`】：

- **过期（stale）**：标记状态为 `stale`。
- **缺失（missing）**：标记状态为 `missing`，或某条关联引用了输入中不存在的需求/标记 id。
- **不一致（drifted）**：标记仍为 `synced`，却被某条变更事件在 `related_marker_ids` 中
  显式登记为受影响——登记了却没同步。

此外，Markdown 方案额外暴露 `text_marker_conflicts`（散文标题 id 与注释 id 不一致），
对话流方案额外暴露 `dangling_corrections`（目标始终未出现的修正事件），这两类也是
「已记录关系/已登记事件」内的可见性【证据】。

### 漂移探针看不到的

探针的**关键边界**（由 `test_drift_probe.py` 显式证明）：当变更事件**未登记**某标记为
受影响时，即使该标记通过 `requirement_id` 指向同一需求而与本次变更间接相关，探针也
**无法推断**其脱节——它只相信变更事件里显式登记的关系【证据】。因此：

- 探针能发现的是「**已记录关系中的可见性**」；真实仓库里**未登记的依赖**仍需另行验证，
  不能由 toy 探针推断。
- 探针不运行真实代码，无法判断实现是否真的与事实一致，只能判断「登记的状态」是否与
  「登记的变更关联」矛盾。

### 三种方案的漂移可见性对照

实测维护前后的漂移可见性（`CHG-001` 场景）【证据：CLI 输出】：

| 字段 | JSON 图谱 | Markdown 混合 | 对话流增量 |
| --- | --- | --- | --- |
| 维护前 `drifted_markers` | `[]`（已自动置 stale） | `["IMPL-002"]` | `["IMPL-002"]` |
| 维护前 `stale_markers` | `["IMPL-002"]` | `[]` | `[]` |
| 维护前 `missing_markers` | `["IMPL-003"]` | `["IMPL-003"]` | `["IMPL-003"]` |
| 维护前 `conflicts` | 1 条待确认 | 1 条待确认 | 1 条待确认 |
| 维护后 | 与维护前一致 | 与维护前一致 | 与维护前一致 |

解读：同一个「标记与事实脱节」的事实，JSON 在写入时即自动消解（标记从 `synced` 变
`stale`，所以维护前 `drifted=[]` 但 `stale=["IMPL-002"]`）；Markdown 与对话流在维护前
以 `drifted=["IMPL-002"]` 显式暴露，需人工动作后才转为 `stale`。三者对「缺失标记
`IMPL-003`」与「待确认冲突 `CONFLICT-001`」的可见性完全一致【证据】。

## 评估结论

### 暂定结论（非排他、不选默认事实源）

在 toy 级别，**没有任何一种事实源是唯一正确答案，本报告不选择默认事实源**；三种方案
都能用同一份 Mock 事实与同一条变更产出语义可比的最终状态，差异集中在「传播机制」与
「漂移在哪个环节显式可见」：

- **JSON 图谱**把变更影响传播内置为对象更新，单次变更后需要的人工状态维护最少（0 次），
  代价是事实源面向机器、人直接读改自然语言事实不直观。
- **Markdown 混合**最贴近「人可直接编辑的文档」，但事实同时存在于散文与元数据两层，
  引入额外的两层漂移风险，且每次变更后需人工把受影响标记改过期。
- **对话流增量**以追加事件保留完整历史、按需重放，历史可审计性最好，但读当前状态必须
  重放、阅读成本最高，且同样需人工追加修正事件来消除漂移。

以上均为**可替换假设**下的非排他暂定结论，不构成对事实源形态、文档数量、格式或目录
结构的任何默认选择【证据：`proposal.md` / `design.md` 的 Non-Goals】。

### 生产外推限制

- 所有模块无网络、无随机、无 I/O、无持久化，样例规模极小（3 事实、3 标记、1 变更、
  1 冲突），结论只能说明「哪些情形在 toy 级别显得更简单或更难」，**禁止外推吞吐量、
  扩展性或真实维护工时**。
- `explicit_edit_count` / `maintenance_action_count` 是 toy 级计数（对象数，不是代码行数
  /工时/执行代价），只用于三方案相对对照，不外推日常工作量。
- 探针只覆盖**已登记关系**的可见性；真实仓库中未登记依赖、真实代码一致性、Markdown
  的任意解析难度均未测量，需后续补证。
- 对话流用**显式标注的结构化 Mock 事件**模拟，未接真实模型；「增量沉淀」的抽取质量在
  本实验中被刻意排除，不视为已解决。

## 未决问题

1. 样例规模是否会让「维护操作数」在真实项目中发生反转？当前 3 条事实/1 次变更无法回答，
   计数仅作相对对照【未决】。
2. Markdown 只处理实验定义的窄子集（`key="value"` 且值不含双引号），真实 Markdown 的解析
   噪声是否会显著放大两层漂移风险【未决】。
3. 对话流把「抽取质量」排除在外：真实对话到结构化事件的增量沉淀若发生漏记/错记，事件流
   的历史可审计性还剩下多少【未决】。
4. 显式关联探针无法发现未登记依赖；真实仓库里「需求→实现」的依赖登记完整度由谁保证、
   如何补登，尚未验证【未决】。
5. JSON 的自动传播（`synced→stale`）在真实仓库中是否会因误判（把实际仍同步的标记置过期）
   而增加人工回滚成本，本实验未测【未决】。
6. 三种方案各自的边缘行为（JSON 悬空 `affects` 边、Markdown 标题/注释冲突、对话流悬空
   修正）已单列于 `docs/research/dataflow-paradigms-*-edges.md`，但与统一数据模型/目录
   规范的关系尚未评估【未决】。
