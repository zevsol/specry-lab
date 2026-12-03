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

## 观察结果（仓库契约）

- `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json` 要求根对象包含上述四个数组，其中 `ideas` 至少一项，其他数组可以为空。
- 既有研究基线记录的最小有效输入结果就是本夹具采用的“一个 Idea + 三个空数组”形状；其空诊断结果只表示草稿结构有效。
- 当前任务只提供输入夹具及其说明，没有新增处理原型、用户研究结果或架构决策。

## 限制

- 有效夹具是单个合成样本，不能代表真实项目分布或首次使用者的行为。
- 无效夹具只覆盖空 `statement` 这一类单字段缺陷，不证明其他无效输入或组合缺陷的处理结果。
- JSON 可解析不等于通过既有 Schema 或手写校验器，也不等于业务流程完成。
- 现有 Spike 14 单元测试只覆盖有效夹具；本任务未新增无效输入的诊断断言，也未验证真实用户能否发现、理解或完成创建流程。

## 未验证假设

- “一个 Idea + 三个空阶段数组”可能是低复杂度的首次输入起点，但它是否降低首次使用负担尚未验证；本任务没有完成率、耗时或满意度证据。

## 本地验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-valid.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/首次创建项目流程-invalid.json
```

这些命令只验证 JSON 语法并格式化输出，不验证 Schema、业务有效性或项目创建结果。
