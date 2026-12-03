# Topic 02：Schema / validator 差异关闭记录

## 范围与结论状态

本文对应任务 2.18，核对任务 2.1–2.17 后，记录探索性 JSON Schema 与当前组合手写 validator 的差异关闭情况。路径均相对仓库根目录；表中的 `fixtures/` 相对路径均相对于 `spikes/spike-08-decomposer-validator/`。

本工作是可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、校验器分层、诊断协议、图模型或架构。这里的“关闭”只表示指定本地合成 fixture 在指定比较入口下的接受/拒绝差异不再出现，不表示完整契约等价、诊断等价或产品决策完成。

比较入口仍为 `spikes/spike-08-decomposer-validator/src/compare_topic_02_schema_parity.py`：Schema 侧使用 `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；手写侧调用 `spikes/spike-08-decomposer-validator/src/topic_02_cross_field.py:24-30`，依次组合 Spike 08 嵌套检查与 Spike 03 的 `dangling_reference` 图检查。**acceptance parity** 只比较布尔接受状态，不比较错误码、消息、路径、诊断数量或排序是否相同。

## 仓库观察

- 任务 2.14 的逐项比较记录了 24 个固定个案中的 14 项接受状态一致和 10 项差异，没有把一致率解释为完整等价；见 `docs/research/spike-08-decomposer-validator/comparisons/topic-02-schema-parity.md:56-97`。
- 当前手写原型检查根数组、记录必填字段、Assertion 对象及其两个文本字段，但没有执行嵌套 `additionalProperties: false`、所有记录字段的值类型或空 `assertions` 的 `minItems: 1`；见 `spikes/spike-08-decomposer-validator/src/嵌套必填字段.py:35-93,96-138`。
- 基线中的 Spike 03 validator 已检查部分嵌套必填字段，并对缺失或空 `assertions` 返回诊断；见 `docs/research/spike-08-decomposer-validator/topics/嵌套必填字段.md:20-25,50-54`。因此本文的差异判定只针对上述 Topic 02 组合入口，不把它描述成所有手写 validator 的共同行为。
- 当前回归仍精确断言五个嵌套额外属性、三个非断言字段类型及空断言数组仅被 Schema 拒绝，图目标案例仅被手写侧拒绝；证据为 `spikes/spike-08-decomposer-validator/tests/test_topic_02_schema_parity.py:58-96,116-139`。
- 任务 2.16 的双格式 CLI 复用同一手写组合入口；任务 2.17 的纵向实验执行其 fixture 内的合成 Schema、声明式图检查、迁移步骤及迁移后现有手写组合入口。二者均没有修改本记录所比较的 Schema 或手写校验语义。

这些是本地仓库当前实现的观察，不是长期校验分层的批准结论。

## 合成实验方法与总体观察

2026-12-03 从仓库根目录重新执行 `compare_topic_02_schema_parity.py`，读取既有 24 个固定合成个案并分别运行两侧校验。实际环境为 `jsonschema 4.19.2`，汇总为：

- `case_count: 24`，`acceptance_match_count: 14`。
- 双方共同接受 3 项：`base-valid`、`boundary-unicode`、`cross-field-valid`。
- 双方共同拒绝 11 项；仅 Schema 拒绝 9 项；仅手写 validator 拒绝 `graph-only-invalid` 1 项。
- 所有个案均由 `tests/test_topic_02_schema_parity.py:26-176` 逐项断言两侧接受状态、诊断类别与路径，并检查调用前后输入值不变；本次重放均为 `input_unchanged: true`。

可复现命令为：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_02_schema_parity.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 差异关闭判定与 fixture 证据

状态只适用于下列固定个案。“样本内一致”不表示诊断表示等价；“未关闭”表示当前 fixture 仍可直接重放接受状态或诊断覆盖差异。C1–C8 完备覆盖比较入口的 24 项输入，C9 核对后续实验是否改变原差异。

| 结论 ID | 差异或保护条件 | fixture 证据 | 本次实际观察 | 关闭判定 |
| --- | --- | --- | --- | --- |
| C1 | 五个记录或嵌套必填字段缺失，以及既有深层缺失保护例 | `fixtures/mutations/topic-02.json#/mutations/0` 至 `#/mutations/4`；`fixtures/嵌套必填字段-invalid.json` | 六项两侧均拒绝。Schema 在现存父对象报告 `required`；手写侧在缺失属性路径报告 `missing_required_field`，缺少 `assertions` 时使用 `missing_acceptance_assertions` | **这些个案没有接受状态差异需要关闭；诊断码及路径等价未关闭。** 既有深层缺失例与 mutation 4 语义重复，不构成新的缺陷类别。 |
| C2 | Idea、Architecture、Flow、Task 和第二层 Assertion 的嵌套额外属性 | `fixtures/mutations/topic-02.json#/mutations/5` 至 `#/mutations/9`（`additional-00` 至 `additional-04`） | 五项均由 Schema 以对应对象路径的 `additionalProperties` 拒绝，当前组合手写侧均接受并返回 `[]` | **未关闭。** 这五例仍直接显示当前手写子集未执行相应嵌套额外属性约束。 |
| C3 | Idea 文本、Architecture 引用数组和 Flow 文本的类型改变 | `fixtures/mutations/topic-02.json#/mutations/10` 至 `#/mutations/12` | Schema 分别在 `/ideas/0/statement`、`/architecture/0/ideaRefs`、`/flows/0/description` 报告 `type`；手写侧三项均接受并返回 `[]` | **未关闭。** 不能由 C4 的断言字段类型检查外推到这些记录字段。 |
| C4 | 断言数组及深层文本的类型、`null` 和空字符串边界 | `fixtures/mutations/topic-02.json#/mutations/13` 至 `#/mutations/14`；`fixtures/嵌套必填字段-boundary-null.json`；`fixtures/嵌套必填字段-boundary-empty.json` | 四项两侧均拒绝。Schema 分别报告 `type`、`type`、`type`、`minLength`；手写侧分别报告 `invalid_assertions` 或 `invalid_text`，路径与对应字段一致 | **样本内接受状态一致；诊断分类等价未关闭。** 这些结果只覆盖断言容器和两个深层文本字段。 |
| C5 | `tasks[].assertions.minItems: 1` 是否由当前组合手写侧执行 | `fixtures/topic-02-schema-parity-empty-assertions.json`；其相对共同有效例仅把 `/tasks/0/assertions` 改为 `[]` 的构造由 `tests/test_topic_02_schema_parity.py:178-183` 断言 | Schema 拒绝并报告 `minItems @ /tasks/0/assertions`；当前组合手写 validator 接受并返回 `[]` | **未关闭。** 任务 2.13 对长度 0 返回零诊断的边界观察与本次结果一致，但不表示该输入满足 Schema。 |
| C6 | Schema 单独执行时的引用目标存在性检查 | `fixtures/topic-02-schema-parity-graph-invalid.json`；其相对 `fixtures/topic-02-cross-field-valid.json` 仅注入两条悬空引用，由 `tests/test_topic_02_schema_parity.py:185-192` 断言 | Schema 接受；手写侧拒绝并报告 `/architecture/0/ideaRefs/0` 与 `/tasks/1/dependsOn/0` 两项 `dangling_reference` | **作为单一比较入口的 acceptance parity 未关闭。** 手写侧已检出该图的悬空目标，但图检查应属于哪一层仍是独立决策。 |
| C7 | 同时存在必填字段缺失与悬空引用时，双方拒绝是否意味着诊断覆盖一致 | `fixtures/topic-02-cross-field-invalid.json` | 两侧均拒绝；Schema 仅报告 `/architecture/0` 与 `/tasks/0/assertions/0` 两项 `required`，手写侧依次报告两条缺失诊断和两条 `dangling_reference` | **接受状态无差异；诊断集合差异未关闭。** 共同拒绝不能证明发现了同一组问题。 |
| C8 | 有效文档及非空 Unicode 文本是否被误拒 | `fixtures/嵌套必填字段-valid.json`；`fixtures/嵌套必填字段-boundary-unicode.json`；`fixtures/topic-02-cross-field-valid.json` | 三个 fixture 在 Schema 与当前组合手写 validator 下均返回零诊断 | **这三个保护例保持接受状态一致。** 它们只覆盖最小合成文档、一个 Unicode 值和一个有效合成图。 |
| C9 | 后续规模、CLI 和纵向实验是否已经关闭 C2/C3/C5/C6 | `fixtures/topic-02-cross-field-invalid.json`、`fixtures/topic-02-diagnostic-invalid-json.json`、`fixtures/topic-02-vertical-migration.json`，并对照 C2/C3/C5/C6 的原差异 fixture | 规模实验只执行手写组合入口；CLI 只证明同一手写诊断在 JSON/文本输出中的分类、位置和退出码一致；纵向实验只证明其独立 fixture 的合成 Schema、图检查、迁移和迁移后手写校验按各自步骤通过。原差异 fixture 重放结果不变 | **未关闭 C2/C3/C5/C6。** 另一入口、另一格式或另一 fixture 的通过都不是这些原差异输入上的 parity 证据。 |

