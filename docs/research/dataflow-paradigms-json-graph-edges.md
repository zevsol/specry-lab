# JSON 图谱关系边验证与显式编辑计数口径

> 子任务 2.2（`explore-02-dataflow-paradigms`）：扩展 `spikes/dataflow-sandbox/json_graph.py`
> 与 `spikes/dataflow-sandbox/tests/test_json_graph_edges.py`，验证事实修改后的关系传播、
> 重复更新幂等、未知引用错误，并记录需要显式编辑的对象数。
> 本文件只覆盖 JSON 图谱方案的关系边行为，不构成对三种方案的横向结论。

## 计数口径：`explicit_edit_count`

`JsonGraph.apply_change` 的轨迹新增 `explicit_edit_count`，表示**本次变更后仍需人工
显式编辑/确认的对象数**，定义为：

```text
explicit_edit_count = len(propagated) + len(missing_relations)
```

- `propagated`：本次变更把仍为 `synced` 的实现标记自动置为 `stale` 的标记，每一个都
  需要人工修改实现以重新同步，各计 1。
- `missing_relations`：引用但图谱中不存在的需求或标记 id（未知引用），需要人工补全或
  确认，各计 1。
- 事实字段本身由 `apply_change` 直接写入，是本次变更的动作，**不重复计入**。

该口径只统计本实验中的显式修改步骤，**不外推生产工时**；样例规模与实体命名均是可
替换假设（见 `fixture.py`）。

## 验证结果（`test_json_graph_edges.py`，21 例全通过）

| 行为 | 观察结论 |
| --- | --- |
| 事实修改后的关系传播 | 修改写入需求事实后，自动建立 `modifies`（change→requirement）与 `affects`（change→marker）显式边；仅 `related_marker_ids` 内的同步标记被置为 `stale`，未关联标记不受影响；重复应用已记录的 CHG-001 不重复加边。 |
| 重复更新幂等 | 同一事件应用两次：关系边不重复、变更节点仍为 1 个、第二次不再重复传播（`propagated=[]`）、验收标准拆分不重复。 |
| 未知引用错误 | 需求或标记 id 不存在时记入 `missing_relations`，不崩溃、不静默跳过；未知需求不建立 `modifies` 边；悬空的 `affects` 边由 `inspect_state` 显式暴露。 |
| 显式编辑对象数 | 单个同步标记=1，两个同步标记=2，已知+未知标记=2，未知需求=1，无相关标记=0，幂等重放=0。 |

## 不确定性 / 边界

- `explicit_edit_count` 只覆盖**已登记关系**中的显式步骤；未登记在 `related_marker_ids`
  的依赖对本方案不可见，无法被该计数捕获。
- 悬空的 `affects` 边（指向未知标记）仍会被记录并在 `inspect_state` 暴露，这属于
  “不静默跳过”的刻意取舍，不代表真实仓库一致性判断。
- 冲突记录（`conflict` 节点，`needs_confirmation`）由 `inspect_state` 呈现，不并入单次
  变更的 `explicit_edit_count`。
