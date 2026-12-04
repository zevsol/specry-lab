# Spike 14 UX Validation Kit

> 本目录是可替换的 Phase-0 研究原型，不是已批准的 Specry 产品流程、生产 API 或架构。夹具只使用本地合成数据，不调用外部模型、付费 API 或公网服务。

## 首次创建项目流程：有效合成夹具

夹具路径：`fixtures/首次创建项目流程-valid.json`。

该文件按 `docs/research/spike-14-ux-validation-kit/topics/首次创建项目流程.md` 中的最小有效输入构造，用于后续本地实验。“有效”仅指首个 Idea 草稿符合该研究基线的输入契约，不表示项目已创建、已确认或已落盘。

### 字段

| JSON 路径 | 类型 | 契约与本夹具取值 |
| --- | --- | --- |
| `$` | object | 仅包含 `ideas`、`architecture`、`flows`、`tasks` 四个必需数组。 |
| `$.ideas` | array | 至少一项；本最小案例只有一项。 |
| `$.ideas[0].id` | string | 最小长度 1 的合成 Idea 标识，当前为 `idea.synthetic.first-project`；它不是项目 ID。 |
| `$.ideas[0].statement` | string | 最小长度 1 的合成想法陈述；该约束不代表额外定义了 trim 或 Unicode 规范化规则。 |
| `$.architecture` | array | 必需数组；本夹具为空。 |
| `$.flows` | array | 必需数组；本夹具为空。 |
| `$.tasks` | array | 必需数组；本夹具为空。 |

每个 Idea 对象仅包含 `id` 和 `statement`，不允许额外字段。

### 字段关系

- 四个数组是根对象的同级字段，不存在嵌套包含关系。
- `id` 与 `statement` 描述同一个 Idea；本夹具中二者位于 `ideas[0]`。
- 本夹具表示一个 Idea 与三个空阶段数组的最小组合；数组之间没有 ID 引用或派生记录。
- `architecture`、`flows`、`tasks` 为空是当前输入状态，不表示系统已经生成、执行或持久化任何后续阶段。
- 该输入契约没有项目根实体、项目路径或持久化字段，不能从 Idea 的 `id` 推断项目身份或存储位置。

## 首次创建项目流程：无效合成夹具

夹具路径：`fixtures/首次创建项目流程-invalid.json`。

该文件与有效夹具的唯一差异是 `ideas[0].statement` 使用空字符串，其余字段保持不变。

### 无效字段与预期拒绝原因

| JSON 路径 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `/ideas/0/statement` | `""` | Idea 的 `statement` 必须是非空字符串；空字符串不满足最小长度 1 的输入契约。 |

依据 `docs/research/spike-14-ux-validation-kit/topics/首次创建项目流程.md` 的 A-02，预期本地校验拒绝该草稿，并在 `/ideas/0/statement` 指出 `statement` 必须是非空字符串。该预期仅描述合成草稿的结构校验，不表示项目创建、确认或落盘结果。

## 首次创建项目流程：边界合成夹具

以下两个案例只验证当前草稿校验器的边界行为，不表示项目已创建、已确认或已落盘。

| 夹具 | 边界 | 预期处理 |
| --- | --- | --- |
| `fixtures/首次创建项目流程-boundary-empty-id.json` | `/ideas/0/id` 为 `""` | 返回且只返回 `invalid_id`，路径为 `/ideas/0/id`，消息为“想法 /ideas/0 的 'id' 必须是非空字符串。”；输入保持不变。 |
| `fixtures/首次创建项目流程-boundary-unicode.json` | `id` 含中文和非 BMP 字符，`statement` 另含分解形式的组合字符序列 `e\u0301` | 返回空诊断列表；校验不修改输入，不执行 Unicode 规范化。 |

`tests/test_首次创建项目流程.py` 分别用独立测试方法精确断言上述诊断码、路径、消息、Unicode 字符和输入不变性。既有契约只规定 `minLength: 1`，没有长度上限，因此本任务不虚构上限或超限拒绝规则。

## 首次创建项目流程：稳定诊断

`src/首次创建项目流程.py` 的 `validate_document` 返回只读诊断列表；每项固定包含 `code`、RFC 6901 风格 `path` 和可操作的 `message`。诊断只描述草稿结构问题，不表示项目已创建、已确认或已落盘。

