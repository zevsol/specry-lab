# YAML projector Spike

本目录包含可替换、可丢弃的本地实验材料。这里的格式和关系只用于 `spike-01-yaml-projector`，不是已批准的 Specry 数据模型或架构。

## 当前范围

已说明最小输入记录、提供合成 YAML 夹具，并实现确定性的加载、ID/引用校验、操作树与数据流投影、指定操作的影响查询和可配置切片行数检查。所有规则仍是可替换的实验方案。

## 最小实验记录结构

```yaml
operations:
  - id: op.example
    name: Example operation
    parent_id: null
    input_ids: [data.input]
    output_ids: [data.output]

data_nodes:
  - id: data.input
    name: Input
  - id: data.output
    name: Output

slices:
  - id: slice.example
    name: Example slice
    operation_ids: [op.example]
    line_count: 50
```

顶层是三个记录列表：

| 记录 | 字段 | 本次实验中的含义 |
| --- | --- | --- |
| `operations[]` | `id`, `name` | 操作的稳定标识与展示名称。 |
| `operations[]` | `parent_id` | 父操作 ID；`null` 表示根操作。 |
| `operations[]` | `input_ids`, `output_ids` | 输入、输出数据节点 ID 列表，可以为空。 |
| `data_nodes[]` | `id`, `name` | 数据节点的稳定标识与展示名称。 |
| `slices[]` | `id`, `name` | 业务切片的稳定标识与展示名称。 |
| `slices[]` | `operation_ids` | 切片引用的操作 ID 列表。 |
| `slices[]` | `line_count` | 可选的非负整数，显式提供合成业务切片的行数；不是 YAML 记录的物理行数。 |

所有实体定义中的 `id` 在单个夹具内必须唯一。`op.`、`data.`、`slice.` 前缀只用于提高合成样例的可读性，不携带额外解析规则。`name` 仅用于展示，不能替代 ID 作为引用键。多个切片引用同一 ID 表示引用同一个操作定义，而不是创建操作副本。

## 夹具

所有记录均为合成数据，不来自外部系统。

| 文件 | 预期状态 | 用途 |
| --- | --- | --- |
| `fixtures/shared-operation.yaml` | 有效 | 两个切片共享一个操作，并声明该操作的输入和输出数据节点；合成行数分别为 50 和 12。 |
| `fixtures/dangling-reference.yaml` | 无效 | 切片引用未定义的操作，校验器报告缺失 ID 与引用位置。 |
| `fixtures/duplicate-id.yaml` | 无效 | 两个操作定义使用同一 ID，校验器报告第二次定义及首次定义路径。 |
| `fixtures/missing-id.yaml` | 无效 | 数据节点记录缺少 `id`，校验器报告记录路径和源位置。 |

### 有效夹具中的 ID 与关系

`shared-operation.yaml` 定义两个切片、一个操作和两个数据节点：

- `slice.web-checkout.operation_ids` 与 `slice.mobile-checkout.operation_ids` 都包含 `op.submit-order`，所以 Web 和移动端切片共享同一个操作。
- `op.submit-order.parent_id: null`，所以它是此样例中的根操作，没有父操作引用。
- `op.submit-order.input_ids` 引用 `data.cart`，`output_ids` 引用 `data.order`。
- `data.cart` 和 `data.order` 都在 `data_nodes` 中定义；本夹具没有缺失的数据节点引用。
- `slice.web-checkout.line_count: 50` 是默认阈值的上边界，`slice.mobile-checkout.line_count: 12` 低于阈值；两个数都是合成测量值，不由 YAML 排版计算。

这些引用是夹具中显式声明的关系。投影器据此生成 `data.cart -> op.submit-order -> data.order` 两条有向数据流边；边的方向来自 `input_ids` 与 `output_ids` 的字段语义。

### 无效夹具中的悬空引用

`dangling-reference.yaml` 中的 `slice.invalid-checkout.operation_ids[0]` 为 `op.missing-operation`，但 `operations` 只定义了 `op.submit-order`。因此缺失 ID 是 `op.missing-operation`，引用位置可由 `slice.invalid-checkout` 和 `slices[0].operation_ids[0]` 定位。校验器报告该 ID，不会自动补建操作实体。

