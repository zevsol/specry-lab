# Spike-10 集成证据

本目录包含按主题隔离的本地有效与无效合成夹具，用于验证可离线复现的合成证据契约。本工作是可替换的 Phase-0 Spike，不代表已批准的 Specry 架构或生产 API。

## 能力与证据目录有效夹具

- 夹具路径：`fixtures/能力与证据目录-valid.json`
- 来源：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:66-115`
- 输入类型：纯 JSON 对象，不含传输层、函数或外部引用。
- 用途：为后续任务 1.3、1.4 提供有效的候选输入。

### 字段

| 字段 | 类型与约束 | 含义 |
| --- | --- | --- |
| `capabilities` | 数组，根对象唯一字段 | 目录项集合；本夹具包含两个对象，每个对象必须有下列五个字段。 |
| `capability_id` | 非空字符串，在当前数组内唯一 | 仅在当前目录内标识能力，不声明跨 Spike 的全局身份。 |
| `source_path` | 非空字符串，指向仓库相对路径 | 支撑该目录项的本地证据来源。 |
| `input_contract` | 非空字符串 | 对来源中能力输入的窄描述，不等同于完整 Schema。 |
| `output_contract` | 非空字符串 | 对来源中能力输出的窄描述，不声称覆盖未测行为。 |
| `evidence_status` | `observed` 或 `proposed` | `observed` 仅表示来源记录了本地合成观察；本夹具两项均为 `observed`。 |

### 关系

- 每个目录项将 `capability_id` 与其 `source_path`、`input_contract`、`output_contract`、`evidence_status` 绑定在一起；`source_path` 是其余描述的审查入口。
- `capability_id` 在当前 `capabilities` 数组内必须唯一；不同 Spike 的同名 ID 不自动具有共同语义。
- 各目录项彼此独立，无父子、包含或跨项引用关系；`source_path` 是仓库内文件定位符，不是运行时对象引用。
- 本夹具故意将 `spike-04.normalize-text` 放在 `spike-02.path-lint` 之前，构成逆序输入。后续候选处理器按 `capability_id` Unicode 码点升序排序时，应仅调整顺序、保留五个字段的原值；有效输入的候选输出另含 `diagnostics: []`。该排序关系尚未在本任务中实现或验证。

### 本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json
```

该命令只验证 JSON 可解析性；字段约束、引用完整性和排序行为不属于本次检查。

### 观察结果

任务 1.1 的证据基线（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:20-41`）已经给出根对象、五个必填字段和两条逆序合成目录项。本夹具沿用该案例，不新增能力事实。

### 限制

本任务只新增有效夹具和说明，不实现目录处理器、诊断、引用校验或单元测试，也不重放被引用 Spike 的历史测试。夹具仅覆盖两个有效条目，不能代表真实项目分布或非法输入行为。

### 未验证假设

`source_path` 与 `evidence_status: observed` 是否足以支持后续集成判断仍未验证；本夹具不证明证据新鲜、跨 Spike 兼容或生产批准。

## 能力与证据目录无效夹具

- 夹具路径：`fixtures/能力与证据目录-invalid.json`
- 无效字段：`capabilities[0].source_path`（数组索引从 0 开始）。
- 无效值：空字符串 `""`。
- 预期拒绝原因：候选输入契约要求每个目录项的 `source_path` 都是非空且可定位到现有文件的仓库相对路径；空字符串违反非空约束，因此应拒绝该输入。其余字段与有效夹具相同，不引入第二个故意缺陷。
- 契约来源：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:20-41`。

### 无效夹具的本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json
```

该命令只验证 JSON 可解析性，不验证字段约束或实际拒绝行为。

### 无效夹具的观察结果

无效夹具仅在 `capabilities[0].source_path` 处与有效夹具不同；上述预期拒绝原因来自候选输入契约，不是对当前处理器拒绝行为的观察。

### 无效夹具的限制

本任务不实现字段校验、稳定诊断码、错误位置或诊断排序，也不新增实际拒绝行为的单元测试；后续任务需要单独验证这些行为。

### 无效夹具的未验证假设

任务 1.6 已将该缺陷映射为 `empty_required_field`，位置为 `capabilities[0].source_path`，并由本地单元测试断言精确消息；该候选映射是否适合长期产品仍未验证，不预先批准任何生产诊断格式或完整校验规则。

## 数据格式选择矩阵有效夹具

- 夹具路径：`fixtures/数据格式选择矩阵-valid.json`
- 来源：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:66-111`
- 输入类型：纯 JSON 对象，不含传输层、函数或外部引用。
- 用途：为后续任务 2.3、2.4 提供有效的候选输入，不选择默认交换格式。

