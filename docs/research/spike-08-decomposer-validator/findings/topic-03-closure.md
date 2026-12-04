# Topic 03：Schema / validator 差异关闭记录

## 范围与结论状态

本文对应任务 3.18，核对任务 3.1–3.17 后，记录探索性 JSON Schema 与当前组合手写 validator 的差异关闭情况。路径均相对仓库根目录；表中的 `fixtures/` 相对路径均相对于 `spikes/spike-08-decomposer-validator/`。

本工作是可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、ID 命名空间、校验器分层、诊断协议、图模型或架构。“能力缺口在样本内关闭”只表示当前组合入口能在指定 fixture 上给出预期诊断；“acceptance parity 关闭”只表示同一 fixture 在两侧均为接受或均为拒绝。两者都不表示完整契约等价、诊断等价或产品决策完成，也不表示 Spike 03 原始独立 validator 已被修改。

比较入口仍为 `spikes/spike-08-decomposer-validator/src/compare_topic_03_schema_parity.py`：Schema 侧使用 `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；手写侧调用 `spikes/spike-08-decomposer-validator/src/topic_03_cross_field.py:24-30`，组合 Spike 08 全局 ID 查重与 Spike 03 的 `dangling_reference` 图检查。**acceptance parity** 只比较布尔接受状态，不比较错误码、消息、路径、诊断数量或排序是否相同。

## 仓库观察

- 当前 Schema 要求四类 unit 的 `id` 为必填的非空字符串，并在四类记录上声明 `additionalProperties: false`；它没有声明跨记录或跨集合的 ID 唯一性。现有 `uniqueItems` 只约束引用数组内部，见 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-62,64-113,158-213`。
- 当前组合手写入口只合并全局 ID 查重与图目标诊断，不执行完整 Schema，也不过滤后补齐 ID 的 `required`、`type`、`minLength` 或记录的 `additionalProperties` 结构诊断；见 `spikes/spike-08-decomposer-validator/src/topic_03_cross_field.py:16-30` 与 `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:4-31`。
- 任务 3.14 的逐项比较记录了 20 个固定个案中的 10 项接受状态一致和 10 项差异，没有把一致率解释为完整等价；见 `docs/research/spike-08-decomposer-validator/comparisons/topic-03-schema-parity.md:56-93`。
- 当前回归仍精确断言这 20 项的两侧接受状态和关键诊断，以及 6 个仅 Schema 拒绝、4 个仅手写侧拒绝的个案清单；证据为 `spikes/spike-08-decomposer-validator/tests/test_topic_03_schema_parity.py:26-126,129-203`。
- 任务 3.16 的双格式 CLI 复用同一手写组合入口；任务 3.17 的纵向实验执行其独立 fixture 内的合成 Schema、声明式图检查、迁移步骤及迁移后现有手写组合入口。二者均没有修改本记录所比较的 Schema 或手写校验语义。

这些是当前本地实现的观察，不是长期校验职责或诊断分层的批准结论。

## 合成实验方法与总体观察

2026-12-03 从仓库根目录重新调用 `compare_topic_03_schema_parity.build_report()`，读取既有 20 个固定合成个案并分别运行两侧校验。实际环境为 `jsonschema 4.19.2`，汇总为：

- `case_count: 20`，`acceptance_match_count: 10`。
- 双方共同接受 2 项：`base-valid`、`cross-field-valid`；双方共同拒绝 8 项。
- 仅 Schema 拒绝 6 项：`missing-tasks-0-id`、四个 `additional-*` 和 `type-tasks-0-id`。
- 仅手写 validator 拒绝 4 项：`duplicate-id-invalid`、`boundary-unicode`、`cross-field-invalid`、`graph-only-invalid`。
- 所有个案均由 `tests/test_topic_03_schema_parity.py:129-162` 逐项断言两侧接受状态、诊断类别与路径，并检查调用前后输入值不变；本次重放均为 `input_unchanged: true`。

可复现命令为：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_03_schema_parity.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 差异关闭判定与 fixture 证据

