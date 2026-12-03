# Topic 04：Schema / validator 差异关闭记录

## 范围与结论状态

本文对应任务 4.18，核对任务 4.1–4.17 后，记录探索性 JSON Schema 与当前组合手写 validator 的差异关闭情况。路径均相对仓库根目录；表中的 `fixtures/` 相对路径均相对于 `spikes/spike-08-decomposer-validator/`。

本工作是可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、引用解析方式、校验器分层、诊断协议、图模型或架构。“acceptance parity 关闭”只表示同一 fixture 在两侧均为接受或均为拒绝；“目标检查能力有效”只表示当前组合入口能在指定 fixture 上给出预期目标诊断。两者都不表示完整契约等价、诊断等价或产品决策完成，也不表示 Spike 03 原始独立 validator 已被修改。

比较入口仍为 `spikes/spike-08-decomposer-validator/src/compare_topic_04_schema_parity.py`：Schema 侧使用 `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；手写侧调用 `spikes/spike-08-decomposer-validator/src/topic_04_cross_field.py:26-32`，组合 Spike 08 三类内部来源引用检查与 Spike 03 的 Task `dependsOn` 目标诊断。**acceptance parity** 只比较布尔接受状态，不比较错误码、消息、路径、诊断数量或排序；手写侧异常另记为 `valid: null`，不算拒绝或 parity。

## 仓库观察

- 当前 Schema 要求 Architecture、Flow 和 Task 的来源引用字段为必填数组，并在三类 unit 记录上声明 `additionalProperties: false`；它约束引用值形状，但不比较引用值与目标集合中的 ID，见 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-62,80-113,158-214`。
- 当前组合手写入口只合并三类来源引用检查与 Task 依赖目标诊断，不执行完整 Schema，也不过滤后补齐来源字段的 `required`、引用容器的 `type` 或记录的 `additionalProperties` 结构诊断；见 `spikes/spike-08-decomposer-validator/src/topic_04_cross_field.py:16-32`。
- 来源引用入口用 `record.get(field, [])` 取得字段并直接 `enumerate`，缺失字段被当作空数组，字段容器本身没有类型守卫；字符串和对象会被迭代，数字会触发 Python 异常，见 `spikes/spike-08-decomposer-validator/src/引用目标存在性.py:26-31`。
- 任务 4.14 的逐项比较记录了 16 个固定个案中的 6 项接受状态一致、9 项明确接受状态差异和 1 项手写侧异常，没有把 6/16 解释为完整等价；见 `docs/research/spike-08-decomposer-validator/comparisons/topic-04-schema-parity.md:56-77`。
- 当前回归仍精确断言这 16 项的两侧接受状态、关键诊断和异常，以及 6 个仅 Schema 拒绝、3 个仅手写侧拒绝和 1 个异常个案清单；证据为 `spikes/spike-08-decomposer-validator/tests/test_topic_04_schema_parity.py:30-106,109-205`。
- 任务 4.16 的双格式 CLI 复用同一手写组合入口；任务 4.17 的纵向实验执行其独立 fixture 内的合成 Schema、声明式图检查、迁移步骤及迁移后现有手写组合入口。二者均没有修改本记录所比较的 Schema 或手写校验语义。

这些是当前本地实现的观察，不是长期校验职责或诊断分层的批准结论。

## 合成实验方法与总体观察

2026-12-03 从仓库根目录重新执行 `compare_topic_04_schema_parity.py`，读取既有 16 个固定合成个案并分别运行两侧校验。实际环境为 `jsonschema 4.19.2`，汇总为：

- `case_count: 16`，`acceptance_match_count: 6`。
- 双方共同接受 2 项：`base-valid`、`cross-field-valid`；双方共同拒绝 4 项。
- 仅 Schema 拒绝 6 项：三个 `missing-*` 和三个 `additional-*`。
- 仅手写 validator 拒绝 3 项：`target-missing-invalid`、`boundary-unicode`、`cross-field-invalid`。
- 手写侧异常 1 项：`type-flows-0-architectureRefs`，实际为 `TypeError: 'int' object is not iterable`。
- 所有个案均由 `tests/test_topic_04_schema_parity.py:109-145` 逐项断言两侧接受状态、诊断类别与路径，并检查调用前后输入值不变；本次重放均为 `input_unchanged: true`。

