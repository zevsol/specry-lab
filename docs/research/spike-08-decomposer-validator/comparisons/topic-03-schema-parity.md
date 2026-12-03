# Topic 03：JSON Schema 与手写 validator parity 比较

## 范围与结论状态

本文对应任务 3.14，比较同一批本地合成输入在 JSON Schema 引擎与当前组合手写 validator 下的行为。该工作属于可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、ID 命名空间、校验器分层、诊断协议或架构，也没有修改校验器来关闭所发现的差异。

实验使用本机已有的 `jsonschema 4.19.2`，没有安装依赖，没有调用外部模型、付费 API 或公网服务。Schema 的 `$ref` 均为文档内部引用；实验未进行远程 Schema 解析。

## 仓库观察

| 来源 | 可定位观察 |
| --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-44` | Schema 的 `$defs/id` 要求非空字符串；它没有声明跨记录或跨集合的 ID 唯一性。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:64-79`、`:80-113`、`:158-177`、`:178-213` | Idea、Architecture、Flow 和 Task 都把 `id` 列为必填字段，并在各自对象上设置 `additionalProperties: false`。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:49-62` | Schema 的 `uniqueItems` 用于引用数组内部；这些关键词不比较不同 unit 记录的 ID，也不检查引用目标是否存在。 |
| `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:4-31` | 当前查重入口按固定集合顺序把四类记录的非空字符串 ID 放入同一映射，跳过非字符串和空字符串，只对首次之后的同值 ID 返回 `duplicate_unit_id`。 |
| `spikes/spike-03-decomposer-contract/validator.py:144-177`、`:182-193`、`:246-278` | Spike 03 只把非空字符串 ID 加入目标集合，并检查 Architecture、Flow 和 Task 引用的目标；缺失或无效目标 ID 可因此导致其他字段出现 `dangling_reference`。 |
| `spikes/spike-08-decomposer-validator/src/topic_03_cross_field.py:16-30` | 当前组合入口合并全局 ID 查重与 Spike 03 的 `dangling_reference` 诊断并按 `path` 排序；它不执行完整 Schema，也不过滤或补齐其他结构诊断。 |

这些是当前实现范围观察，不代表上述范围已经成为长期产品边界。

## 比较对象与判定口径

| 一侧 | 本次实际入口 | 输出判定 |
| --- | --- | --- |
| JSON Schema | `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；先调用 `check_schema`，再对每个输入执行 `iter_errors` | 无 Schema error 记为“接受”，否则记为“拒绝”；逐项保留 `keyword`、实例 JSON Pointer 和 Schema JSON Pointer。 |
| 手写 validator | `spikes/spike-08-decomposer-validator/src/compare_topic_03_schema_parity.py` 调用 `topic_03_cross_field.validate_document` | 无诊断记为“接受”，否则记为“拒绝”；逐项保留既有 `code`、`path` 和 `message`。 |

**acceptance parity** 仅指同一输入的接受/拒绝布尔结果相同，不指错误码、消息、数量、排序或路径完全相同。Schema 的 `absolute_path` 与手写 `path` 都规范化为 RFC 6901 字符串后并列展示；没有对两侧消息做字符串等价假设。

## 输入集合与本地复现

比较脚本为 `spikes/spike-08-decomposer-validator/src/compare_topic_03_schema_parity.py`。它输出一个机器可读 JSON 对象，包含引擎版本、20 个 `cases` 及汇总；每项同时列出两侧结果和输入不变性，不包含时间戳或耗时。

输入由以下固定来源组成，没有只汇总类别而省略个案：

