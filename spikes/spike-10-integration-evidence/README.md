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

## 身份和引用键交接有效夹具

- 夹具路径：`fixtures/身份和引用键交接-valid.json`
- 来源：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43,71-120`
- 输入类型：纯 JSON 对象，不含传输层、函数或外部引用。
- 用途：为后续任务 3.3、3.4 提供有效的候选输入，不建立跨 Spike 身份映射。

### 字段

| 字段 | 类型与约束 | 含义 |
| --- | --- | --- |
| `handoffs` | 数组，根对象唯一字段 | 显式引用交接记录集合；本夹具包含两个对象，每个对象必须有下列五个字段。 |
| `handoff_id` | 非空字符串，在本次输入中唯一 | 仅在当前交接表内标识记录并用于排序，不代表跨 Spike 全局身份。 |
| `source_path` | 非空字符串，指向现有文件的仓库相对路径 | 支撑该记录的可审查来源；路径存在不证明证据新鲜、完整或引用已解析。 |
| `source_id` | 非空字符串 | 来源中发起引用的对象 ID，保留原值，不做大小写或 Unicode 归一化。 |
| `reference_key` | 非空字符串 | 来源特定的引用位置；当前仅作不透明键保留，不宣称 JSON Pointer 与数组下标语法等价。 |
| `target_id` | 非空字符串 | 该引用声明的目标 ID 原值；字段存在不证明目标存在，也不表示不同来源中的同值 ID 是同一实体。 |

### 关系

- 每条记录将 `handoff_id` 与 `source_path`、`source_id`、`reference_key`、`target_id` 绑定；`source_path` 是审查入口，不是运行时对象引用。
- `handoff_id` 在当前 `handoffs` 数组内必须唯一；`source_id` 与 `target_id` 只保留各来源内部的显式引用关系，不能据此推断跨 Spike 身份等价。
- 两条记录彼此独立，无父子、包含或互相映射关系；`reference_key` 分别定位 `/tasks/0/flowRefs/0` 与 `slices[0].operation_ids[0]`，两种位置语法不在本任务中转换或统一。
- 本夹具故意将 `spike-03.task-to-flow` 放在 `spike-01.slice-to-operation` 之前，构成逆序输入。后续候选处理器按 `handoff_id` Unicode 码点升序排序时，应仅调整顺序、保留五个字段的原值；有效输入的候选输出另含 `diagnostics: []`。该排序关系尚未在本任务中实现或验证，也不生成规范 ID、映射方向或解析状态。

### 本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json
```

该命令只验证 JSON 可解析性；字段约束、来源路径、引用完整性和排序行为不属于本次检查。

### 观察结果

任务 3.1 的证据基线 A02（`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:71-120`）已经给出两条逆序合成交接记录及候选输出。本夹具原样沿用该输入；两条来源路径可在本地定位，其值分别对应来源中的 Task 到 Flow、Slice 到 Operation 显式引用，不新增身份事实或跨 Spike 映射结论。

### 限制

本任务只新增有效夹具和说明，不实现交接表处理器、诊断、引用解析或单元测试，也不重放被引用 Spike 的历史测试。夹具仅覆盖两个有效条目，不能代表真实项目分布、非法输入行为、ID 生命周期或目标存在性检查。

### 未验证假设

五字段交接表是否足以支持后续证据索引，以及将 `reference_key` 作为不透明字符串是否足以支持改名、失效追踪和跨格式交接，均未验证；本夹具不证明跨 Spike 兼容，也不批准任何 Specry 架构、生产 API 或全局身份模型。

## 身份和引用键交接无效夹具

- 夹具路径：`fixtures/身份和引用键交接-invalid.json`
- 无效字段：`handoffs[0].target_id`（数组索引从 0 开始）。
- 无效值：空字符串 `""`。
- 预期拒绝原因：候选输入契约要求每条交接记录的 `target_id` 都是非空字符串；空字符串违反非空约束，不能表示目标 ID 为未知或目标已经解析，因此应拒绝该输入。其余字段与有效夹具相同，不引入第二个故意缺陷。
- 契约来源：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43`。

### 无效夹具的本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json
```