| 诊断码 | 定位 | 条件与修复方向 |
| --- | --- | --- |
| `invalid_document` | 空字符串 `""` 表示根值 | 根值不是对象；提供 JSON 对象。 |
| `missing_required_field` | 缺失的根数组或 Idea `statement` 字段路径 | 缺少必填字段；在对应路径补充字段。 |
| `invalid_collection` | 对应根数组路径 | 根字段不是数组，或 `ideas` 为空；提供数组并确保 `ideas` 至少一项。 |
| `unexpected_field` | 额外根字段或 Idea 字段路径 | 出现不允许的额外字段；移除对应字段。 |
| `missing_id` | `/ideas/<index>/id` | Idea 缺少 `id`；补充非空字符串。 |
| `invalid_id` | `/ideas/<index>/id` | Idea 的 `id` 不是非空字符串；修正该字段。 |
| `invalid_text` | `/ideas/<index>/statement` | Idea 的 `statement` 不是非空字符串；修正该字段。 |

诊断顺序固定为：先按 `ideas`、`architecture`、`flows`、`tasks` 检查根数组，再按字段名排序报告根对象的额外字段，最后按输入数组顺序检查 Idea；每个 Idea 内依次报告 `id`、`statement`，再按字段名排序报告额外字段。`tests/test_首次创建项目流程.py` 对完整诊断对象和顺序进行精确断言，包括输入对象键顺序变化时的相同结果。

## 观察结果（仓库契约与本地合成实验）

- `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json` 要求根对象包含上述四个数组，其中 `ideas` 至少一项，其他数组可以为空。
- 既有研究基线记录的最小有效输入结果就是本夹具采用的“一个 Idea + 三个空数组”形状；其空诊断结果只表示草稿结构有效。
- 当前原型提供只读的 `validate_document`；本地单元测试覆盖有效夹具、无效夹具的精确诊断，以及多缺陷输入的稳定诊断顺序。
- 任务 1.7 新增空 `id` 和 Unicode 两个边界夹具；指定 `unittest` 命令实测 `Ran 5 tests`、`OK`，其中空 `id` 的完整诊断和 Unicode 文本的空诊断、输入不变性均有独立断言。

## 限制

- 有效夹具是单个合成样本，不能代表真实项目分布或首次使用者的行为。
- 无效夹具只覆盖空 `statement` 这一类单字段缺陷，不证明其他无效输入或组合缺陷的处理结果。
- 两个新增边界案例不覆盖全部空值形态或 Unicode 样本；契约未定义最大长度，因此本任务没有虚构或验证上限规则。
- Unicode 测试只证明只读校验前后的输入对象相等，未验证后续存储、序列化或跨平台流程中的规范化行为。
- JSON 可解析不等于通过既有 Schema 或手写校验器，也不等于业务流程完成。
- 诊断测试使用固定合成输入，只证明当前校验器对这些输入返回稳定的错误码、路径、消息和顺序，未验证真实用户能否发现、理解诊断或完成创建流程。

## 未验证假设

- “一个 Idea + 三个空阶段数组”可能是低复杂度的首次输入起点，但它是否降低首次使用负担尚未验证；本任务没有完成率、耗时或满意度证据。
- 是否应接受所有非空 Unicode 字符串、是否需要在其他环节规范化，以及是否应设置长度上限，均未由本实验裁决。