| 来源 | 个案 |
| --- | --- |
| `fixtures/unit-id-全局唯一性-valid.json` | `base-valid`。 |
| `fixtures/mutations/topic-03.json` 的 12 个 mutation | 4 个 `missing-*`、4 个 `additional-*`、4 个 `type-*`；脚本用 `#/mutations/{index}` 记录各项来源。 |
| `fixtures/unit-id-全局唯一性-invalid.json` 及三个既有边界夹具 | `duplicate-id-invalid`、`boundary-null`、`boundary-empty`、`boundary-unicode`。 |
| `fixtures/topic-03-cross-field-valid.json`、`fixtures/topic-03-cross-field-invalid.json` | `cross-field-valid`、`cross-field-invalid`。 |
| `fixtures/topic-03-schema-parity-graph-invalid.json` | `graph-only-invalid`；相对 `cross-field-valid` 只把 `/architecture/0/ideaRefs/0` 和 `/tasks/1/dependsOn/0` 改为不存在的合成 ID，不改变任何 unit ID。 |

上表 `fixtures/` 均相对于 `spikes/spike-08-decomposer-validator/`。新增图差异夹具的构造差分由单元测试直接断言，避免把重复 ID 或无关结构变化误当作图检查差异。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_03_schema_parity.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-03-schema-parity-graph-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_03_schema_parity.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 有效和无效样例逐项观察

下表是 2026-12-03 实际执行比较脚本的观察。“接受”只表示该校验入口没有诊断，不等于已批准的产品语义有效；`[]` 表示零诊断。

| 个案 ID | 输入条件 | JSON Schema 观察 | 手写 validator 观察 | acceptance parity |
| --- | --- | --- | --- | --- |
| `base-valid` | 四个 unit ID 两两不同，结构和引用目标有效 | 接受；`[]` | 接受；`[]` | 是 |
| `missing-ideas-0-id` | 缺少 `/ideas/0/id` | 拒绝；`required @ /ideas/0` | 拒绝；`dangling_reference @ /architecture/0/ideaRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `missing-architecture-0-id` | 缺少 `/architecture/0/id` | 拒绝；`required @ /architecture/0` | 拒绝；`dangling_reference @ /flows/0/architectureRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `missing-flows-0-id` | 缺少 `/flows/0/id` | 拒绝；`required @ /flows/0` | 拒绝；`dangling_reference @ /tasks/0/flowRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `missing-tasks-0-id` | 缺少 `/tasks/0/id` | 拒绝；`required @ /tasks/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-00` | 额外 `/ideas/0/synthetic_0_a4d76c6f` | 拒绝；`additionalProperties @ /ideas/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-01` | 额外 `/architecture/0/synthetic_1_4460a538` | 拒绝；`additionalProperties @ /architecture/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-02` | 额外 `/flows/0/synthetic_2_b649514b` | 拒绝；`additionalProperties @ /flows/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-03` | 额外 `/tasks/0/synthetic_3_050bbd75` | 拒绝；`additionalProperties @ /tasks/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-ideas-0-id` | `/ideas/0/id` 改为 `null` | 拒绝；`type @ /ideas/0/id` | 拒绝；`dangling_reference @ /architecture/0/ideaRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `type-architecture-0-id` | `/architecture/0/id` 改为数组 | 拒绝；`type @ /architecture/0/id` | 拒绝；`dangling_reference @ /flows/0/architectureRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `type-flows-0-id` | `/flows/0/id` 改为数组 | 拒绝；`type @ /flows/0/id` | 拒绝；`dangling_reference @ /tasks/0/flowRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `type-tasks-0-id` | `/tasks/0/id` 改为布尔值 | 拒绝；`type @ /tasks/0/id` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `duplicate-id-invalid` | 只把 Task ID 改为已有 Flow ID | **接受**；`[]` | **拒绝**；`duplicate_unit_id @ /tasks/0/id` | **否：仅手写 validator 拒绝** |
| `boundary-null` | Idea 与 Task 的 ID 均为 `null` | 拒绝；两项 `type`，路径为 `/ideas/0/id`、`/tasks/0/id` | 拒绝；一项 `dangling_reference @ /architecture/0/ideaRefs/0` | **接受状态一致；诊断集合不同** |
| `boundary-empty` | Idea 与 Task 的 ID 均为空字符串 | 拒绝；两项 `minLength`，路径为 `/ideas/0/id`、`/tasks/0/id` | 拒绝；一项 `dangling_reference @ /architecture/0/ideaRefs/0` | **接受状态一致；诊断集合不同** |
| `boundary-unicode` | NFC 等价对保持原始字符串不同；Flow/Task ID 精确重复 | **接受**；`[]` | **拒绝**；`duplicate_unit_id @ /tasks/0/id` | **否：仅手写 validator 拒绝** |
| `cross-field-valid` | 五个 unit ID 两两不同，结构及引用目标均有效 | 接受；`[]` | 接受；`[]` | 是 |
| `cross-field-invalid` | 一个跨集合重复 ID，加两条悬空引用 | **接受**；`[]` | **拒绝**；`/architecture/0/ideaRefs/0` 的 `dangling_reference`、`/tasks/0/id` 的 `duplicate_unit_id`、`/tasks/1/dependsOn/0` 的 `dangling_reference` | **否：仅手写 validator 拒绝** |
| `graph-only-invalid` | 只有两条悬空引用，unit ID 保持两两不同 | **接受**；`[]` | **拒绝**；两项 `dangling_reference`，路径为 `/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` | **否：仅手写 validator 拒绝** |

