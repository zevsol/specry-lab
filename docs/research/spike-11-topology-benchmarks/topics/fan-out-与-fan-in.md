# fan-out 与 fan-in 证据基线

本基线仅用于 Spike-11 的可替换 Phase-0 研究。以下内容区分仓库观察、现有限制、未知项和未验证假设，不构成已批准的 Specry 架构或生产 API。

## Evidence

### 仓库观察

| 仓库来源路径 | 可定位证据 | 观察 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:13-36` | `build_boundary_graph()` | 现有专用边界形状包含 `high_fan_in`：多个 source 全部指向一个 `join`；该生成器没有名为 `high_fan_out` 的专用分支。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:39-72` | `_adjacency()` 与 `_topological_order()` | 通用邻接表允许同一 source 追加多个 target，因此能够表达 fan-out；target 只有在前驱计数归零后才进入 ready 队列。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:84-149` | `schedule()` | FIFO 从 ready 队列头部取节点，并记录 `completion_sequence`、`steps` 和 `termination`；这是顺序完成记录，不是并发执行器。 |
| `spikes/spike-11-topology-benchmarks/tests/test_topic_01_schedule_boundaries.py:22-76` | 边界图依赖顺序断言 | 现存测试对两种 policy 断言精确完成序列，并逐边要求 source 先于 target；同时核对节点数、边数、初始 ready 数和最大入度。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_backpressure_recompute.py:31-59` | 前驱表与 `flush()` | 有静态 `value` 的节点采用该值，其他节点对其全部直接前驱的值求和；输出记录节点、值和 wave，是可观察的数值 fan-in 语义。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_failures.py:11-39` | `run_failure_scenario()` 的依赖传播 | 任一前驱最终状态不是 `succeeded` 时，当前节点以 `dependency_not_succeeded` 跳过且 attempt 为 0；这是现有 toy 的 all-required 行为。 |
| `spikes/spike-11-topology-benchmarks/tests/test_topic_01_failures.py:22-70` | 终态与依赖失败断言 | 现存测试要求每个节点恰好一个终态、重复运行报告完全相等，并验证失败节点的 dependent 以 0 次尝试被跳过。 |

### 输入契约（本主题后续最小原型的实验契约）

后续成功路径原型以 `run_fan_out_fan_in(graph)` 接收一个本地内存对象；这是由上述现有图结构和求和行为组合出的**最小实验契约**，不是仓库已有的统一 API：

```text
graph = {
  nodes: [{name: str, value?: int}, ...],
  edges: [{source: str, target: str}, ...]
}
```

- `nodes` 和 `edges` 都是有序数组；节点名唯一，每条边的两端均引用已声明节点，成功路径输入为 DAG。
- 节点声明静态 `value` 时采用该整数；未声明时，其输入为全部直接前驱的值，输出为这些值的整数和。`inputs` 的键为直接前驱节点名。
- 调度采用 FIFO：初始 ready 节点按节点声明顺序排列，新就绪节点按前驱完成及边遍历顺序入队；每个节点只完成一次，target 不早于任何直接前驱。
- 本契约只覆盖有效输入的成功路径；无效图诊断、失败传播、重试、取消、背压及资源限制由后续任务分别定义。
- 输入和计算均为本地合成数据，不调用网络、外部模型或付费 API。

### 输出契约（本主题后续最小原型的实验契约）

```text
{
  completion_sequence: [str],
  trajectory: [{
    index: int,
    name: str,
    inputs: {str: int},
    output: int
  }],
  final_values: {str: int}
}
```

- `completion_sequence` 是实际 FIFO 完成顺序，`trajectory[index].name` 必须与其逐项一致，索引从 0 连续递增。
- 每条轨迹记录该节点的直接前驱输入快照及唯一输出；无静态 `value` 的节点，其 `output` 等于 `inputs` 全部值之和。
- `final_values` 包含每个节点最终唯一的整数值；对象键序不参与比较，数组顺序和全部值参与比较。
- 同一输入重复运行必须产生完全相等的完整结果。

## 限制

- 通用邻接表能表达 fan-out，不等于已有专用 fan-out 生成器、并发执行语义或大规模性能结论。
- 现有求和逻辑位于背压/重算 toy 中，不是通用 capability 输出聚合器；它没有根据节点操作类型分派。
- 本任务只建立文档基线，未运行原型、单元测试或性能实验；上文测试相关内容是对仓库现存断言的静态观察，不是本次执行结果。

## Unknown

**fan-in 是否必须等待全部直接前驱成功仍未决定。** 现有失败 toy 采用“任一前驱未成功则跳过 dependent”的 all-required 语义，但没有仓库证据决定后续场景是否应支持 partial、quorum 或 best-effort 汇合，也没有专门覆盖“一个 fan-out 分支失败后 join 如何处理”的测试。后续失败案例必须单独判定该问题；本基线不把它预选为产品规则。

## 未验证假设

- 最小菱形图足以隔离验证 fan-out 的值复制、fan-in 的值汇总及依赖顺序，但不代表真实项目拓扑、工作负载分布或并发性能。
- 用整数静态值和直接前驱求和表示数据流只是可重复的合成建模选择；真实 capability 的类型、输出键和聚合策略尚未验证。
- FIFO 完成顺序是本验收例的确定性预言，不是唯一合法调度策略，也不规定真实并行执行顺序。

## Acceptance

### 可判定合成例：root → {left, right} → join

以下是供后续 Spike-11 原型使用的**未执行验收预言**。输入严格为：

```json
{
  "nodes": [
    {"name": "root", "value": 1},
    {"name": "left"},
    {"name": "right"},
    {"name": "join"}
  ],
  "edges": [
    {"source": "root", "target": "left"},
    {"source": "root", "target": "right"},
    {"source": "left", "target": "join"},
    {"source": "right", "target": "join"}
  ]
}
```

`root` 同时向 `left` 和 `right` 提供值 1；`join` 必须等待两个直接前驱完成后恰好执行一次，并输出 2。完整期望结果为：

```json
{
  "completion_sequence": ["root", "left", "right", "join"],
  "trajectory": [
    {
      "index": 0,
      "name": "root",
      "inputs": {},
      "output": 1
    },
    {
      "index": 1,
      "name": "left",
      "inputs": {"root": 1},
      "output": 1
    },
    {
      "index": 2,
      "name": "right",
      "inputs": {"root": 1},
      "output": 1
    },
    {
      "index": 3,
      "name": "join",
      "inputs": {"left": 1, "right": 1},
      "output": 2
    }
  ],
  "final_values": {
    "root": 1,
    "left": 1,
    "right": 1,
    "join": 2
  }
}
```

**通过条件：** 实际结果与上述结构完全相等，且以相同输入再次运行得到完全相等的结果；对象键序不参与比较。任一节点缺失或重复、分支未接收 `root` 的值、`join` 在任一前驱之前完成、汇合值不等于 2、轨迹索引不连续或数组顺序不符，均判定失败。该例只判定成功路径的 fan-out、fan-in、FIFO 顺序和确定性，不决定上面的 Unknown。
