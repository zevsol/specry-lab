# Topic 01：Schema / validator 差异关闭记录

## 范围与结论状态

本文对应任务 1.18，核对任务 1.1–1.17 后，探索性 JSON Schema 与当前组合手写 validator 的差异关闭情况。路径均相对仓库根目录；`fixtures/` 相对路径另注明时，均相对于 `spikes/spike-08-decomposer-validator/`。

本工作是可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、校验器分层、诊断协议、图模型或架构。这里的“关闭”只表示指定本地合成 fixture 在指定比较入口下的接受/拒绝差异不再出现，不表示完整契约等价、诊断等价或产品决策完成。

比较入口仍为 `spikes/spike-08-decomposer-validator/src/compare_topic_01_schema_parity.py`：Schema 侧使用 `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；手写侧调用 `spikes/spike-08-decomposer-validator/src/topic_01_cross_field.py:16-20`，依次组合 Spike 08 根检查与 Spike 03 手写校验。**acceptance parity** 只比较布尔接受状态，不比较错误码、消息、路径、诊断数量或排序是否相同。

## 仓库观察

- 任务 1.1 的基线记录了 Spike 03 手写校验器静默忽略额外根属性，而 Schema 声明 `additionalProperties: false`；见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md:79-87`。当前 Spike 08 根检查已逐属性返回 `unknown_root_property`，组合入口再追加 Spike 03 的已知字段和图检查。
- 任务 1.14 的逐项比较把 `empty-ideas` 和 `graph-only-invalid` 明确列为方向相反的两个接受状态差异，没有把 18/20 的一致率解释为完整等价；见 `docs/research/spike-08-decomposer-validator/comparisons/topic-01-schema-parity.md:57-99`。
- 当前回归仍精确断言这两个差异：Schema 对 `empty-ideas` 返回 `minItems @ /ideas`、手写侧返回零诊断；Schema 对 `graph-only-invalid` 返回零诊断、手写侧返回两项 `dangling_reference`。证据为 `spikes/spike-08-decomposer-validator/tests/test_topic_01_schema_parity.py:80-81,110-118,173-180`。
- 任务 1.16 的双格式 CLI 复用同一手写组合入口，任务 1.17 的纵向实验分别执行其 fixture 内的 Schema、声明式图检查和现有手写组合入口；二者均没有修改上述 Schema 或手写校验语义。

这些是本地仓库当前实现的观察，不是长期校验分层的批准结论。

## 合成实验方法与总体观察

2026-12-03 从仓库根目录重新执行 `compare_topic_01_schema_parity.build_report()`，读取既有 20 个固定合成个案并分别运行两侧校验。实际汇总为：

- `case_count: 20`，`acceptance_match_count: 18`。
- 双方共同接受 2 项：`base-valid`、`cross-field-valid`。
- 双方共同拒绝 16 项；仅 Schema 拒绝 `empty-ideas`；仅手写 validator 拒绝 `graph-only-invalid`。
- 所有个案均由 `tests/test_topic_01_schema_parity.py:123-155` 逐项断言两侧接受状态、诊断类别与路径，并检查调用前后输入值不变。

可复现命令为：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_01_schema_parity.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 差异关闭判定与 fixture 证据

状态只适用于下列固定个案。标为“已关闭”的行仍可能保留诊断表示差异；“未关闭”表示当前 fixture 仍可直接重放接受状态或诊断覆盖差异。

