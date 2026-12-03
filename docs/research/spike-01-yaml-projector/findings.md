# Spike 01 YAML 项目投影器：研究发现

> 本文件是可替换、可丢弃的早期 Spike 研究记录。文中的投影规则、字段和阈值都只是实验方案，不是已批准的 Specry 数据模型、产品承诺或架构。

## 1. 证据与表述口径

所有证据均来自本地合成数据，没有调用外部模型、付费 API 或公网服务。

| 编号 | 本地证据 | 覆盖内容 |
| --- | --- | --- |
| F1 | `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml:1-26` | 两个切片共享一个操作，操作声明一个输入和一个输出数据节点。 |
| F2 | `spikes/spike-01-yaml-projector/fixtures/duplicate-id.yaml:1-15` | 同一文件中重复的操作 ID。 |
| F3 | `spikes/spike-01-yaml-projector/fixtures/missing-id.yaml:1-6` | 数据节点缺少 ID。 |
| F4 | `spikes/spike-01-yaml-projector/fixtures/dangling-reference.yaml:1-21` | 切片引用不存在的操作 ID。 |
| T1 | `spikes/spike-01-yaml-projector/tests/test_projector.py:19-66` | 对 F1 的完整投影结果和重复运行相等性断言。 |
| T2 | `spikes/spike-01-yaml-projector/tests/test_projector.py:68-152` | 测试内合成夹具的父子操作、稳定排序和数据流边。 |
| T3 | `spikes/spike-01-yaml-projector/tests/test_projector.py:154-237` | 测试内合成夹具的直接切片、传递下游节点及其关系来源。 |
| T4 | `spikes/spike-01-yaml-projector/tests/test_loader.py:19-80` | 测试内合成记录的 50/51 行边界和可配置阈值。 |
| T5 | `spikes/spike-01-yaml-projector/tests/test_loader.py:82-133` | F2、F3、F4 的诊断内容、位置和重复运行相等性。 |
| T6 | `spikes/spike-01-yaml-projector/tests/test_projector.py:246-257` | 测试内合成父级循环被异常拒绝。 |

下文将**实测观察**、**限制**和**未验证假设/未决产品问题**分开。这里的“可推导”仅指当前代码能依据显式输入计算结构；“不可推导”仅指当前最小契约和这些证据不足，不表示其他契约或 Specry 永远无法表达该内容。

## 2. 实测观察

### 2.1 输入示例：两个切片共享操作

以下来自 F1，保留全部投影相关字段；`line_count` 是显式提供的合成测量值，不是 YAML 物理行数。

```yaml
operations:
  - id: op.submit-order
    name: Submit order
    parent_id: null
    input_ids:
      - data.cart
    output_ids:
      - data.order

data_nodes:
  - id: data.cart
    name: Cart
  - id: data.order
    name: Order

slices:
  - id: slice.web-checkout
    name: Web checkout
    operation_ids:
      - op.submit-order
    line_count: 50
  - id: slice.mobile-checkout
    name: Mobile checkout
    operation_ids:
      - op.submit-order
    line_count: 12
```

### 2.2 输出示例：操作树与数据流

当前原型对 F1 实际生成以下结果；T1 对相同结构作了完整断言，并断言重复投影的结果和 JSON 文本分别相等。

```json
{
  "operation_tree": [
    {
      "id": "op.submit-order",
      "name": "Submit order",
      "slice_ids": [
        "slice.mobile-checkout",
        "slice.web-checkout"
      ],
      "children": []
    }
  ],
  "data_flow": {
    "nodes": [
      {"id": "data.cart", "name": "Cart", "kind": "data"},
      {"id": "data.order", "name": "Order", "kind": "data"},
      {"id": "op.submit-order", "name": "Submit order", "kind": "operation"}
    ],
    "edges": [
      {
        "source": "data.cart",
        "target": "op.submit-order",
        "kind": "input"
      },
      {
        "source": "op.submit-order",
        "target": "data.order",
        "kind": "output"
      }
    ]
  }
}
```

### 2.3 输出示例：指定操作的影响查询

将 `op.submit-order` 作为查询参数时，当前原型对 F1 实际返回两个直接切片和一个下游节点。以下保留完整结果，以显示显式关系、推导关系和内置盲区说明的区别。