## 本地验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-valid.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-invalid.json
```

这些命令只验证 JSON 语法并格式化输出，不验证 Schema、业务有效性或项目创建结果。

稳定诊断、排序与边界行为的本地验收命令：

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

该命令仅执行本地合成数据测试，不调用外部模型、付费 API 或公网服务。

## Topic 01 本地原型索引与 smoke check

本地索引入口为 `prototypes/index.html`，其中的相对链接指向 `prototypes/topic-01.html`。索引列出 `entry`、`empty`、`editing`、`invalid`、`valid`、`yaml`、`cancelled` 七个固定审阅状态及对应中文标题；这些标题只用于识别原型状态，不表示产品流程已经批准。

`tests/test_topic_01_smoke.py` 使用 Python 标准库检查相对链接目标，通过仅绑定 `127.0.0.1` 的临时 HTTP 服务请求索引和链接页面，并执行既有内联状态模型，核对七个状态的唯一标题、非空说明和可见直接入口。临时服务随测试关闭，不作为原型运行依赖；直接打开 HTML 文件也可以审阅。

在仓库根目录运行标准验收命令：

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

smoke check 的“链接可达”仅指上述本地文件解析与回环 HTTP 响应，“文案状态可识别”仅指状态标识、标题、说明和直接入口符合固定断言；两者都不证明真实用户能够发现或理解这些文案。任务 1.17 的观察、限制和未验证假设记录在 `docs/research/spike-14-ux-validation-kit/findings/topic-01-index-smoke.md`。

## 查看既有 YAML 的入口：有效合成夹具

夹具路径：`fixtures/查看既有-yaml-的入口-valid.json`。

该文件把 `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml` 的本地合成数据表示为 JSON，供后续隔离实验使用。“有效”仅指数据按 `docs/research/spike-14-ux-validation-kit/topics/查看既有-yaml-的入口.md` 整理的 Spike 01 项目契约构造，不表示已经实现文件选择、原始 YAML 展示或用户可发现的查看入口。

### 字段

| JSON 路径 | 类型 | 契约与本夹具取值 |
| --- | --- | --- |
| `$` | object | 包含 `operations`、`data_nodes`、`slices` 三个同级记录数组。 |
| `$.operations` | array | 本夹具包含一个操作记录。 |
| `$.operations[0].id` | string | 操作标识 `op.submit-order`。 |
| `$.operations[0].name` | string | 展示名称 `Submit order`，不能替代 `id` 作为引用键。 |
| `$.operations[0].parent_id` | null | 表示此合成样例中的根操作，没有父操作引用。 |
| `$.operations[0].input_ids` | array | 包含输入数据节点引用 `data.cart`。 |
| `$.operations[0].output_ids` | array | 包含输出数据节点引用 `data.order`。 |
| `$.data_nodes` | array | 包含 `data.cart` 与 `data.order` 两个记录；每个记录只有 `id` 和 `name` 字符串字段。 |
| `$.slices` | array | 按声明顺序包含 `slice.web-checkout` 与 `slice.mobile-checkout` 两个记录。 |
| `$.slices[*].id` | string | 切片的稳定标识。 |
| `$.slices[*].name` | string | 切片的展示名称，不能替代 `id` 作为引用键。 |
| `$.slices[*].operation_ids` | array | 本夹具的两个数组都包含 `op.submit-order`。 |
| `$.slices[*].line_count` | integer | 非负合成测量值，依次为 `50` 和 `12`；不是 YAML 或 JSON 文本的物理行数。 |

### 字段关系

- `operations`、`data_nodes`、`slices` 是根对象的同级数组，不存在嵌套包含关系。
- `op.submit-order.input_ids` 引用 `data_nodes` 中定义的 `data.cart`，`output_ids` 引用同一数组中定义的 `data.order`；本夹具没有缺失的数据节点引用。
- 两个切片的 `operation_ids` 都引用同一个 `op.submit-order`，表示共享操作定义，不表示创建两个操作副本。
- 所有实体 `id` 在本夹具内唯一；`op.`、`data.`、`slice.` 前缀仅用于提高合成样例的可读性。
- `slice.web-checkout.line_count` 的 `50` 是 Spike 01 默认阈值的上边界，`slice.mobile-checkout.line_count` 的 `12` 低于该阈值；任务 2.7 另用 50/51 行成对夹具和可配置阈值测试验证边界处理。
- 夹具没有文件路径、原始 YAML 文本、页面状态或入口元数据，不能从这些记录推断文件发现、选择或展示行为。

### 观察结果

- 仓库观察：来源文件 `shared-operation.yaml` 是 Spike 01 的既有合成有效夹具；其现有测试断言无诊断，并保持切片顺序 `slice.web-checkout`、`slice.mobile-checkout`。
- 本文件仅新增相同数据的 JSON 表示；本节不把来源文件的测试结论冒充为新文件已通过项目校验或查看流程验证。

### 限制

- 这是单个小型合成样本，不能代表真实项目分布、跨文件关系或大型文件行为。
- JSON 可解析不等于通过 Spike 01 项目校验，也不等于 YAML 加载、源文件不变、入口可发现或查看任务已完成。
- 本任务未新增 Topic 02 的处理实现或单元测试，未验证无效输入、诊断、边界值或真实用户行为。

### 未验证假设

- 显式本地路径可能是后续最小合成探针的起点，但它是否适合作为真实用户入口尚未验证。
- 解析后的记录与可定位诊断可能支持后续只读查看实验，但用户需要原始 YAML、解析投影还是两者并列，尚未验证。

### 本地验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-valid.json
```