## 加载与校验

`loader.py` 使用 PyYAML `SafeLoader` 解析本地 YAML；Python 标准库没有 YAML 解析器，因此本 Spike 只增加这一项运行时依赖。当前环境使用 PyYAML 6.0.3；其他环境可安装 `PyYAML>=6.0,<7`。

在本目录执行以下代码可加载并校验夹具：

```python
from loader import load_project

result = load_project("fixtures/dangling-reference.yaml")
if result.valid:
    document = result.document
else:
    for diagnostic in result.diagnostics:
        print(str(diagnostic))
```

每条 `Diagnostic` 包含 `code`、`path`、`message`、`source`、`line` 和 `column`。上述无效夹具的输出为：

```text
fixtures/dangling-reference.yaml:20:9: slices[0].operation_ids[0]: missing-reference: missing operation ID 'op.missing-operation' referenced by 'slice.invalid-checkout'
```

校验按固定集合与字段顺序执行，不使用无序集合生成诊断。所有实体 ID 必须是非空字符串并在夹具内全局唯一；重复项定位到第二次定义，并在消息中给出首次定义路径。操作父节点、操作输入/输出和切片操作引用均按目标类型检查；未解析引用报告 `missing-reference`，缺失的记录 ID 报告 `missing-id`。

## 操作树与数据流投影

`projector.py` 的 `project(document)` 先调用现有校验器；有诊断时抛出 `ValueError`，不投影无效记录。有效记录返回仅含字典和列表的可序列化结果：

```python
from loader import load_project
from projector import project

loaded = load_project("fixtures/shared-operation.yaml")
projection = project(loaded.document)
```

- `operation_tree` 是根操作列表，每个节点包含 `id`、`name`、直接关联且去重排序的 `slice_ids`，以及递归的 `children`。一个操作定义只投影一次；多个切片引用同一 ID 时共享该节点，不按切片复制操作。
- `data_flow.nodes` 同时包含 `kind: data` 和 `kind: operation` 的节点。`data_flow.edges` 将输入声明投影为 `data -> operation`，将输出声明投影为 `operation -> data`，并用 `kind` 区分 `input` 与 `output`。
- 根、子操作、切片 ID 和数据流节点均按 ID 字典序排列；数据流边按 `(source, target, kind)` 排序。该规则是本 Spike 为可重复输出采用的实验约定，不是 Specry 的展示顺序决策。
- 投影不会静默遗漏无法从根到达的操作；循环 `parent_id` 关系会抛出 `ValueError`。当前校验器尚未把循环作为结构化诊断，这属于本 Spike 的限制。

对有效夹具的操作树断言为：

```python
[
    {
        "id": "op.submit-order",
        "name": "Submit order",
        "slice_ids": ["slice.mobile-checkout", "slice.web-checkout"],
        "children": [],
    }
]
```

## 指定操作的影响范围

`projector.py` 的 `query_impact(document, operation_id)` 将参数指定的操作视为本次变更操作。操作 ID 是查询输入，不新增 `changed` 字段或自动变更检测：

```python
from projector import query_impact

impact = query_impact(loaded.document, "op.submit-order")
```

对 `shared-operation.yaml` 的查询结果中，两个直接切片和一个下游节点为：

```python
assert [item["id"] for item in impact["direct_slices"]] == [
    "slice.mobile-checkout",
    "slice.web-checkout",
]
assert [item["id"] for item in impact["downstream_nodes"]] == ["data.order"]
```

- `direct_slices` 仅列出其 `operation_ids` 显式包含变更操作的切片，按切片 ID 排序。`relations.direct_slices` 将来源标为 `explicit` 和 `slices[].operation_ids`。
- `downstream_nodes` 从变更操作沿 `data_flow.edges` 的方向做传递可达遍历，排除起点并按节点 ID 排序。边仍由 `input_ids`/`output_ids` 声明投影而来，因此可达关系标为 `derived`，来源标为 `operations[].input_ids/output_ids`。
- 下游操作自己的切片不会被倒推为变更操作的直接切片。测试中的 `op.submit-order -> data.order -> op.fulfill-order -> data.shipment` 展示跨一个下游操作的传递结果，而 `slice.fulfillment` 不出现在直接切片中。
- 每次结果都带 `limitations`：当前规则不能发现隐式依赖、条件、副作用和外部消费者。未知操作 ID 会抛出 `ValueError`，不会编造影响结果。

