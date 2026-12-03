# YAML projector Spike

本目录包含可替换、可丢弃的本地实验材料。这里的格式和关系只用于 `spike-01-yaml-projector`，不是已批准的 Specry 数据模型或架构。

## 任务 1.1 范围

当前仅说明最小输入记录并提供合成 YAML 夹具。加载、校验、投影、影响查询和单元测试属于后续任务，本任务不实现它们。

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

所有实体定义中的 `id` 在单个夹具内必须唯一。`op.`、`data.`、`slice.` 前缀只用于提高合成样例的可读性，不携带额外解析规则。`name` 仅用于展示，不能替代 ID 作为引用键。多个切片引用同一 ID 表示引用同一个操作定义，而不是创建操作副本。

## 夹具

所有记录均为合成数据，不来自外部系统。

| 文件 | 预期状态 | 用途 |
| --- | --- | --- |
| `fixtures/shared-operation.yaml` | 有效 | 两个切片共享一个操作，并声明该操作的输入和输出数据节点。 |
| `fixtures/dangling-reference.yaml` | 无效 | 切片引用未定义的操作，供后续校验任务产生可定位诊断。 |

### 有效夹具中的 ID 与关系

`shared-operation.yaml` 定义两个切片、一个操作和两个数据节点：

- `slice.web-checkout.operation_ids` 与 `slice.mobile-checkout.operation_ids` 都包含 `op.submit-order`，所以 Web 和移动端切片共享同一个操作。
- `op.submit-order.parent_id: null`，所以它是此样例中的根操作，没有父操作引用。
- `op.submit-order.input_ids` 引用 `data.cart`，`output_ids` 引用 `data.order`。
- `data.cart` 和 `data.order` 都在 `data_nodes` 中定义；本夹具没有缺失的数据节点引用。

这些引用是夹具中显式声明的关系。`data.cart -> op.submit-order -> data.order` 是后续投影任务可以采用的推导方式，本任务尚未生成或验证该投影。

### 无效夹具中的悬空引用

`dangling-reference.yaml` 中的 `slice.invalid-checkout.operation_ids[0]` 为 `op.missing-operation`，但 `operations` 只定义了 `op.submit-order`。因此缺失 ID 是 `op.missing-operation`，引用位置可由 `slice.invalid-checkout` 和 `slices[0].operation_ids[0]` 定位。后续校验器应报告该 ID，不得自动补建操作实体。

## 观察、限制与未验证假设

### 夹具观察

- 有效夹具的操作定义只有 `op.submit-order` 一项，而两个切片的引用列表都出现这个 ID；共享关系直接存在于输入中。
- 无效夹具声明的 `op.missing-operation` 没有对应定义；这是有意保留的错误，不是另一个有效样例。
- 上述观察仅来自夹具内容，不代表加载器或投影器已经实现。

### 限制

- 本任务没有实现 YAML 加载、引用校验、操作树、数据流或影响范围查询，也没有新增单元测试。
- 单个共享操作不能证明复杂操作树、多个下游节点或影响范围规则正确。
- 这些小型单文件样例不覆盖版本迁移、多人编辑、局部覆盖或大型项目性能。

### 未验证假设

- 三类扁平记录加 ID 引用是否足以表达真实 Specry 项目，尚未验证。
- 操作的粒度、切片与操作的多对多关系，以及输入/输出引用能否充分表达数据流，均未验证。
- 全局唯一 ID 和当前字段命名只是本 Spike 的实验约定，可能随后续证据被替换。