该命令只验证 JSON 语法并格式化输出，不调用外部模型、付费 API 或公网服务，也不验证 Schema、项目引用关系或 UX 入口。

## 查看既有 YAML 的入口：无效合成夹具

夹具路径：`fixtures/查看既有-yaml-的入口-invalid.json`。

该文件与有效夹具的唯一差异是 `operations[0].input_ids[0]` 使用未定义的数据节点引用 `data.missing`，其余字段保持不变。

### 无效字段与预期拒绝原因

| JSON 路径 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `/operations/0/input_ids/0` | `"data.missing"` | 操作输入引用必须指向 `data_nodes` 中已定义的数据节点；当前 `data_nodes` 只有 `data.cart` 和 `data.order`，不存在 `data.missing`，因此预期拒绝该输入并定位到此引用字段。 |

依据 `spikes/spike-01-yaml-projector/loader.py:327-359` 的现有引用校验，此类缺陷对应来源实现的 `missing-reference`。这里的预期只描述 Spike 01 的项目引用契约，不提前定义后续任务的 Spike 14 稳定诊断，也不表示当前 Spike 14 加载器已经拒绝该文件。

### 观察结果

- 仓库观察：Spike 01 会检查操作 `input_ids` 中的引用是否存在于 `data_nodes`，缺失引用属于无效项目关系。
- 合成夹具观察：本文件只注入上述一个缺失引用；`data.missing` 是本地合成标识，没有对应外部文件、服务或真实项目数据。

### 限制

- 本任务只新增无效输入及预期拒绝原因，未新增或修改无效输入处理逻辑和单元测试，未观察当前 Spike 14 加载器对该文件的实际校验结果。
- JSON 可解析不等于项目引用有效，也不等于 YAML 已加载、原始文本已展示、诊断可定位或用户已完成查看任务。

### 未验证假设

- 缺失数据节点引用可能适合作为后续只读查看实验的最小无效探针，但它是否代表真实项目中的常见错误，以及用户能否理解并修复对应诊断，均未验证。

