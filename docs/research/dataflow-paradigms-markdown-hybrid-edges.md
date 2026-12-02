# Markdown 混合方案关系边验证与显式编辑计数口径

> 子任务 3.2（`explore-02-dataflow-paradigms`）：扩展
> `spikes/dataflow-sandbox/markdown_hybrid.py` 与
> `spikes/dataflow-sandbox/tests/test_markdown_edges.py`，覆盖缺失标记、重复引用、手工
> 文本与结构化标记冲突，并对照 JSON 方案的显式更新步骤。
> 本文件只覆盖 Markdown 混合方案，是 `dataflow-paradigms-json-graph-edges.md` 的对照篇，
> 不构成对三种方案的最终结论。

## 方案差异：不自动传播

`markdown_hybrid.py` 与 `json_graph.py` 的关键差异在传播机制：

- JSON 方案在 `apply_change` 中**自动传播**：把受变更影响且仍为 `synced` 的标记自动置
  为 `stale`，轨迹以 `propagated` 列出。
- Markdown 方案**不自动传播**：散文/元数据中的标记状态原样保留，轨迹以
  `manual_edits_required` 列出「本次变更后仍需人工改状态的同步标记」，人必须显式调用
  `update_marker_status` 才能消除漂移。

因此 markdown 方案一次变更要落到状态上需要两步（`apply_change` + `update_marker_status`），
JSON 方案只需一步。这正是本实验要对照的「显式更新步骤」差异。

## 计数口径：`explicit_edit_count`

与 JSON 方案同构，Markdown 的 `apply_change` 轨迹同样暴露 `explicit_edit_count`：

```text
explicit_edit_count = len(manual_edits_required) + len(missing_relations)
```

对照 JSON 的 `len(propagated) + len(missing_relations)`：

- `manual_edits_required`（markdown）↔ `propagated`（json）：本次变更后仍需人工处理的
  同步标记，各计 1。
- `missing_relations`：引用但文档/图谱中不存在的需求或标记 id，各计 1。
- 事实字段本身由本次变更直接写入，**不重复计入**。

两种方案在「已知 + 未知引用」的计数上一致（例如一个同步标记 + 一个未知标记都计 2），
但**重放语义不同**：JSON 自动传播后第二次重放 `explicit_edit_count` 退化为 0；Markdown
不自动传播，待人工编辑保持为 1，直到人真正改掉标记状态（见下文验证结果）。

该口径只统计本实验中的显式修改步骤，**不外推生产工时**；样例规模与实体命名均是可替换
假设（见 `fixture.py`）。

## 新增探针：`text_marker_conflicts`

Markdown 方案的独有风险是「手工文本」与「结构化标记」两层可能脱节。本实验的窄子集里，
唯一同时出现在两层的事实是需求 id：`requirement` 注释的 `id="..."`（结构化层）与标题行
`## <id> <title>`（手工文本层）。

`inspect_state` 新增 `text_marker_conflicts` 字段，检测标题第一个 token 与注释 id 不一致
的记录：

```python
{"requirement_id": "REQ-001", "heading_id": "REQ-002"}
```

该探针只**呈现**不一致、不默默覆盖任何一层：结构化 id 保持注释值，散文标题保留未同步的
文本。人在散文层直接改标题（id 不变）不会触发冲突，这与「人可直接编辑散文」的设定一致。

## 验证结果（`test_markdown_edges.py`，21 例全通过）

| 行为 | 观察结论 |
| --- | --- |
| 缺失标记 / 未知引用 | 引用不存在的标记时记入 `missing_relations`（事实仍写入、不崩溃）；需求缺失时先报需求本身、不进入标记校验（fail-fast，与 json 一致）；悬空引用由 `inspect_state` 显式暴露；无标记的需求在状态视图投影为空列表。 |
| 重复引用幂等 | 同一标记在 `related_marker_ids` 中重复出现只计一次（同步标记与缺失标记均去重）；重复应用同一事件不重复追加变更注释、文档字节不变。 |
| 手工文本与结构化标记冲突 | 渲染出的基线无冲突；标题 id 与注释 id 不一致、或标题丢失 id 前缀时由 `text_marker_conflicts` 暴露；仅改标题文本（id 不变）不算冲突；冲突不被默默覆盖。 |
| 对照 JSON 的显式更新步骤 | 同一变更两方案 `explicit_edit_count` 相等（口径一致）；JSON 自动把 `IMPL-002` 置 `stale`，Markdown 保持 `synced`；Markdown 需额外 `update_marker_status` 才能消除漂移；已知+未知标记计数两方案一致（=2）；重放时 JSON 退化为 0、Markdown 保持 1。 |

## 不确定性 / 边界

- `text_marker_conflicts` 只覆盖**窄子集中同时出现在两层的 id**；标题、描述、验收标准等
  散文内容没有结构化副本，因而**无法被该探针发现**其在两层之间的一致性问题——这低估了
  真实 Markdown 的解析/一致性风险（本实验不引入通用 Markdown 解析器）。
- `explicit_edit_count` 只覆盖**已登记关系**中的显式步骤；未登记在 `related_marker_ids`
  的依赖对本方案不可见，无法被该计数捕获。
- 重放语义差异（JSON 退化为 0、Markdown 保持 1）来自「是否自动传播」的机制选择，不代表
  哪种更正确：Markdown 的 1 反映「待人工编辑尚未完成」这一事实仍真实存在。
- 缺失需求时 fail-fast（只报需求、不校验标记）是与 JSON 对齐的刻意取舍，不代表真实仓库
  一致性判断；`inspect_state` 会在后续把悬空标记引用再次暴露。