可复现命令为：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_04_schema_parity.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 差异关闭判定与 fixture 证据

状态只适用于下列固定个案。“样本内一致”不表示诊断表示等价；“未关闭”表示当前 fixture 仍可直接重放接受状态差异、异常或诊断覆盖差异。C1–C9 完备覆盖比较入口的 16 项输入，C10 核对后续实验是否改变原差异。

| 结论 ID | 差异或保护条件 | fixture 证据 | 本次实际观察 | 关闭判定 |
| --- | --- | --- | --- | --- |
| C1 | 有效来源引用与有效 Task 前向依赖是否被误拒 | `fixtures/引用目标存在性-valid.json`；`fixtures/topic-04-cross-field-valid.json` | 两个 fixture 在 Schema 与当前组合手写 validator 下均返回零诊断 | **这两个有效保护例保持接受状态一致，不是本任务新关闭的差异。** 它们只覆盖所列最小来源引用和含两个 Task 的合成图。 |
| C2 | Architecture、Flow 和 Task 的来源引用数组缺失 | `fixtures/mutations/topic-04.json#/mutations/0` 至 `#/mutations/2` | 三项均由 Schema 以对应父对象的 `required` 拒绝；手写侧均接受并返回 `[]` | **三项 acceptance parity 均未关闭。** 当前 `record.get(field, [])` 把缺失字段当作空数组，不能由其他缺失目标案例的共同诊断外推。 |
| C3 | Architecture、Flow 和 Task 记录上的额外属性 | `fixtures/mutations/topic-04.json#/mutations/3` 至 `#/mutations/5`（`additional-00` 至 `additional-02`） | 三项均由 Schema 以对应记录路径的 `additionalProperties` 拒绝，当前组合手写侧均接受并返回 `[]` | **三项 acceptance parity 均未关闭。** 这些结果直接显示当前组合未执行三类记录的嵌套额外属性约束。 |
| C4 | 来源引用容器从数组改为字符串或对象 | `fixtures/mutations/topic-04.json#/mutations/6`、`#/mutations/8` | 两项两侧均拒绝；Schema 在对应引用字段报告一项 `type`，手写侧把字符串逐字符迭代并报告 23 项 `dangling_reference`，或把对象键当作引用并报告一项 `dangling_reference @ /tasks/0/flowRefs/0` | **这两项没有接受状态差异需要关闭；容器形状处理及诊断类别、数量和路径等价未关闭。** 派生目标诊断不能替代容器类型诊断。 |
| C5 | Flow 来源引用容器从数组改为数字 | `fixtures/mutations/topic-04.json#/mutations/7` | Schema 报告 `type @ /flows/0/architectureRefs`；手写侧抛出 `TypeError: 'int' object is not iterable`，比较报告 `valid: null` 且没有诊断 | **未关闭。** 该 fixture 没有可比的手写接受/拒绝结果；把异常记录为 `handwritten_errors` 不等于已提供稳定诊断。 |
| C6 | `null` 与空字符串引用值边界 | `fixtures/引用目标存在性-boundary-null.json`；`fixtures/引用目标存在性-boundary-empty.json` | 两项两侧均拒绝且实例路径相同；Schema 分别报告 `type`、`minLength`，手写侧均报告 `invalid_reference` | **样本内接受状态一致；诊断分类等价未关闭。** 两项都只覆盖一个引用元素，不证明其他无效值或其他字段的诊断一致。 |
| C7 | 结构有效但 Idea 来源目标不存在 | `fixtures/引用目标存在性-invalid.json` | Schema 接受并返回 `[]`；手写侧拒绝并在 `/architecture/0/ideaRefs/0` 报告一项 `dangling_reference` | **当前组合的目标检查能力在该 fixture 上有效，但 acceptance parity 未关闭。** 这不是本任务新关闭的能力缺口，也不决定目标检查应属于哪一层。 |
| C8 | NFC 目标与原始不同但 NFC 等价的 NFD 引用 | `fixtures/引用目标存在性-boundary-unicode.json` | Schema 接受两个形状有效的字符串；手写侧精确命中首项 NFC 引用，只在 `/architecture/0/ideaRefs/1` 对 NFD 引用报告 `dangling_reference` | **acceptance parity 未关闭。** 当前原始字符串精确比较可重放，但是否规范化及采用何种规范化仍是独立决策。 |
| C9 | 同一文档同时存在 Idea 来源目标与 Task 依赖目标缺失 | `fixtures/topic-04-cross-field-invalid.json` | Schema 接受；手写侧依次报告 `/architecture/0/ideaRefs/0` 与 `/tasks/1/dependsOn/0` 两项 `dangling_reference` | **当前组合已检出该 fixture 声明的两个缺失目标，但 acceptance parity 未关闭。** 该例同时包含两类目标缺陷，不能拆计为两个独立 parity 样本。 |
| C10 | 后续边界、规模、CLI 和纵向实验是否已经关闭 C2–C5、C7–C9 的原差异 | `fixtures/topic-04-cross-field-valid.json`（边界组合输入）；`fixtures/topic-04-cross-field-invalid.json` 与 `fixtures/topic-04-diagnostic-invalid-json.json`（CLI）；`fixtures/topic-04-vertical-migration.json`；规模脚本另有本地生成输入；并对照 C2–C5、C7–C9 的原差异 fixture | 边界与规模实验只执行手写组合入口；CLI 只证明同一手写诊断在 JSON/文本输出中的分类、位置和退出码一致；纵向实验只证明其独立 fixture 的合成 Schema、图检查、迁移和迁移后手写校验按各自步骤通过。原差异 fixture 重放结果不变 | **未关闭上述 acceptance parity、异常或诊断表示差异。** 另一入口、另一格式、另一规模或另一 fixture 的通过都不是原差异输入上的 parity 证据。 |