| 结论 ID | 差异或保护条件 | fixture 证据 | 本次实际观察 | 关闭判定 |
| --- | --- | --- | --- | --- |
| C1 | 基线中的额外根属性被手写侧静默忽略 | `fixtures/root-object-与-additional-properties-invalid.json`；`fixtures/root-object-与-additional-properties-boundary-empty.json`；`fixtures/root-object-与-additional-properties-boundary-unicode.json`；共同有效保护例 `fixtures/root-object-与-additional-properties-valid.json` | 三个无效例在 Schema 侧均为 `additionalProperties @ ""`，手写侧分别拒绝并定位 `/unexpected`、`/`、`/雪~1配置~0`；共同有效例两侧均接受 | **样本内接受状态差异已关闭；诊断表示等价未关闭。** 当前组合手写侧不再静默忽略这三个额外属性案例，有效例也未被误拒。 |
| C2 | 固定种子 corpus 中另外四个额外根字段 | `fixtures/mutations/topic-01.json#/mutations/4` 至 `#/mutations/7`（`additional-00` 至 `additional-03`） | 四项均由 Schema 以 `additionalProperties @ ""` 拒绝，手写侧分别以四个额外字段的 JSON Pointer 返回 `unknown_root_property` | **样本内接受状态一致，与 C1 共同支持额外根属性差异关闭；不证明任意名称或嵌套字段均已覆盖。** |
| C3 | 四个根字段缺失及四个根数组类型改变 | `fixtures/mutations/topic-01.json#/mutations/0` 至 `#/mutations/3`、`#/mutations/8` 至 `#/mutations/11` | 缺失例两侧均拒绝；Schema 为根路径 `required`，手写侧为对应字段路径的 `missing_required_field`。类型例两侧均在对应字段路径拒绝；Schema 为 `type`，手写侧为 `invalid_collection` | **这八项没有接受状态差异需要关闭；诊断码及缺失例路径仍未统一。** 不能由共同拒绝推出诊断协议一致。 |
| C4 | `ideas.minItems: 1` 是否由手写侧执行 | `fixtures/topic-01-schema-parity-empty-ideas.json`；其相对共同有效例仅把 `/ideas` 改为 `[]` 的构造由 `tests/test_topic_01_schema_parity.py:157-163` 断言 | Schema 拒绝并报告 `minItems @ /ideas`；当前组合手写 validator 接受并返回 `[]` | **未关闭。** 手写侧零诊断不能解释为符合 Schema，也不能由任务 1.13 对数组长度的确定性测试替代 `minItems` 语义。 |
| C5 | Schema 单独执行时的引用目标存在性检查 | `fixtures/topic-01-schema-parity-graph-invalid.json`；其相对 `fixtures/topic-01-cross-field-valid.json` 仅注入两条悬空引用，由 `tests/test_topic_01_schema_parity.py:164-171` 断言 | Schema 接受；手写侧拒绝并报告 `/architecture/0/ideaRefs/0` 与 `/tasks/1/dependsOn/0` 两项 `dangling_reference` | **作为单一比较入口的 acceptance parity 未关闭。** 手写侧已检出该图的悬空目标，但是否应把图检查留在 Schema 外仍是独立分层决策。 |
| C6 | 同时存在额外根属性与悬空引用时，双方拒绝是否意味着诊断覆盖一致 | `fixtures/topic-01-cross-field-invalid.json` | 两侧均拒绝；Schema 仅报告 `additionalProperties @ ""`，手写侧依次报告 `/unexpected` 的 `unknown_root_property` 和两条 `dangling_reference` | **接受状态无差异；诊断集合差异未关闭。** 共同拒绝不能证明发现了同一组问题。 |
| C7 | 有效文档是否因新增根检查或图检查而被误拒 | `fixtures/root-object-与-additional-properties-valid.json`；`fixtures/topic-01-cross-field-valid.json` | 两个 fixture 在 Schema 与当前组合手写 validator 下均返回零诊断 | **这两个有效保护例保持接受状态一致。** 它们只保护所列最小根对象和合成图，不代表全部有效文档。 |
| C8 | 后续诊断与纵向实验是否已经关闭 C4/C5 | `fixtures/topic-01-cross-field-invalid.json`、`fixtures/topic-01-diagnostic-invalid-json.json`、`fixtures/topic-01-vertical-migration.json`，并对照 C4/C5 两个差异 fixture | 任务 1.16 只证明同一手写诊断在 JSON/文本输出中的分类、位置和退出码一致；任务 1.17 只证明其纵向 fixture 的 Schema、图检查、迁移及迁移后手写校验可按各自步骤通过。C4/C5 的比较输出仍保持上述相反接受状态 | **未关闭 C4/C5。** 双格式一致和另一 fixture 的纵向通过都不是这两个原差异输入上的 parity 证据。 |

逐项机器结果由 `spikes/spike-08-decomposer-validator/tests/test_topic_01_schema_parity.py:24-119` 的 `EXPECTED` 与 `test_every_case_matches_itemized_acceptance_and_diagnostics` 共同固定；C4/C5 的单缺陷构造另由 `test_divergence_fixtures_isolate_their_documented_changes` 验证，避免把其他文档变化误记为差异原因。

## 有证据边界的结论