状态只适用于下列固定个案。“样本内一致”不表示诊断表示等价；“未关闭”表示当前 fixture 仍可直接重放接受状态或诊断覆盖差异。C1–C9 完备覆盖比较入口的 20 项输入，C10 核对后续实验是否改变原差异。

| 结论 ID | 差异或保护条件 | fixture 证据 | 本次实际观察 | 关闭判定 |
| --- | --- | --- | --- | --- |
| C1 | 唯一 ID 与有效引用图是否被误拒 | `fixtures/unit-id-全局唯一性-valid.json`；`fixtures/topic-03-cross-field-valid.json` | 两个 fixture 在 Schema 与当前组合手写 validator 下均返回零诊断 | **这两个有效保护例保持接受状态一致，不是本任务新关闭的差异。** 它们只覆盖所列最小 ID 集合和合成图。 |
| C2 | Idea、Architecture 和 Flow 的 ID 缺失 | `fixtures/mutations/topic-03.json#/mutations/0` 至 `#/mutations/2` | 三项两侧均拒绝；Schema 在现存父对象报告 `required`，手写侧分别在下游 `/architecture/0/ideaRefs/0`、`/flows/0/architectureRefs/0`、`/tasks/0/flowRefs/0` 报告 `dangling_reference` | **这三项没有接受状态差异需要关闭；结构诊断类别、路径和覆盖等价未关闭。** 共同拒绝不能解释为手写侧直接检出了缺失 ID。 |
| C3 | Task ID 缺失及从字符串改为布尔值 | `fixtures/mutations/topic-03.json#/mutations/3`、`#/mutations/11` | Schema 分别报告 `required @ /tasks/0`、`type @ /tasks/0/id`；手写侧两项均接受并返回 `[]` | **两项 acceptance parity 均未关闭。** 当前基础文档没有其他 Task 引用该 Task，查重入口又跳过缺失值和非字符串，因此不能由 C2/C5 的共同拒绝结果外推。 |
| C4 | Idea、Architecture、Flow、Task 记录上的额外属性 | `fixtures/mutations/topic-03.json#/mutations/4` 至 `#/mutations/7`（`additional-00` 至 `additional-03`） | 四项均由 Schema 以对应记录路径的 `additionalProperties` 拒绝，当前组合手写侧均接受并返回 `[]` | **四项 acceptance parity 均未关闭。** 这些结果直接显示当前组合未执行四类记录的嵌套额外属性约束。 |
| C5 | Idea、Architecture 和 Flow 的 ID 类型改变 | `fixtures/mutations/topic-03.json#/mutations/8` 至 `#/mutations/10` | 三项两侧均拒绝；Schema 在对应 `/id` 报告 `type`，手写侧只在失去目标后的下游引用字段报告 `dangling_reference` | **这三项没有接受状态差异需要关闭；结构诊断等价未关闭。** 派生图诊断不能替代 ID 类型诊断。 |
| C6 | `null` 与空字符串 ID 的重复边界 | `fixtures/unit-id-全局唯一性-boundary-null.json`；`fixtures/unit-id-全局唯一性-boundary-empty.json` | 两项两侧均拒绝。Schema 各报告 Idea 和 Task 的两项 `type` 或 `minLength`；手写侧各只报告 `/architecture/0/ideaRefs/0` 的一项 `dangling_reference` | **样本内接受状态一致；诊断集合差异未关闭。** 手写侧没有直接报告 Task ID 的 `null` 或空字符串，零重复诊断也不表示这些 ID 符合 Schema。 |
| C7 | 基线中缺少跨集合重复 ID 诊断的能力缺口 | `fixtures/unit-id-全局唯一性-invalid.json`；`fixtures/unit-id-全局唯一性-boundary-unicode.json` | 两项 Schema 均接受；当前组合手写侧均在 `/tasks/0/id` 报告一项 `duplicate_unit_id`。Unicode 例只把 Flow/Task 的精确同值报告为重复，不合并另一对 NFC 等价但原始字符串不同的 ID | **相对基线的重复 ID 诊断能力缺口，在当前组合入口和这两个 fixture 上已关闭；两项 acceptance parity 均未关闭。** 这不修改原始 Spike 03 validator，也不决定全局命名空间或 Unicode 规范化策略。 |
| C8 | 同一文档同时存在跨集合重复 ID 与两条悬空引用 | `fixtures/topic-03-cross-field-invalid.json` | Schema 接受；手写侧依次报告 `/architecture/0/ideaRefs/0` 的 `dangling_reference`、`/tasks/0/id` 的 `duplicate_unit_id`、`/tasks/1/dependsOn/0` 的 `dangling_reference` | **当前组合已检出该 fixture 声明的三项问题，但 acceptance parity 未关闭。** 它同时包含重复与图缺陷，不能拆计为两个独立 parity 差异样本。 |
| C9 | 只有两条悬空引用、所有 unit ID 保持两两不同 | `fixtures/topic-03-schema-parity-graph-invalid.json`；其相对 `fixtures/topic-03-cross-field-valid.json` 的单类差分由 `tests/test_topic_03_schema_parity.py:164-174` 断言 | Schema 接受；手写侧拒绝并报告 `/architecture/0/ideaRefs/0` 与 `/tasks/1/dependsOn/0` 两项 `dangling_reference` | **acceptance parity 未关闭。** 当前组合能检出这两个悬空目标，但图检查应属于哪一层仍是独立决策。 |
| C10 | 后续规模、CLI 和纵向实验是否已经关闭 C3/C4/C7/C8/C9 的原差异 | `fixtures/topic-03-cross-field-invalid.json`、`fixtures/topic-03-diagnostic-invalid-json.json`、`fixtures/topic-03-vertical-migration.json`，并对照 C3/C4/C7/C8/C9 的原差异 fixture | 规模实验只执行手写组合入口；CLI 只证明同一手写诊断在 JSON/文本输出中的分类、位置和退出码一致；纵向实验只证明其独立 fixture 的合成 Schema、图检查、迁移和迁移后手写校验按各自步骤通过。原差异 fixture 重放结果不变 | **未关闭上述 acceptance parity 或诊断表示差异。** 另一入口、另一格式或另一 fixture 的通过都不是原差异输入上的 parity 证据。 |