20 项中：双方共同接受 2 项、共同拒绝 8 项，acceptance parity 共 10 项；仅 Schema 拒绝 6 项，仅手写 validator 拒绝 4 项。按单侧统计，Schema 接受 6 项、拒绝 14 项，手写侧接受 8 项、拒绝 12 项。所有 20 项两侧均观察到 `input_unchanged: true`。

## 合成实验观察

1. Idea、Architecture 和 Flow 的 ID 缺失或类型改变在双方均被拒绝，但两侧原因不同：Schema 定位现存父对象的 `required` 或 ID 自身的 `type`，手写组合没有报告这些结构错误，而是因为目标 ID 不再进入图目标集合，在下游引用字段报告 `dangling_reference`。共同拒绝不等于结构校验 parity。
2. Task 的 ID 缺失或类型改变只被 Schema 拒绝。当前基础文档没有其他 Task 引用该 Task，查重入口又跳过缺失值和非字符串，因此组合手写入口返回零诊断。该结果依赖本样例的引用关系，不能外推到带 Task 依赖的文档。
3. 四个 unit 记录上的额外属性全部由 Schema 拒绝、由手写侧接受，直接显示当前组合未实现这些对象的 `additionalProperties: false`。
4. `boundary-null` 与 `boundary-empty` 虽被双方拒绝，Schema 各报告两个 ID 结构错误，手写侧只报告 Idea 引用目标悬空，没有直接报告 Task ID 的 `null` 或空字符串。接受状态一致不能解释为错误覆盖一致。
5. `duplicate-id-invalid` 与 `boundary-unicode` 显示 Schema 不实施当前探索性的跨集合 unit ID 全局唯一性；手写侧分别报告 Flow/Task 精确同值。Unicode 样例中的 NFC 等价但原始字符串不同的一对 ID 未被手写侧合并。
6. `graph-only-invalid` 显示 Schema 接受结构有效但目标不存在的引用，组合手写侧拒绝。`cross-field-invalid` 同时含有重复 ID 和图错误，也只被手写侧拒绝；这两个案例不能当作彼此独立的缺陷类别计数。
7. 两个双方接受的样例分别为共同有效基线和有效引用图；这些零诊断结果只适用于当前 Schema 与当前手写组合。

## 实际测试结果