1. **额外根属性的原始接受状态差异已在当前组合手写入口和 C1/C2 所列固定 fixture 上关闭。** 有效保护例 C7 同时通过；这只覆盖额外根属性，不覆盖嵌套额外属性、扩展字段或版本兼容策略。
2. **完整 Schema / validator 差异未关闭。** C4 的 `empty-ideas` 仍是仅 Schema 拒绝，C5 的 `graph-only-invalid` 仍是仅手写 validator 拒绝；C3/C6 还表明共同接受或共同拒绝不等于诊断表示或覆盖一致。20 项中 18 项 acceptance parity 只能描述这组固定样本。
3. **后续规模、CLI 和纵向 fixture 没有改变上述判定。** 其中 C8 直接对照差异 fixture；规模实验只执行手写组合入口，不能提供 Schema parity 证据。整体状态是“一个主题的样本内接受状态缺口已关闭，两个明确接受状态缺口及诊断等价问题仍开放”，不是“Schema 与 validator 已完整等价”。

## 限制

1. 证据只有比较脚本列出的 20 个固定本地合成个案及文中单独引用的纵向/诊断 fixture；未覆盖真实项目、随机输入、全部嵌套 Schema 规则、全部手写分支、重复 JSON 键或所有错误组合。
2. “额外根属性差异已关闭”只相对当前组合手写入口，不是对 Spike 03 原始独立 validator 的修改声明，也不证明其他 validator 或未来版本行为。
3. 本记录的主判定是接受/拒绝布尔值；没有建立 Schema keyword 与手写错误码的通用映射，也没有宣称消息、路径、诊断数量、聚合或排序协议等价。
4. C5 只证明当前 Schema 不执行这两个目标存在性检查而手写侧执行；它既不证明图检查完整，也不决定图检查应属于 Schema、独立图校验层或生产管线中的哪个阶段。
5. C8 的纵向 fixture 使用本实验自造的迁移阶段与声明式图检查；其通过结果不能替代 C4/C5 原输入的逐项比较，更不能推广到任意迁移或图语义保持。
6. 输入不变性仅是调用前后 Python 值相等；本任务没有验证序列化 round-trip、对象别名、并发共享或内存行为，也没有新增性能或 SLA 结论。

## 未验证假设

- 暂定 acceptance parity 是第一层关闭指标，而诊断等价单独记录；真实消费者是否要求统一错误码、路径、消息、数量和排序尚未验证。
- 暂定当前 Spike 08 根检查与 Spike 03 validator 的组合适合作为本 Spike 的比较基线；这种组合是否进入长期 Specry 架构尚未决定。
- `ideas` 空数组是否应被手写层拒绝，以及应由哪一层执行 `minItems`，仍需独立契约决策；C4 只记录当前差异。
- 引用目标存在性是否应继续作为 Schema 外的图检查，以及长期管线如何组合 Schema 与图诊断，尚未决定；C5 不构成架构选择。
- 严格拒绝额外根属性是否是长期兼容策略仍未验证；C1/C2 的样本内关闭不批准该策略作为生产默认行为。

## 未决项

1. 为 C4 决定空 `ideas` 的产品语义及手写校验责任后，再用同一 fixture 重放两侧结果。
2. 为 C5 决定 Schema 与图检查的正式分层及 parity 口径；若分层是有意的，应把“单引擎等价”与“组合管线有效性”分别命名和验收，而不是隐式标记为等价。
3. 为 C3/C6 决定是否需要诊断映射、覆盖或排序契约；当前证据不支持关闭这些问题。
4. 用更多嵌套、边界和真实演进案例验证 C1/C2 的样本内关闭能否推广；本任务不预先宣称其结果。

## 本次验收实际结果

2026-12-03 从仓库根目录实际运行指定命令：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

实际结果为 **`Ran 36 tests in 0.765s`**、**`OK`**，无失败、错误或跳过。36 项包含 4 项 Schema parity 回归，以及根对象、mutation、cross-field、边界组合、规模、CLI 诊断和纵向迁移测试。`0.765s` 仅为本次本地 suite 运行记录，不是性能目标或 SLA。

本任务没有修改 Schema、validator、fixture、测试、OpenSpec 产物或任务勾选状态；新增内容仅为本关闭记录。所有实验使用本地合成数据，没有调用外部模型、付费 API 或公网服务。