该命令只验证 JSON 可解析性，不验证字段约束或实际拒绝行为。

### 无效夹具的观察结果

任务 3.6 已将空 `target_id` 映射为 `empty_required_field`，位置为 `handoffs[0].target_id`，精确消息为 `handoffs[0].target_id: required field must not be empty.`。重复非空 `handoff_id` 映射为 `duplicate_handoff_id`，其位置指向后出现的字段，消息同时给出首次声明位置。诊断按 `(location, code, message)` 字典序排序；存在诊断时返回 `handoffs: []`。`tests/test_身份和引用键交接.py` 断言上述精确结果，并以重复 ID 与空 `source_path` 的混合合成输入验证稳定排序和重复调用一致性。

### 无效夹具的限制

当前只覆盖空字符串和重复非空 `handoff_id`，未验证缺失字段、错误类型、纯空白字符串、来源路径不存在、目标存在性、跨 Spike 身份等价或引用解析。位置按字符串参与排序，不承诺两位数以上数组索引的数值自然顺序。

### 无效夹具的未验证假设

这些诊断码和消息仅是本 Spike 由测试固定的候选契约；是否适合长期产品、本地化、机器消费者或全局身份模型仍未验证，不构成 Specry 生产诊断标准或架构批准。完整契约与证据边界见 `docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md`。

## 校验与路径检查流水线有效夹具

- 夹具路径：`fixtures/校验与路径检查流水线-valid.json`
- 来源：`docs/research/spike-10-integration-evidence/topics/校验与路径检查流水线.md:21-43,75-131`
- 输入类型：纯 JSON 对象，不含传输层、函数、外部引用或真实文件系统位置。
- 用途：为后续任务 4.3、4.4 提供结构有效的候选组合请求；这里的“有效”指字段形状符合基线候选输入契约且路径采用相对 POSIX 形状，不表示文档校验和路径规则均返回空诊断。

### 字段

| 字段 | 类型与约束 | 含义 |
| --- | --- | --- |
| `document` | 对象，包含 `ideas`、`architecture`、`flows`、`tasks` 四个数组 | 文档校验阶段的原始输入；后续候选处理器应保持其原值，不注入路径检查结果。 |
| `document.ideas` | 数组；本夹具含一个带 `id`、`statement` 的合成想法 | `id` 故意为空字符串，`statement` 为“合成想法”，用于形成基线 A02 的文档诊断候选预言。 |
| `document.architecture`、`document.flows`、`document.tasks` | 数组；本夹具均为空数组 | 提供候选文档契约要求的其余集合，不声明额外架构、流程或任务事实。 |
| `entries` | 数组；每项含字符串 `path` 和字符串 `identifier` | 路径检查阶段的纯数据输入；本夹具只有一项，后续可适配为路径检查器的条目。 |
| `entries[0].path` | 非空字符串；本夹具为符合相对 POSIX 形状的 `alpha/four` | 路径规则作用的字符串；其 10 个 Unicode 码点用于触发候选长度诊断，不代表真实文件位置或安全校验结果。 |
| `entries[0].identifier` | 字符串；本夹具为 `SK-1` | 与 `path` 同属一个条目；该值故意不完全匹配来源规则的 `SK-[0-9]{2}`，用于形成 `PL001` 候选预言。 |
| `max_path_length` | 可省略或为 `null`、整数；本夹具为 `9` | 原样控制 Unicode 码点长度规则；本值小于 `alpha/four` 的长度，用于形成 `PL003` 候选预言。 |
| `ambiguous_names` | 可省略的字符串数组；本夹具为空数组 | 原样提供人工语义复核名称集合；空数组不配置任何名称，不推断名称语义。 |

### 关系