```json
{
  "changed_operation_id": "op.submit-order",
  "direct_slices": [
    {"id": "slice.mobile-checkout", "name": "Mobile checkout"},
    {"id": "slice.web-checkout", "name": "Web checkout"}
  ],
  "downstream_nodes": [
    {"id": "data.order", "name": "Order", "kind": "data"}
  ],
  "relations": {
    "direct_slices": {
      "kind": "explicit",
      "source": "slices[].operation_ids"
    },
    "downstream_nodes": {
      "kind": "derived",
      "source": "operations[].input_ids/output_ids"
    }
  },
  "limitations": [
    "Only slices explicitly referencing the changed operation are direct impacts; slices of downstream operations are not inferred.",
    "Only declared input/output edges are traversed; implicit dependencies, conditions, side effects, and external consumers are blind spots."
  ]
}
```

T3 的测试内合成链进一步实测到 `op.submit-order -> data.order -> op.fulfill-order -> data.shipment` 的传递可达结果；`data.cart` 不在下游结果中，`slice.fulfillment` 不被倒推为变更操作的直接切片。这是当前遍历规则的观察，不是实际业务影响完整性的证明。

### 2.4 当前规则可以推导什么

| 可推导内容 | 输入依据与推导边界 | 证据 |
| --- | --- | --- |
| 共享操作及直接切片列表 | 两个切片的 `operation_ids` 显式引用同一 ID，因此操作节点只出现一次，并汇总、去重、排序直接切片 ID；不会据此推导切片之间的其他关系。 | F1、T1 |
| 操作树层级 | `parent_id: null` 的操作成为根，非空 `parent_id` 形成父子层级；F1 只证明单根无子节点，嵌套形状由 T2 的独立合成夹具证明。 | F1、T2 |
| 数据流节点和有向边 | 操作与数据记录成为节点；`input_ids` 投影为 `data -> operation`，`output_ids` 投影为 `operation -> data`。推导的是声明关系的图形状，不是运行时数据语义。 | F1、T1、T2 |
| 有边界的下游可达集合 | 从查询指定的操作沿上述有向边传递遍历，排除起点后得到下游节点；直接切片则只来自显式 `operation_ids`。 | F1、T3 |
| 同一输入下的稳定输出顺序 | 根、子操作、切片 ID 和节点按 ID 字典序排列，边按 `(source, target, kind)` 排列；重复运行相等性只在当前合成证据上验证。 | T1、T2、T3 |

### 2.5 无效输入的可定位输出

这些结果说明当前实验能报告特定输入问题，不能外推为完整 Schema 或生产级错误恢复能力。

| 输入夹具 | 实测诊断 | 证据 |
| --- | --- | --- |
| F2 | 第二次定义处 `operations[1].id`（第 7 行第 9 列）报告 `duplicate-id`，消息包含首次定义路径 `operations[0].id`。 | F2、T5 |
| F3 | 缺失 ID 所属记录处报告 `missing-id`，路径为 `data_nodes[0].id`，位置为第 4 行第 5 列。 | F3、T5 |
| F4 | `slices[0].operation_ids[0]`（第 20 行第 9 列）报告 `missing-reference`，消息包含 `op.missing-operation` 和 `slice.invalid-checkout`，不会补建缺失操作。 | F4、T5 |

## 3. 限制：当前不可推导或不能证明的内容

| 内容 | 当前证据支持的边界 | 证据 |
| --- | --- | --- |
| 隐式依赖、条件、副作用、外部消费者和数据转换语义 | F1 只声明 ID、层级和输入/输出引用；输出仅遍历这些声明边。因此本夹具未声明的上述关系不会出现在结果中，不能据此声称它们不存在。 | F1、T3 |
| 完整业务影响或“未列出即不受影响” | T3 中上游 `data.cart` 被下游遍历排除，下游操作的 `slice.fulfillment` 也不是直接切片。这只能说明当前查询口径，不能证明二者在现实中不受影响。 | T3 |
| 自动变更检测 | F1 没有变更标记；影响查询必须把操作 ID 作为参数。当前原型只能回答“指定此操作后按规则可达什么”，不能从该夹具判断什么发生了变化。 | F1、T3 |
| 真实切片规模及未提供规模时的合规性 | F1 的 50 和 12 是输入中的合成 `line_count`；T4 只证明 50/51 的阈值分支和配置行为。原型没有从真实业务文件采集行数，也不能在字段缺失时证明实际规模合规。 | F1、T4 |
| 父子操作之间的切片继承、所有权或变更传播 | F1 只有一个无子节点的根；T2 只验证层级和直接关联的投影形状。单凭 `parent_id` 不能推出继承、所有权或影响方向。 | F1、T2 |
| 跨文件合并、局部覆盖、版本迁移、多人编辑、大型输入性能和图形展示 | 当前证据都是单个小型 YAML 文件或测试内合成记录，且输出只是字典/列表；这些能力没有被本次实验验证。 | F1—F4、T1—T6 |
| 循环父级的可定位诊断与产品语义 | T6 只证明双操作循环会抛出 `ValueError`，避免静默漏掉操作；它没有证明循环应始终被拒绝，也没有提供源位置或结构化诊断。 | T6 |