- 2026-12-03 从仓库根目录实际运行比较 CLI，得到上述 20 项结果；汇总为 `case_count: 20`、`acceptance_match_count: 10`、6 个 `schema_only_invalid` 和 4 个 `handwritten_only_invalid`，引擎版本为 `jsonschema 4.19.2`。
- 新增 `topic-03-schema-parity-graph-invalid.json` 实际通过 `python -m json.tool` 解析。
- 专项命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_03_schema_parity.py' -v` 实际结果为 **`Ran 4 tests in 0.370s`**、**`OK`**。
- 完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v` 实际结果为 **`Ran 104 tests in 3.408s`**、**`OK`**，无失败、错误或跳过。新增 4 项比较测试覆盖全部个案的双方接受状态与关键诊断、图差异夹具差分、汇总和两种 `PYTHONHASHSEED` 下 CLI 输出一致性；既有 100 项测试仍通过。
- 上述耗时仅为本次本地测试运行记录，不是 Schema 或手写 validator 的性能比较、目标或 SLA。

## 限制

1. 样本只有上述 20 个固定合成案例；12 个 mutation 只覆盖四个 unit ID 及其父对象。重复 ID、Unicode 和图样例是少量定向构造，未覆盖全部 Schema 规则、全部手写分支或真实项目分布。
2. 主判定是接受/拒绝布尔值，并并列展示关键诊断。本实验没有定义 Schema keyword 到手写错误码的通用映射，也没有验证消息、诊断数量、聚合顺序或排序协议等价。表中共同拒绝的八项均存在诊断类别、路径或覆盖差异。
3. Schema 使用当前本地 `jsonschema 4.19.2`；未验证其他引擎、版本、Python 版本或平台。其消息文本可能随版本变化，回归只对本次需要的 keyword 和实例路径做精确断言。
4. 比较输入均为已解析 JSON 值；未覆盖畸形 JSON、重复键、非对象根值、循环 Python 引用或随机输入。任务 3.13 的深度、长数组与多错误探针不在这 20 项 parity 输入内，不能混入本次统计。
5. Task ID 两例的手写零诊断与当前基础文档没有 `dependsOn` 引用有关；本实验没有系统改变引用方向、依赖数量或目标位置，不能据此推导所有 Task ID 错误的处理。
6. `input_unchanged` 只是本次函数调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存行为。
7. 本实验没有测量或比较耗时、吞吐量和内存，也不从 10/20 推断其他输入上的 parity 比例。完整套件耗时不能用于两侧性能推断。
8. 当前手写侧是 Spike 08 全局 ID 查重与 Spike 03 图目标检查的本地组合，不是独立完整实现，更不是生产集成方案；结果依赖这些本地文件当前版本。本任务只记录差异，没有宣称差异已关闭。

## 未验证假设

- 本实验暂定“接受状态一致”是有用的第一层 parity 指标；真实消费者是否还需要统一错误码、触发路径、消息、数量及排序尚未验证。
- 当前组合手写入口是否应继续作为后续比较基线尚未决定；本任务没有批准这种组合作为 Specry 架构。
- 四类 unit 是否应共享全文档 ID 命名空间、是否采用原始字符串精确相等，以及 Unicode 规范化、大小写折叠和空白清理语义，均需独立决策；Schema 接受重复 ID 不表示产品应允许重复。
- 缺失或非字符串 ID 是否应由独立结构层直接诊断、是否还应继续执行图检查，以及如何避免派生诊断掩盖根因，尚未验证。
- 嵌套额外属性在手写层应如何处理仍需独立决策；四项“仅 Schema 拒绝”不自动构成实现任务或产品契约。
- 引用目标存在性应继续作为 Schema 外的图检查、移入其他契约层，还是采用其他分层方式尚未决定；`graph-only-invalid` 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 有证据边界的结论

在这 20 个固定合成样例上，JSON Schema 与当前组合手写 validator 有 10 项接受状态一致、10 项明确不一致；即使一致，八项共同拒绝也都存在诊断类别、路径或覆盖差异。当前证据支持“部分样例具有 acceptance parity”，并具体定位了 ID 结构检查、记录额外属性、跨集合 ID 查重和图目标检查的差异；它不支持“Schema 与手写 validator 已完整等价”或“差异已关闭”。该结论仅限本 Spike，不是已批准的 Specry 架构结论。