逐项机器结果由 `spikes/spike-08-decomposer-validator/tests/test_topic_04_schema_parity.py:30-145` 的 `EXPECTED` 与 `test_every_case_matches_itemized_acceptance_and_diagnostics` 共同固定；9 个 mutation 的来源指针、声明路径和完整文档对应由该文件 `:147-166` 验证，汇总和两种 `PYTHONHASHSEED` 下的 CLI 重放由 `:168-228` 验证。

## 有证据边界的结论

1. **当前组合入口的目标检查能力只在 C7/C9 所列固定 fixture 上得到直接支持。** `引用目标存在性-invalid.json` 得到一个定位到 Idea 来源引用的 `dangling_reference`，`topic-04-cross-field-invalid.json` 得到来源引用与 Task 依赖两项目标诊断；C1 两个有效保护例未被误拒。该结论不表示这些能力由本任务新增，也不批准目标解析或校验分层。
2. **完整 Schema / validator 差异未关闭。** C2 三项和 C3 三项仍仅由 Schema 拒绝，C7、C8、C9 仍仅由手写 validator 拒绝，C5 仍因手写侧异常而没有可比校验结果。任务 4.14 找到的 9 项明确接受状态差异全部仍可重放，异常也仍可重放。
3. **6/16 的 acceptance parity 不表示诊断等价。** C1 是共同接受；C4 两项和 C6 两项虽共同拒绝，但诊断类别、数量或路径不同。C4 的字符串/对象迭代和 C5 的数字异常还表明，当前手写入口没有统一处理非数组引用容器。
4. **后续边界、规模、CLI 和纵向 fixture 没有改变上述判定。** C10 直接对照原差异输入；整体状态是“指定样本内的目标检查可重放，九个接受状态缺口、一个异常及诊断等价问题仍开放”，不是“引用目标存在性主题已实现完整 Schema parity”。

## 限制