### 字段

| 字段 | 类型与约束 | 含义 |
| --- | --- | --- |
| `formats` | 数组，根对象唯一字段 | 格式证据项集合；本夹具包含两个对象，每个对象必须有下列四个字段。 |
| `format_id` | 非空字符串，在当前数组内唯一 | 仅在当前矩阵内标识格式；本夹具使用 `yaml` 和 `json`，不声明全局标准名称或版本。 |
| `source_path` | 非空字符串，指向现有文件的仓库相对路径 | 支撑该证据项的本地来源；路径存在不证明证据新鲜或完整。 |
| `input_contract` | 非空字符串 | 对来源中格式输入的窄描述，不等同于完整 Schema。 |
| `output_contract` | 非空字符串 | 对来源中处理结果的窄描述，不声称覆盖未测行为。 |

### 关系

- 每个证据项将 `format_id` 与其 `source_path`、`input_contract`、`output_contract` 绑定在一起；`source_path` 是其余描述的审查入口。
- `format_id` 在当前 `formats` 数组内必须唯一；各项彼此独立，无父子、包含、转换或跨项引用关系，`source_path` 不是运行时对象引用。
- 本夹具故意将 `yaml` 放在 `json` 之前，构成逆序输入。后续候选处理器按 `format_id` Unicode 码点升序排序时，应仅调整顺序、保留四个字段的原值；有效输入的候选输出另含 `diagnostics: []`。该排序关系尚未在本任务中实现或验证，也不表示 JSON 优于 YAML。

### 本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json
```

该命令只验证 JSON 可解析性；字段约束、引用完整性和排序行为不属于本次检查。

### 观察结果

任务 2.1 的证据基线（`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:20-41`）已经给出根对象、四个必填字段及候选处理关系；本夹具沿用同文件 A02 的两条逆序合成证据项，不新增格式事实或选择结论。

### 限制

本任务只新增有效夹具和说明，不实现矩阵处理器、诊断、引用校验或单元测试，也不重放被引用 Spike 的历史测试。夹具仅覆盖两个有效条目，不能代表真实项目分布、非法输入行为、跨格式无损往返或格式优劣。

### 未验证假设

只保留各格式的输入输出摘要并按 `format_id` 排序，是否足以支持后续格式选择仍未验证；本夹具不证明注释、键顺序、显式 ID、未决状态、Unicode、数值精度或诊断位置可以跨格式保持，也不批准任何 Specry 架构或生产 API。

## 数据格式选择矩阵无效夹具

- 夹具路径：`fixtures/数据格式选择矩阵-invalid.json`
- 无效字段：`formats[0].source_path`（数组索引从 0 开始）。
- 无效值：空字符串 `""`。
- 预期拒绝原因：候选输入契约要求每个格式证据项的 `source_path` 都是非空且可定位到现有文件的仓库相对路径；空字符串违反非空约束，因此应拒绝该输入。其余字段与有效夹具相同，不引入第二个故意缺陷。
- 契约来源：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:20-41`。

### 无效夹具的本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json
```

该命令只验证 JSON 可解析性，不验证字段约束或实际拒绝行为。

### 无效夹具的观察结果

无效夹具仅在 `formats[0].source_path` 处与有效夹具不同；上述预期拒绝原因来自候选输入契约，不是对当前处理器拒绝行为的观察。

### 无效夹具的限制

本任务不实现字段校验、稳定诊断码、错误位置或诊断排序，也不新增实际拒绝行为的单元测试；后续任务需要单独验证这些行为。

### 无效夹具的未验证假设

空 `source_path` 的拒绝应映射到何种稳定诊断码与消息仍未验证；本夹具不预先批准任何生产诊断格式或完整校验规则。
