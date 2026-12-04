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
