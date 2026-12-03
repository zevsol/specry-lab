# 嵌套 subflow 证据基线

本基线仅用于 Spike-11 的可替换 Phase-0 研究。以下内容区分仓库观察、现有限制、未知项和未验证假设，不构成已批准的 Specry 架构或生产 API。

## Evidence

### 仓库观察

| 仓库来源路径 | 可定位证据 | 观察 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py:62-119` | `run_fan_out_fan_in()` | 现有 toy 输入是有序 `nodes`、`edges`；普通节点读取全部直接前驱的值，静态 `value` 优先，否则求和。输出包含本层 `completion_sequence`、`trajectory` 和 `final_values`。节点没有 `subflow` 字段。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:39-72`、`:84-149` | 邻接表、拓扑排序与 `schedule()` | 现有调度器只按当前图的节点名和前驱计数工作；FIFO 记录局部完成顺序，未定义跨层节点展开或嵌套调用。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_failures.py:11-39` | `run_failure_scenario()` | 现有平坦图的失败传播是：任一直接前驱未成功，后继以 `dependency_not_succeeded` 跳过；没有子流程失败边界。 |
| `spikes/topology-lab/pipeline.py:49-66`、`:91-123` | `PipelineResult.as_dict()` 与 `Pipeline.run()` | 顺序 toy 通过共享状态传递声明的输入输出键，结果保留最终状态和逐阶段输入输出轨迹；`run_on_fresh()` 使用全新状态。该实现只有有序阶段列表，没有子 pipeline 调用契约。 |
| `spikes/spike-01-yaml-projector/projector.py:28-60` | `parent_id` 到 `children` 的递归投影 | 另一个 Spike 能把操作记录的 `parent_id` 投影为树，并拒绝使部分操作不可达的父级环；它表达的是结构层级，不是可执行 subflow。 |
| `spikes/spike-01-yaml-projector/tests/test_projector.py:68-152` | `test_tree_and_data_flow_use_stable_id_order()` | 现存合成测试分别断言操作树父子关系和独立的数据流边；父子层级本身不被当作运行时数据传递证据。 |
| `docs/research/spike-11-topology-benchmarks/findings/线性-pipeline.md:46-53` | 已完成线性主题的结论边界 | 既有线性执行器明确不是通用能力图，且其结论不能外推到嵌套 subflow。 |

本次精确关键词检索未找到直接的 subflow/subworkflow 执行器。上表提供的是可复用的局部结构和明确的证据空白，不证明仓库已经支持嵌套 subflow。

### 输入契约（本主题后续最小原型的实验契约）

后续成功路径原型以 `run_nested_subflow(graph)` 接收一个本地内存对象。该函数名及下述结构是由上述平坦图行为组合出的**最小实验契约**，不是仓库已有统一 API：

```text
graph = {
  nodes: [
    {
      name: str,
      value?: int,
      subflow?: {
        entry: str,
        output: str,
        nodes: [node, ...],
        edges: [{source: str, target: str}, ...]
      }
    },
    ...
  ],
  edges: [{source: str, target: str}, ...]
}
```

- 每层的 `nodes`、`edges` 都是有序数组；节点名在该层唯一，边引用同层已声明节点，成功路径为 DAG。内部图递归使用同一结构。
- 普通节点声明 `value` 时直接输出该整数；未声明 `value` 或 `subflow` 时，输出全部直接前驱值的整数和。轨迹中的 `inputs` 以直接前驱的局部节点名为键。
- subflow 节点不声明静态 `value`。它先按同一求和规则得到外层输入值，再同步执行完整内部图；本成功路径要求其至少有一个外层前驱。
- `subflow.entry` 必须指向没有内部前驱、且未声明 `value`/`subflow` 的内部节点；该节点以 subflow 的外层输入值作为注入值。`subflow.output` 指向另一个已声明内部节点，其最终值成为 subflow 节点对外层的唯一输出。
- 外层采用 FIFO；选中 subflow 节点后，内部图也按 FIFO 完整执行，随后该 subflow 节点才在外层完成。外层后继只消费 `subflow.output` 映射出的值，不直接读取其他内部节点。
- 本契约只覆盖有效输入的成功路径；循环、悬空引用、入口/出口缺陷、空输入、失败传播、重试、取消和资源限制由后续任务分别定义。
- 输入和计算均为本地合成整数，不调用网络、外部模型或付费 API。

### 输出契约（本主题后续最小原型的实验契约）

```text
FlowResult = {
  completion_sequence: [str],
  trajectory: [{
    index: int,
    name: str,
    inputs: {str: int},
    output: int,
    subflow?: FlowResult
  }],
  final_values: {str: int}
}
```

- `completion_sequence`、`trajectory` 和 `final_values` 只描述当前层；`trajectory[index].name` 与完成序列逐项一致，索引从 0 连续递增。
- 普通节点轨迹只有 `index`、`name`、`inputs`、`output`。subflow 节点轨迹另有 `subflow`，其值是完整内部 `FlowResult`，因此内部轨迹和值不会丢失，也不会混入外层数组。
- subflow 节点的 `output` 必须等于其嵌套结果中 `final_values[subflow.output]`；外层后继的输入快照必须保存这个映射后的值。
- 各层节点名均为局部名称；对象键序不参与比较，数组顺序和全部值参与比较。同一输入重复运行必须产生完全相等的完整结果。

## 限制

- 现有 DAG 和 pipeline 都只执行单层节点/阶段；`parent_id` 投影也只表达结构树。上述递归执行、入口注入、出口映射和嵌套轨迹均是待验证的实验设计，不是对现有能力的描述。
- 本任务只建立文档基线，未新增夹具、原型或测试，也未运行原型、单元测试或性能实验；上文测试相关内容是对仓库现存断言的静态观察，不是本次执行结果。
- 下例只有一个小型外层图和一层内部图，不验证多层递归、极大深度、并发、跨层同名节点、空 subflow、多入口、多出口或真实工作负载。
- 同步执行内部图会形成一个可判定的外层完成边界，但不证明这是唯一合法调度方式，也不提供性能或扩展性结论。

## Unknown

**内部节点失败时应如何映射 subflow 节点及外层后继的终态仍未决定。** 现有平坦失败 toy 会跳过依赖未成功前驱的节点，顺序 pipeline 会短路后续阶段，但二者都没有定义内部部分成功是否对外可见、subflow 是否应作为原子节点失败、是否保留内部轨迹，以及外层能否恢复。后续失败案例必须单独判定这一边界；本基线的成功路径不预选任何产品语义。

## 未验证假设

- 用显式 `entry`/`output` 表达跨层值映射，只是隔离验证嵌套边界的合成选择；真实 capability 可能需要多输入、多输出、类型或键名映射。
- 把 subflow 作为外层的一个完成节点并保留嵌套 `FlowResult`，只是可重复的观测模型，不排除扁平化事件流、流式输出或并发执行。
- 沿用整数求和和 FIFO 是为了与现有 toy 对照，不代表真实 subflow 的聚合规则或调度策略。
- 允许内部图递归使用相同结构尚未由多层案例验证，也不定义最大深度或循环包含检测规则。

## Acceptance

### 可判定合成例：root → child[inner_root → {left, right} → join] → after

以下是供后续 Spike-11 原型使用的**未执行验收预言**。输入严格为：

```json
{
  "nodes": [
    {"name": "root", "value": 1},
    {
      "name": "child",
      "subflow": {
        "entry": "inner_root",
        "output": "join",
        "nodes": [
          {"name": "inner_root"},
          {"name": "left"},
          {"name": "right"},
          {"name": "join"}
        ],
        "edges": [
          {"source": "inner_root", "target": "left"},
          {"source": "inner_root", "target": "right"},
          {"source": "left", "target": "join"},
          {"source": "right", "target": "join"}
        ]
      }
    },
    {"name": "after"}
  ],
  "edges": [
    {"source": "root", "target": "child"},
    {"source": "child", "target": "after"}
  ]
}
```

`root` 输出 1；该值注入 `inner_root`，两个内部分支各输出 1，`join` 求和为 2；`child` 对外只输出 `join` 的值 2，`after` 因而也输出 2。完整期望结果为：

```json
{
  "completion_sequence": ["root", "child", "after"],
  "trajectory": [
    {
      "index": 0,
      "name": "root",
      "inputs": {},
      "output": 1
    },
    {
      "index": 1,
      "name": "child",
      "inputs": {"root": 1},
      "output": 2,
      "subflow": {
        "completion_sequence": ["inner_root", "left", "right", "join"],
        "trajectory": [
          {
            "index": 0,
            "name": "inner_root",
            "inputs": {},
            "output": 1
          },
          {
            "index": 1,
            "name": "left",
            "inputs": {"inner_root": 1},
            "output": 1
          },
          {
            "index": 2,
            "name": "right",
            "inputs": {"inner_root": 1},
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
          "inner_root": 1,
          "left": 1,
          "right": 1,
          "join": 2
        }
      }
    },
    {
      "index": 2,
      "name": "after",
      "inputs": {"child": 2},
      "output": 2
    }
  ],
  "final_values": {
    "root": 1,
    "child": 2,
    "after": 2
  }
}
```

**通过条件：** 实际结果与上述结构完全相等，且以相同输入再次运行得到完全相等的结果；对象键序不参与比较。任一节点缺失或重复、入口注入值错误、内部 FIFO 顺序不符、内部轨迹混入外层、`child.output` 不等于内部 `join` 值、`after` 未消费映射值、轨迹索引不连续或数组顺序不符，均判定失败。该例只判定成功路径的单层嵌套、跨层值映射、局部完成顺序、嵌套轨迹和确定性，不决定上面的 Unknown。

## 边界值实验（任务 3.7）

### 合成案例与预期处理

| 命名夹具 | 边界输入 | 本原型的预期处理 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-empty.json` | 外层只有一个 `child`，其 `subflow.nodes = []`、`subflow.edges = []`，入口和出口仍分别引用 `entry`、`output` | 空内部图无法声明这两个被引用节点，因此在执行前返回两条 `NESTED_SUBFLOW_MISSING_NODE`；路径依次为 `nodes[0].subflow.entry`、`nodes[0].subflow.output`，`error` 等于首条消息，且不产生部分轨迹。 |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-unicode.json` | `根🙂 → 子流程🧩[入口→一 → 内层∑[入口→二 → 出口→二] → 出口→一]`，根值为 `2` | 精确保留两层 subflow 的 Unicode 节点名、完成序列和 `inputs` 键；外层值 `2` 依次注入两层入口，两个内部出口均映射回各自 subflow 节点，全部最终值为 `2`，各层轨迹保持嵌套而不扁平化。 |

两个夹具都保存完整 `expected`。`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py` 比较完整结果并重复运行，另外显式断言空内部图的两个空数组、精确诊断码和位置顺序、首条诊断与 `error` 一致、无部分轨迹，以及 Unicode 三层完成序列（外层和两层内部）、深层 Unicode 输入键与最终值 `2`。现有 `_diagnose_missing_subflow_nodes()` 的递归预检和 `_run_flow()` 的递归执行已经满足这些预期，因此本任务没有增加边界专用分支或新的诊断码。

### 观察结果

- 两个新增 JSON 均通过 `python -m json.tool` 本地解析。
- 本地两次执行 `python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v`，每次均运行 82 项测试并全部通过，结果为 `OK`，最终一次耗时 0.061 秒；其中嵌套 subflow 测试由 3 项增至 5 项。
- 空内部图实际返回上述两条诊断且没有 `trajectory`；Unicode 案例实际形成两层嵌套结果，各层完成序列分别为 `["根🙂", "子流程🧩"]`、`["入口→一", "内层∑", "出口→一"]`、`["入口→二", "出口→二"]`，深层出口输入为 `{"入口→二": 2}`，外层 `子流程🧩` 最终值为 `2`。
- 本两层合成夹具验证了基线中“递归使用相同结构”的可执行性，但验证范围仅限该固定输入。实验只使用本地合成 JSON 和 Python 标准库，没有调用外部模型、付费 API 或公网服务。

### 限制

- 空内部图案例只覆盖显式空 `nodes`/`edges` 与非空入口、出口引用，不覆盖 JSON `null`、缺失字段、空字符串名称、非数组字段或其他 schema 错误；两条缺失引用诊断不定义空 subflow 是否应拥有独立产品诊断码。
- Unicode 案例只覆盖夹具中的字符序列、固定值 `2` 和两层线性嵌套，不证明 Unicode 规范化、等价字符去重、非法 Unicode、超长名称、跨层同名节点或不同编码环境下的行为。
- 本任务没有定义最大嵌套深度、节点数、边数或整数上限，也不验证循环包含、并发、内部失败传播、重试、取消、资源控制、性能或真实工作负载。

### 未验证假设

- 将空内部图作为入口/出口缺失引用在执行前拒绝，是当前合成原型的实验选择，不是已批准的 Specry 校验规则；真实系统是否允许无节点 subflow、采用空输出或使用专门诊断仍未决定。
- 精确保留 Unicode 名称且不做规范化是本例的可复现预期，不代表未来的节点标识、持久化或跨系统编码契约。
- 两层同步 FIFO、整数入口注入和单出口映射只证明该 toy 契约可递归重放，不排除扁平化事件流、流式输出、多输入输出、其他调度策略或深度限制，也不构成已批准的 Specry 架构。