逐项机器结果由 `spikes/spike-08-decomposer-validator/tests/test_topic_03_schema_parity.py:26-162` 的 `EXPECTED` 与 `test_every_case_matches_itemized_acceptance_and_diagnostics` 共同固定；汇总和两种 `PYTHONHASHSEED` 下的 CLI 重放另由该文件 `:176-226` 验证。

## 有证据边界的结论

1. **原始“没有重复 ID 诊断”的能力缺口只在当前组合入口和 C7/C8 所列固定 fixture 上关闭。** `unit-id-全局唯一性-invalid.json`、`unit-id-全局唯一性-boundary-unicode.json` 和 `topic-03-cross-field-invalid.json` 均得到定位到重复 Task `/id` 的 `duplicate_unit_id`；C1 两个有效保护例未被误拒。该结论不追溯修改 Spike 03，也不批准全局 ID 语义。
2. **完整 Schema / validator 差异未关闭。** C3 两项和 C4 四项仍仅由 Schema 拒绝，C7 两项、C8 和 C9 仍仅由手写 validator 拒绝，任务 3.14 找到的 10 项 acceptance parity 差异全部仍可重放。C2/C5/C6 的八项共同拒绝也都有诊断类别、路径或覆盖差异，因此 10/20 只描述这组固定样本的接受状态一致数。
3. **后续规模、CLI 和纵向 fixture 没有改变上述判定。** C10 直接对照原差异输入；整体状态是“重复 ID 诊断能力在指定样本内得到补足，十个接受状态缺口及诊断等价问题仍开放”，不是“unit ID 全局唯一性主题已实现完整 Schema parity”。

## 限制

