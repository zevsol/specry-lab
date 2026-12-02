# 对话流方案事件边界验证与回溯步骤对照

> 子任务 4.2（`explore-02-dataflow-paradigms`）：扩展
> `spikes/dataflow-sandbox/conversation_log.py` 与
> `spikes/dataflow-sandbox/tests/test_conversation_edges.py`，覆盖重复/乱序事件、修正、
> 待确认冲突，并对照 json / markdown 两方案的回溯步骤。
> 本文件只覆盖对话流方案，是 `dataflow-paradigms-json-graph-edges.md` 与
> `dataflow-paradigms-markdown-hybrid-edges.md` 的对照篇，不构成对三种方案的最终结论。

## 方案差异：事件流 + 按需重放，不自动传播

对话流方案的事实源是**一条按到达顺序追加的有序事件流**，当前状态在需要时由事件流
**按需重放重建**，不在事件之外另存可被悄悄篡改的事实表。与另外两种方案相比：

- JSON 方案在 `apply_change` 中**自动传播**（`synced -> stale`），轨迹以 `propagated`
  列出，消漂移只需一步。
- Markdown 方案**不自动传播**，轨迹以 `manual_edits_required` 列出待人工改状态的标记，
  消漂移需两步（`apply_change` + `update_marker_status`）。
- 对话流方案同样**不自动传播**，轨迹以 `manual_edits_required` 列出，消漂移需两步
  （`apply_change` + `record_marker_status`）；差异在于它**保留完整事件轨迹**，任何
  一步（变更、字段修正、标记修正）都可从事件流回溯重放重建。

## 计数口径：`explicit_edit_count`

与 Markdown 方案同构，对话流的 `apply_change` 轨迹暴露：

```text
explicit_edit_count = len(manual_edits_required) + len(missing_relations)
```

对照 JSON 的 `len(propagated) + len(missing_relations)`：

- `manual_edits_required`（对话流 / markdown）↔ `propagated`（json）：本次变更后仍需
  人工处理的同步标记，各计 1。
- `missing_relations`：引用但重建状态中不存在的需求/标记 id（含悬空修正的目标），各计 1。
- 事实字段本身由本次变更直接写入，**不重复计入**。

同一变更在三种方案中 `explicit_edit_count` 相等（本例 `CHG-001` 均为 1），但消漂移的
**步骤数不同**：JSON 一步到位，Markdown 与对话流需两步——这是「是否自动传播」的机制
选择，不代表哪种更正确。

该口径只统计本实验中的显式修改步骤，**不外推生产工时**；样例规模与实体命名均是可替换
假设（见 `fixture.py`）。

## 新增能力：乱序修正挂起与悬空修正

对话流按到达顺序记录，修正事件（`fact_correct` / `marker_correct`）可能先于其目标
事实/标记到达。`replay` 对此不再静默丢弃，而是：

- **挂起后应用**：目标尚未出现时，把修正按到达顺序挂起，待 `fact_add` / `marker_add`
  出现后立即应用；多次乱序修正按到达顺序最后一次写入胜出。
- **悬空修正显式暴露**：目标始终未出现的修正记入 `replay` 返回的
  `dangling_corrections`，并由 `inspect_state` 折叠进 `missing_relations`，不静默丢弃。
- 变更（`change`）事件本身按 id 存表、与到达顺序无关，先于 `fact_add` 到达仍可被
  `inspect_state` 正确关联，不会误报为缺失。

此外新增 `record_conflict`：以 `needs_confirmation` 追加一条待确认冲突（按 id 去重），
不改变任何事实或标记状态。

## 验证结果（`test_conversation_edges.py`，26 例全通过）

| 行为 | 观察结论 |
| --- | --- |
| 重复事件 | 同一 `apply_change` 只保留一条 `change` 与一条 `fact_correct`（按 `change_id` 去重）、序列化字节不变；重复 `fact_add` / `marker_add` 按 id 覆盖、最后写入胜出；重复 `record_conflict` / `record_marker_status` 各只保留一条事件。 |
| 乱序事件 | 修正先于目标到达时挂起、待目标出现后应用（`fact_correct` 与 `marker_correct` 均覆盖）；多次乱序修正最后到达者胜出；变更事件先于 `fact_add` 到达不会被误报为缺失；目标始终未出现的修正以 `dangling_corrections` 暴露并进入 `missing_relations`。 |
| 修正 | 同一 `change_id` 的 `fact_correct` 原地替换（`new_value` 最后写入胜出）；同一 marker id 的 `marker_correct` 原地替换；验收标准按分号拆分；`record_marker_status` 追加修正事件后可消除漂移。 |
| 待确认冲突 | fixture 冲突以 `needs_confirmation` 呈现；`record_conflict` 追加新冲突并呈现，缺省 resolution 为 `needs_confirmation`；记录冲突不改动事实或标记状态；重复重放不把冲突静默改掉。 |
| 对照 json / markdown 回溯步骤 | 同一变更三方案 `explicit_edit_count` 相等（=1）；JSON 自动把 `IMPL-002` 置 `stale`、Markdown 与对话流保持 `synced`；JSON 一步消漂移、Markdown 与对话流两步；对话流事件轨迹完整保留 `change` / `fact_correct` / `marker_correct`，可重放重建出与对象图谱一致的最终状态。 |

## 不确定性 / 边界

- 乱序修正的「挂起后应用」依赖**按 id 对账**：若同一 id 的事实被重复 `fact_add` 重新
  引入，此前已应用的修正会被该次 `fact_add` 覆盖，这符合「按 id 最后写入胜出」的约定，
  但不代表真实对话中「重说一遍」的语义。
- 悬空修正只表示「目标从未出现在事件流中」，与未登记在 `related_marker_ids` 的依赖一
  样，都属于**已记录关系内的可见性**；真实仓库中未被对话显式提及的依赖对本方案不可见。
- `record_conflict` 只追加待确认记录、不解析冲突本身，也不自动改 `resolution`——这保留
  了「不默默覆盖不同来源信息」的取舍，但把消解冲突的成本完整留给人工。
- 事件流重放重建的「步骤数」= 追加事件数 + 人工追加修正事件数，只表示本实验中的显式
  修改步骤，不外推生产工时；事件流的无界增长已由去重键抑制，但未测量真实规模下的存储
  成本（本实验不测量生产规模性能）。