### 本地验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-invalid.json
```

该命令只验证 JSON 语法并格式化输出，不调用外部模型、付费 API 或公网服务，也不验证项目引用关系或 UX 入口。

## 查看既有 YAML 的入口：稳定诊断

`src/查看既有_yaml_的入口.py` 为当前可替换 Spike 定义以下实验性诊断码；它们沿用 Spike 01 的代码风格，但不是已批准的 Specry 生产错误码或架构契约。

| 诊断码 | 结构位置 | 条件与消息模板 |
| --- | --- | --- |
| `invalid-schema` | `$`、集合名、记录路径、引用列表或 `line_count` 路径 | 分别使用 `top level must be a mapping`、`<name> must be a list`、`record must be a mapping`、`<field> must be a list` 或 `line_count must be a non-negative integer`。 |
| `missing-id` | `<collection>[<index>].id` | 缺少 ID、ID 为 `null` 或空白字符串；消息指出对应记录路径及非空字符串 ID 要求。 |
| `invalid-id` | `<collection>[<index>].id` | ID 不是字符串；消息固定为 `ID must be a string`。 |
| `duplicate-id` | 后出现的 `<collection>[<index>].id` | 消息包含重复 ID 和首次定义的结构路径。 |
| `invalid-reference` | 具体引用或引用列表项路径 | 引用不是非空字符串；消息指出目标类型及非空字符串 ID 要求。 |
| `missing-reference` | 具体引用列表项或 `parent_id` 路径 | 引用目标未定义；消息包含缺失 ID，并在拥有者 ID 可用时包含拥有者。 |
| `slice-too-large` | `slices[<index>].line_count` | `line_count` 超过 `max_slice_lines`；消息包含实际行数、上限和可用的切片 ID。 |

诊断按 `(path, code, message)` 的字符串字典序排序，不依赖输入对象的键插入顺序；数组索引仍表示原输入中的记录位置。`source` 保存调用方给出的本地文件路径，`str(diagnostic)` 固定为 `<source>: <path>: <code>: <message>`；没有 `source` 时使用 `<input>`。当前 JSON 解析过程不建立物理行列索引，因此这些诊断的 `line` 和 `column` 均为 `None`，可定位性来自源路径和结构路径。

无效夹具精确返回一个 `missing-reference`：`path` 为 `operations[0].input_ids[0]`，`message` 为 `missing data node ID 'data.missing' referenced by 'op.submit-order'`。`tests/test_查看既有_yaml_的入口.py` 对完整 `Diagnostic` 对象、字符串位置、诊断码、多错误排序和对象键重排后的相同结果进行精确断言。

### 边界合成夹具

以下两个具名案例只验证当前 JSON 表示的只读校验行为，不表示已经实现 YAML 文件选择或用户可发现的查看入口。

| 夹具 | 边界 | 预期处理与测试断言 |
| --- | --- | --- |
| `fixtures/查看既有-yaml-的入口-boundary-empty-reference.json` | `operations[0].input_ids[0]` 为空字符串 `""` | 返回且只返回 `invalid-reference`；路径为 `operations[0].input_ids[0]`，消息固定为 `data node reference must be a non-empty string ID`，并保留来源路径；调用前后文件字节相同。 |
| `fixtures/查看既有-yaml-的入口-boundary-slice-lines.json` | 两个切片的 `line_count` 分别为 `50`、`51` | 默认 `max_slice_lines=50` 时，50 行切片无诊断，51 行切片返回且只返回一个 `slice-too-large`；路径为 `slices[1].line_count`，消息为 `slice has 51 lines; maximum is 50 for slice 'slice.mobile-checkout'`。显式 `validate_project(document, max_slice_lines=51)` 返回空诊断，输入对象保持不变。 |

阈值规则与 `spikes/spike-01-yaml-projector/loader.py:95-96`、`:246-281` 一致：上限必须是非负整数，否则抛出 `ValueError`；`line_count` 必须是非负整数，超过上限才产生 `slice-too-large`。这些是当前可替换 Spike 的实验规则，不是已批准的 Specry 生产限制。

### 观察结果

- 有效夹具仍返回空诊断并保持切片声明顺序；无效夹具返回上述一个诊断，同时保留解析后的 `document`，调用前后源文件字节相同。
- 多错误合成案例按结构路径稳定排序；仅重排 JSON 对象键不改变完整诊断元组。
- 空引用边界由 `test_empty_reference_boundary_has_precise_diagnostic` 独立断言完整诊断和源文件不变；50/51 行边界由 `test_slice_line_limit_allows_fifty_and_rejects_fifty_one` 独立断言精确诊断、阈值可配置和输入对象不变。
- 两个新增 JSON 夹具均已通过 `python -m json.tool` 本地语法检查；在仓库根目录实际运行标准 `unittest` 命令，观测结果为 `Ran 38 tests`、`OK`。测试只使用本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 限制

- 本原型读取的是既有 YAML 合成数据的 JSON 表示，不解析 YAML 语法，也不提供文件选择、原始文本展示或用户可发现的查看入口。
- 结构路径不能替代物理行列号；当前结果未证明用户能据此定位源文本。
- 文件不存在、UTF-8 或 JSON 解析失败不在本任务诊断覆盖范围内；上限实验只覆盖默认 50、相邻值 51 和显式上限 51，未覆盖其他阈值、全部 `line_count` 类型或性能边界，不能据此宣称与 Spike 01 的完整校验行为等价。
- 稳定性结论只覆盖固定合成输入及对象键重排，不代表真实项目分布、并发修改或所有错误组合。

### 未验证假设

- 错误码、结构路径和包含拥有者 ID 的消息可能有助于后续修复实验，但用户能否发现、理解并据此完成修复尚未验证。
- 字典序适合可重复测试，但是否适合作为未来界面的展示顺序尚未验证，不构成产品排序决策。
- 沿用 50 行默认上限便于与 Spike 01 做本地对照，但该值是否适合真实项目、是否应展示给用户以及如何配置，均未验证。

### 本地验收

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-boundary-empty-reference.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-boundary-slice-lines.json
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```