1. 证据只有比较脚本列出的 20 个固定本地合成个案及文中单独引用的诊断/纵向 fixture；未覆盖真实项目、随机输入、全部 Schema 规则、全部手写分支、重复 JSON 键或所有错误组合。
2. 主判定是接受/拒绝布尔值；没有建立 Schema keyword 与手写错误码的通用映射，也没有宣称消息、路径、诊断数量、聚合或排序协议等价。
3. 当前手写侧是 Spike 08 全局 ID 查重与 Spike 03 图目标过滤结果的本地组合，不是 Spike 03 原始 validator 的完整重放，也不是生产集成方案；本记录不声明其他 validator 或未来版本行为。
4. C3 的手写零诊断与当前基础文档没有其他 Task 引用该 Task 有关；本实验没有系统改变引用方向、依赖数量或目标位置，不能推导所有 Task ID 结构错误的处理。
5. C9 只证明当前 Schema 不执行这两个目标存在性检查而组合手写侧执行；它既不证明图检查完整，也不决定图检查应属于 Schema、独立图校验层或生产管线中的哪个阶段。
6. C10 的纵向 fixture 使用本实验自造的迁移阶段、Schema 与声明式图检查；其通过结果不能替代原差异输入的逐项比较。规模实验也不提供 Schema parity 或性能结论。
7. 输入不变性仅是调用前后 Python 值相等；本任务没有验证序列化 round-trip、对象别名、并发共享或内存行为。本机 `jsonschema 4.19.2` 之外的其他引擎、版本和平台未验证。

## 未验证假设

- 暂定 acceptance parity 是第一层关闭指标，而诊断等价单独记录；真实消费者是否要求统一错误码、路径、消息、数量和排序尚未验证。
- 暂定当前 Spike 08 全局 ID 查重与 Spike 03 图诊断的组合适合作为本 Spike 的比较基线；这种组合是否进入长期 Specry 架构尚未决定。
- 四类 unit 是否应共享全文档 ID 命名空间、是否采用原始字符串精确相等，以及 Unicode 规范化、大小写折叠和空白清理语义，均需独立决策；Schema 接受重复 ID 不表示产品应允许重复。
- 缺失或非字符串 ID 是否应由独立结构层直接诊断、是否还应继续执行图检查，以及如何避免派生诊断掩盖根因，尚未验证。
- 嵌套额外属性在手写层应如何处理仍需独立决策；四项“仅 Schema 拒绝”不自动构成已批准的实现需求。
- 引用目标存在性是否应继续作为 Schema 外的图检查，以及长期管线如何组合 Schema、唯一性与图诊断，尚未决定；C8/C9 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 未决项

1. 决定 Task 及其他 unit ID 的结构诊断责任和派生图诊断聚合方式后，用 C3 两个原 fixture 重放，不能只依赖下游引用间接拒绝。
2. 决定四类记录额外属性的契约与手写校验责任后，用 C4 四个原 fixture 重放。
3. 决定全局唯一性作用域和 ID 等价规则后，用 C7/C8 的原 fixture 及更多重复形态重放；当前样本内能力关闭不等于长期语义已选定。
4. 决定是否需要诊断映射、覆盖或排序契约，并用 C2/C5/C6 的原 fixture 验证；当前证据不支持关闭这些问题。
5. 决定 Schema 与图检查的正式分层及 parity 口径；若分层是有意的，应分别命名和验收“单引擎等价”与“组合管线有效性”，而不是隐式标记 C8/C9 为等价。

## 本次验收实际结果

2026-12-03 从仓库根目录实际运行指定命令：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

实际结果为 **`Ran 114 tests in 4.488s`**、**`OK`**，无失败、错误或跳过。114 项包含 4 项 Topic 03 Schema parity 回归，以及既有根对象、嵌套字段、unit ID、mutation、cross-field、边界组合、规模、CLI 诊断和纵向迁移测试。`4.488s` 仅为本次本地 suite 运行记录，不是性能目标或 SLA。

本任务没有修改 Schema、validator、fixture、测试、OpenSpec 产物或任务勾选状态；新增内容仅为本关闭记录。所有实验使用本地合成数据，没有调用外部模型、付费 API 或公网服务。