逐项机器结果由 `spikes/spike-08-decomposer-validator/tests/test_topic_02_schema_parity.py:26-176` 的 `EXPECTED` 与 `test_every_case_matches_itemized_acceptance_and_diagnostics` 共同固定；C5/C6 的单缺陷构造另由 `test_divergence_fixtures_isolate_their_documented_changes` 验证，避免把其他文档变化误记为差异原因。

## 有证据边界的结论

1. **C1/C4/C7/C8 所列 14 项在当前固定 fixture 上具有 acceptance parity，但不都具有诊断 parity。** C1 的缺失诊断路径和错误码不同，C4 的 Schema keyword 与手写错误码不同，C7 的诊断集合不同；这些个案本来就没有接受状态差异，不能写成“本任务新关闭了差异”。
2. **任务 2.14 找到的 10 项接受状态差异均未关闭。** C2 五项、C3 三项和 C5 一项仍仅由 Schema 拒绝，C6 一项仍仅由手写 validator 拒绝。14/24 只描述这组固定样本，不支持“Schema 与手写 validator 已完整等价”或可外推的一致率。
3. **后续规模、CLI 和纵向 fixture 没有改变上述判定。** C9 直接对照原差异输入；整体状态是“部分必填字段和断言值案例样本内接受状态一致，十个明确接受状态缺口及诊断等价问题仍开放”，不是“嵌套必填字段主题已实现完整 Schema parity”。