## 切片行数检查

`loader.py` 的 `DEFAULT_MAX_SLICE_LINES` 为 50。提供 `line_count` 时，50 行恰好通过，51 行产生 `slice-too-large`；诊断路径定位到 `slices[i].line_count`，经 `load_project` 加载时还包含源文件和该值的行列号。`line_count` 必须是非负整数。

`load_project`、`validate_project`、`project` 和 `query_impact` 均接受关键字参数 `max_slice_lines`，例如：

```python
result = load_project("fixtures/shared-operation.yaml", max_slice_lines=49)
assert result.diagnostics[0].code == "slice-too-large"
```

缺少 `line_count` 的切片不会被估算或判定为合规，而是没有规模诊断；其实际行数属于未知。这一可选字段只用于验证阈值规则，不代表真实切片已经具备行数采集能力。

从仓库根目录运行测试：

```bash
python -m unittest discover -s spikes/spike-01-yaml-projector/tests -v
```

## 观察、限制与未验证假设

### 夹具观察

- 有效夹具加载后没有诊断；连续两次加载得到相等的 `LoadResult`。
- 重复 ID 夹具在 `operations[1].id`（第 7 行第 9 列）报告 `duplicate-id`，消息包含首次定义路径 `operations[0].id`。
- 缺失记录 ID 和悬空操作引用分别产生 `missing-id` 与 `missing-reference`，测试检查了具体 ID、YAML 路径和源位置。
- 有效夹具投影出一个 `op.submit-order` 根节点，其 `slice_ids` 同时包含移动端与 Web 切片；重复投影的结果及 JSON 序列化文本相等。
- 嵌套合成记录测试断言根、子操作、切片 ID、数据流节点和边的排序；数据流方向与有效夹具的输入/输出声明一致。
- 影响查询测试断言两个直接引用变更操作的切片，以及 `data.order -> op.fulfill-order -> data.shipment` 的传递下游结果；上游 `data.cart` 不在下游节点中，下游操作的 `slice.fulfillment` 不在直接切片中，重复查询相等。
- 行数测试实测默认 50 行通过、51 行报告 `slice-too-large`，自定义 51 行阈值可让同一记录通过；有效夹具改用 49 行阈值时，诊断定位到 `slices[0].line_count` 的值（第 21 行第 17 列）。
- 上述观察仅来自本地合成夹具及单元测试，不代表投影规则已成为 Specry 产品架构。

### 限制

- 影响查询只覆盖显式切片引用和声明边上的下游可达性；`line_count` 又由输入显式提供且可以缺失，因此当前原型不能自动发现变更、采集真实切片行数或证明未报告的规模合规。投影也不包含图形渲染、持久化或生产级 Schema 演进。
- 操作树只表达 `parent_id` 层级和切片直接关联，不推导父子操作之间的切片继承；循环父级仅由投影器以异常拒绝，没有可定位的结构化诊断。
- 数据流只来自单个操作显式声明的输入/输出。影响查询会沿这些边遍历跨操作连接，但不推导转换语义、条件流、隐式依赖、副作用或外部消费者。
- 这些小型单文件样例不覆盖多人编辑、局部覆盖、跨文件组合、深层树或大型项目性能。

### 未验证假设

- 三类扁平记录加 ID 引用是否足以表达真实 Specry 项目，尚未验证。
- 操作的粒度、切片与操作的多对多关系，以及输入/输出引用能否充分表达数据流，均未验证。
- 全局唯一 ID、当前字段命名和按 ID 字典序排列都只是本 Spike 的实验约定，可能随后续证据被替换。
- 默认 50 行是否有产品意义、超阈值应拒绝还是仅警告，以及真实行数应由谁采集，均未验证；当前实现选择用诊断拒绝超限记录只是实验规则。
- 有向数据流可达是否等于实际变更影响、是否还应把下游操作的切片列为间接影响，均未验证；不能据此承诺完整的影响分析。
- 循环父级应当拒绝、支持其他图结构，还是在加载阶段提供专门诊断，尚未形成产品决策。