## 4. 未验证假设与未决产品问题

以下全部是开放问题，不是研究结论或既定决策。每项所列“当前假设”只解释本 Spike 为何能运行，仍需后续产品证据验证。

1. **“影响范围”应向用户承诺什么？** 当前假设是有向数据流可达可作为影响线索，且直接切片与推导下游应分开。T3 同时显示下游切片未被归类为直接影响以及隐式关系盲区；仍需决定：下游操作的切片是否应单列为“间接影响”、声明边需要何种可信度、盲区应如何展示，以及缺少声明时是否允许给出“完整影响”结论。（证据：F1、T3；产品答案未验证。）

2. **稳定 ID 的唯一性范围、所有权和重命名策略是什么？** 当前假设是所有实体在单个夹具中共用唯一 ID 空间。F2 只证明同一文件中的重复定义能被报告，不能回答跨文件、跨项目或跨版本如何判重，也不能回答重命名应创建新 ID 还是保留历史映射。（证据：F1、F2、T5；产品答案未验证。）

3. **操作与业务切片的合理粒度及层级语义是什么？** 当前假设允许多个切片共享操作，并用 `parent_id` 表达树。F1 的共享操作样例和 T2 的层级样例没有验证操作应粗到整个流程还是细到单个动作，也没有决定父子操作是否继承切片、数据或影响关系。（证据：F1、T2；产品答案未验证。）

4. **切片大小限制服务于什么产品目标，如何计量和处理？** 当前假设默认 50 行且超限产生诊断，阈值可配置。F1 与 T4 只证明该规则可执行，不证明 50 行合理，也未决定真实 `line_count` 由谁采集、按物理行还是逻辑单元计量，以及超限应拒绝、警告还是仅提示拆分。（证据：F1、T4；产品答案未验证。）

5. **最小单文件契约如何组合和演进？** 当前假设是三类扁平记录和显式 ID 引用足以继续实验。F1—F4 没有覆盖跨文件优先级、局部覆盖、多人同时编辑、字段废弃和版本迁移；仍需决定这些场景是输入契约职责、外部工具职责，还是应明确排除。（证据：F1—F4；产品答案未验证。）

6. **确定性展示顺序应遵循 ID 还是用户声明？** 当前假设是按 ID 字典序排序。T1—T3 证明该规则能带来可重复输出，但没有验证用户更需要声明顺序、业务顺序还是显式排序字段；确定性本身不等于最佳产品展示。（证据：T1、T2、T3；产品答案未验证。）

## 5. 阶段性判断

基于 F1 和 T1，可以只作如下有限判断：当前合成输入足以确定性地生成一个共享操作树节点和两条声明数据流边。基于 T3，还可以把显式直接切片与推导下游可达节点分开报告。

这些观察不支持“YAML 应成为 Specry 最终格式”“当前影响范围已经完整”“50 行已成为产品上限”或“全局树/图架构已经获批”等结论。后续讨论应优先回答第 4 节的问题，并用新的本地合成反例检验，而不是把本 Spike 的实验规则固化为架构。

## 6. 本地验证

从仓库根目录运行了任务指定命令：

```bash
python -m unittest discover -s spikes/spike-01-yaml-projector/tests -v
```

本次实际结果：`Ran 12 tests in 0.009s`，最终状态为 `OK`，即 12 项测试全部通过，无失败或错误。