1. 证据只有比较脚本列出的 16 个固定本地合成个案及文中单独引用的边界、诊断和纵向 fixture；未覆盖真实项目、随机输入、全部 Schema 规则、全部手写分支、重复 JSON 键或所有错误组合。
2. 主判定是接受/拒绝布尔值，异常另列；没有建立 Schema keyword 与手写错误码的通用映射，也没有宣称消息、路径、诊断数量、聚合或排序协议等价。
3. `valid: null` 与 `handwritten_errors` 是比较 harness 的观察约定，不是新增 validator 诊断码或生产错误契约；数字异常消息来自当前 Python 环境，未定义为跨版本稳定文本。
4. 当前手写侧是 Spike 08 来源引用检查与 Spike 03 Task 依赖目标过滤结果的本地组合，不是 Spike 03 原始 validator 的完整重放，也不是生产集成方案；本记录不声明其他 validator 或未来版本行为。
5. C7/C9 只证明当前 Schema 不执行这些目标存在性检查而组合手写侧执行；它们既不证明图检查完整，也不决定图检查应属于 Schema、独立图校验层或生产管线中的哪个阶段。
6. C8 只覆盖一对 NFC 等价的原始字符串；没有验证 NFKC/NFKD、大小写折叠、空白清理、不可见字符或真实 ID 分布，也没有据此选择长期 ID 等价规则。
7. C10 的纵向 fixture 使用本实验自造的迁移阶段、Schema 与声明式图检查；其通过结果不能替代原差异输入的逐项比较。边界和规模实验也不提供 Schema parity、容量、性能或 SLA 结论。
8. 输入不变性仅是调用前后 Python 值相等；本任务没有验证序列化 round-trip、对象别名、并发共享或内存行为。本机 `jsonschema 4.19.2` 之外的其他引擎、版本和平台未验证。

## 未验证假设

- 暂定 acceptance parity 是第一层关闭指标，异常和诊断等价单独记录；真实消费者是否要求统一错误码、路径、消息、数量、排序及异常协议尚未验证。
- 暂定当前 Spike 08 来源引用检查与 Spike 03 Task 依赖目标诊断的组合适合作为本 Spike 的比较基线；这种组合是否进入长期 Specry 架构尚未决定。
- 缺失引用字段、额外属性和非数组容器应由哪一层诊断，以及遇到容器类型错误后是否继续图检查，均需独立决策；本记录没有提出或实施生产修复方案。
- 字符串或对象被意外迭代后产生的 `dangling_reference` 应被抑制、替换还是与其他诊断聚合，尚未验证；这些派生诊断不构成目标存在性结论。
- 三类来源引用和 Task 依赖是否必须指向当前预期阶段、是否采用原始字符串精确相等，以及 Unicode 规范化、大小写折叠和空白清理语义，均需独立决策。
- 引用目标存在性是否应继续作为 Schema 外的图检查，以及长期管线如何组合 Schema 与图诊断，尚未决定；C7/C9 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 未决项

1. 决定三个来源引用字段的结构诊断责任后，用 C2 三个原 fixture 重放；当前缺失字段被当作空数组，不能视为长期契约决定。
2. 决定三类记录额外属性的契约与手写校验责任后，用 C3 三个原 fixture 重放。
3. 决定非数组引用容器的类型检查、诊断及异常边界后，用 C4/C5 三个原 fixture 重放，不能只以共同拒绝作为关闭条件。
4. 决定目标集合作用域和 ID 等价规则后，用 C7–C9 的原 fixture 及更多目标形态重放；当前样本内目标检查能力不等于长期语义已选定。
5. 决定是否需要诊断映射、覆盖、聚合或排序契约，并用 C4/C6 的原 fixture 验证；当前证据不支持关闭这些问题。
6. 决定 Schema 与图检查的正式分层及 parity 口径；若分层是有意的，应分别命名和验收“单引擎等价”与“组合管线有效性”，而不是隐式标记 C7/C9 为等价。

## 本次验收实际结果

2026-12-03 从仓库根目录实际运行指定命令：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

实际结果为 **`Ran 154 tests in 5.456s`**、**`OK`**，无失败、错误或跳过。154 项包含 4 项 Topic 04 Schema parity 回归，以及既有根对象、嵌套字段、unit ID、引用目标、mutation、cross-field、边界组合、规模、CLI 诊断和纵向迁移测试。`5.456s` 仅为本次本地 suite 运行记录，不是性能目标或 SLA。

本任务没有修改 Schema、validator、fixture、测试、OpenSpec 产物或任务勾选状态；新增内容仅为本关闭记录。所有实验使用本地合成数据，没有调用外部模型、付费 API 或公网服务。