## 限制

1. 证据只有比较脚本列出的 24 个固定本地合成个案及文中单独引用的诊断/纵向 fixture；未覆盖真实项目、随机输入、全部嵌套 Schema 规则、全部手写分支、重复 JSON 键或所有错误组合。
2. 主判定是接受/拒绝布尔值；没有建立 Schema keyword 与手写错误码的通用映射，也没有宣称消息、路径、诊断数量、聚合或排序协议等价。
3. 当前手写侧是 Spike 08 嵌套检查与 Spike 03 图目标过滤结果的本地组合，不是 Spike 03 原始 validator 的完整重放，也不是生产集成方案；本记录不声明其他 validator 或未来版本行为。
4. C6 只证明当前 Schema 不执行这两个目标存在性检查而组合手写侧执行；它既不证明图检查完整，也不决定图检查应属于 Schema、独立图校验层或生产管线中的哪个阶段。
5. C9 的纵向 fixture 使用本实验自造的迁移阶段、Schema 与声明式图检查；其通过结果不能替代原差异输入的逐项比较，更不能推广到任意迁移或图语义保持。规模实验也不提供 Schema parity 或性能结论。
6. 输入不变性仅是调用前后 Python 值相等；本任务没有验证序列化 round-trip、对象别名、并发共享或内存行为，也没有新增性能或 SLA 结论。

## 未验证假设

- 暂定 acceptance parity 是第一层关闭指标，而诊断等价单独记录；真实消费者是否要求统一错误码、路径、消息、数量和排序尚未验证。
- 暂定当前 Spike 08 嵌套检查与 Spike 03 图诊断的组合适合作为本 Spike 的比较基线；这种组合是否进入长期 Specry 架构尚未决定。
- 嵌套额外属性、非断言字段类型和空断言数组应如何在手写层处理，仍需独立契约决策；九项“仅 Schema 拒绝”不自动构成已批准的实现需求。
- 引用目标存在性是否应继续作为 Schema 外的图检查，以及长期管线如何组合 Schema 与图诊断，尚未决定；C6 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 未决项

1. 决定嵌套对象额外属性的契约与手写校验责任后，用 C2 五个原 fixture 重放两侧结果。
2. 决定记录文本和引用数组的类型检查覆盖范围后，用 C3 三个原 fixture 重放，不能只增加断言字段的测试。
3. 决定空 `assertions` 的产品语义及手写校验责任后，用 C5 原 fixture 重放；当前组合接受空数组不是长期契约决定。
4. 决定 Schema 与图检查的正式分层及 parity 口径；若分层是有意的，应分别命名和验收“单引擎等价”与“组合管线有效性”，而不是隐式标记 C6 为等价。
5. 决定是否需要诊断映射、覆盖或排序契约，并用 C1/C4/C7 的原 fixture 验证；当前证据不支持关闭这些问题。

## 本次验收实际结果

2026-12-03 从仓库根目录实际运行指定命令：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

实际结果为 **`Ran 75 tests in 1.634s`**、**`OK`**，无失败、错误或跳过。75 项包含 4 项 Topic 02 Schema parity 回归，以及既有根对象、嵌套字段、mutation、cross-field、边界组合、规模、CLI 诊断和纵向迁移测试。`1.634s` 仅为本次本地 suite 运行记录，不是性能目标或 SLA。

本任务没有修改 Schema、validator、fixture、测试、OpenSpec 产物或任务勾选状态；新增内容仅为本关闭记录。所有实验使用本地合成数据，没有调用外部模型、付费 API 或公网服务。