- `document` 与 `entries` 是两个独立阶段的输入；候选处理器按基线先收集文档诊断，再独立收集路径诊断，文档存在诊断不跳过路径阶段。本任务不实现或运行该处理器。
- 每个 `entries` 项将 `path` 与 `identifier` 绑定；`max_path_length` 作用于条目的路径长度，`ambiguous_names` 用于精确末级名称匹配，二者都不是 `document` 的字段或跨阶段引用。
- 按基线 A02 推导的候选预期是：`document_diagnostics` 含 `/ideas/0/id` 的 `invalid_id`，`path_diagnostics` 依次含 `PL001`、`PL003`；两组诊断保留各自字段和位置语义，不合并为统一错误码或整体通过状态。这些是由来源窄行为推导的预期，不是本任务观察到的处理结果。
- 夹具只包含输入，不内嵌预期输出；输入处理前后深比较相等、路径诊断顺序及完整输出相等性留待后续测试验证。

### 本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-valid.json
```

该命令只验证 JSON 可解析性，不验证候选字段约束、诊断内容、阶段执行顺序或输入不可变性。

### 观察结果

任务 4.1 的证据基线 A02 已给出上述完整输入及候选输出；本夹具原样沿用其输入，不新增文档、路径或组合行为事实。基线中的仓库行为来自源码和测试的静态核对，本任务没有重放被引用 Spike 的历史测试。

### 限制

本任务只新增有效请求夹具和说明，不实现组合处理器、诊断、路径安全校验或单元测试，也不创建无效夹具。单个合成条目不能代表真实项目分布、任意路径形状、文件系统行为、失败传播策略或交付批准。

### 未验证假设

四个根字段是否足以重放两个来源函数的窄行为、无条件执行两个阶段并分组保留诊断是否适合长期交接，均未验证；本夹具不证明跨 Spike 兼容、路径安全或整体通过语义，也不批准任何 Specry 架构、生产 API 或统一诊断标准。

## 校验与路径检查流水线无效夹具

- 夹具路径：`fixtures/校验与路径检查流水线-invalid.json`
- 无效字段：`entries[0].path`（数组索引从 0 开始）。
- 无效值：空字符串 `""`。
- 预期拒绝原因：候选输入契约要求每个条目的 `path` 都是非空字符串，且有效合成数据采用相对 POSIX 形状；空字符串违反非空约束，不能表示有效的相对路径，因此应在适配为 `PurePosixPath` 前拒绝该输入。其余字段与有效夹具相同；其中故意保留的文档 ID、标识格式和路径长度诊断触发值不是本次新增的结构缺陷。
- 契约来源：`docs/research/spike-10-integration-evidence/topics/校验与路径检查流水线.md:21-32`。

### 无效夹具的本地解析检查

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-10-integration-evidence/fixtures/校验与路径检查流水线-invalid.json
```

该命令只验证 JSON 可解析性，不验证字段约束、实际拒绝行为或诊断内容。

### 无效夹具的观察结果

无效夹具仅在 `entries[0].path` 处与有效夹具不同。任务 4.6 已将空 `path` 映射为 `request_diagnostics` 中的 `empty_required_field`，位置为 `entries[0].path`，精确消息为 `entries[0].path: required field must not be empty.`；存在结构诊断时，文档和路径诊断数组均为空。`tests/test_校验与路径检查流水线.py` 断言上述完整结果，并以两个空 `path` 验证诊断按 `(location, code, message)` 排序及重复调用结果一致。

### 无效夹具的限制

当前只覆盖空字符串 `path`，未验证缺失字段、`null`、非字符串、纯空白字符串或其他请求结构错误。结构诊断触发时不调用文档校验器和路径检查器；本夹具也不验证绝对路径、路径穿越、真实文件系统或跨 Spike 兼容行为。

### 无效夹具的未验证假设

新增 `request_diagnostics` 分组、在路径适配前拒绝空 `path` 以及当前排序方式都是本 Spike 的候选契约；其长期接口语义、调用方兼容性和本地化需求仍未验证，不预先批准任何 Specry 生产诊断格式、路径安全政策或架构。
