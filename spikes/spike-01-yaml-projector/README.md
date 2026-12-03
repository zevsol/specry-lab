# YAML projector Spike

本目录包含可替换、可丢弃的本地实验材料。这里的格式和关系只用于 `spike-01-yaml-projector`，不是已批准的 Specry 数据模型或架构。

## 当前范围

已说明最小输入记录、提供合成 YAML 夹具，并实现确定性的加载与 ID/引用校验。操作树、数据流、影响查询和切片大小检查不属于当前实现。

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
| `fixtures/dangling-reference.yaml` | 无效 | 切片引用未定义的操作，校验器报告缺失 ID 与引用位置。 |
| `fixtures/duplicate-id.yaml` | 无效 | 两个操作定义使用同一 ID，校验器报告第二次定义及首次定义路径。 |
| `fixtures/missing-id.yaml` | 无效 | 数据节点记录缺少 `id`，校验器报告记录路径和源位置。 |

### 有效夹具中的 ID 与关系

`shared-operation.yaml` 定义两个切片、一个操作和两个数据节点：

- `slice.web-checkout.operation_ids` 与 `slice.mobile-checkout.operation_ids` 都包含 `op.submit-order`，所以 Web 和移动端切片共享同一个操作。
- `op.submit-order.parent_id: null`，所以它是此样例中的根操作，没有父操作引用。
- `op.submit-order.input_ids` 引用 `data.cart`，`output_ids` 引用 `data.order`。
- `data.cart` 和 `data.order` 都在 `data_nodes` 中定义；本夹具没有缺失的数据节点引用。

这些引用是夹具中显式声明的关系。`data.cart -> op.submit-order -> data.order` 是后续投影任务可以采用的推导方式，本任务尚未生成或验证该投影。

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

从仓库根目录运行测试：

```bash
python -m unittest discover -s spikes/spike-01-yaml-projector/tests -v
```

## 观察、限制与未验证假设

### 夹具观察

- 有效夹具加载后没有诊断；连续两次加载得到相等的 `LoadResult`。
- 重复 ID 夹具在 `operations[1].id`（第 7 行第 9 列）报告 `duplicate-id`，消息包含首次定义路径 `operations[0].id`。
- 缺失记录 ID 和悬空操作引用分别产生 `missing-id` 与 `missing-reference`，测试检查了具体 ID、YAML 路径和源位置。
- 上述观察仅来自本地合成夹具及单元测试，不代表投影器或 Specry 产品架构已经实现。

### 限制

- 当前没有实现操作树、数据流、影响范围查询或切片大小检查。
- 校验只覆盖本 Spike 的最小集合、记录 ID 和声明的引用字段，不是生产级 Schema 或迁移机制。
- 这些小型单文件样例不覆盖多人编辑、局部覆盖、跨文件组合或大型项目性能。

### 未验证假设

- 三类扁平记录加 ID 引用是否足以表达真实 Specry 项目，尚未验证。
- 操作的粒度、切片与操作的多对多关系，以及输入/输出引用能否充分表达数据流，均未验证。
- 全局唯一 ID 和当前字段命名只是本 Spike 的实验约定，可能随后续证据被替换。
