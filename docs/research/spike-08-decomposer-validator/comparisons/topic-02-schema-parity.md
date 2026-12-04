# Topic 02：JSON Schema 与手写 validator parity 比较

## 范围与结论状态

本文对应任务 2.14，比较同一批本地合成输入在 JSON Schema 引擎与当前组合手写 validator 下的行为。该工作属于可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、校验器分层、诊断协议或架构，也没有修改校验器来关闭所发现的差异。

实验使用本机已有的 `jsonschema 4.19.2`，没有安装依赖，没有调用外部模型、付费 API 或公网服务。Schema 的 `$ref` 均为文档内部引用；实验未进行远程 Schema 解析。

## 仓库观察

| 来源 | 可定位观察 |
| --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:64-79`、`:80-113`、`:158-177`、`:178-229` | Schema 对 Idea、Architecture、Flow、Task 和第二层 Assertion 声明必填字段，并对这些对象设置 `additionalProperties: false`。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-63` | Schema 的文本与引用定义包含字符串类型、非空、数组类型、最小长度或唯一性等约束；这些关键词不检查引用目标是否存在。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:206-229` | `tasks[].assertions` 声明 `minItems: 1`，每个 Assertion 的 `description`、`expected` 均为非空字符串。 |
| `spikes/spike-08-decomposer-validator/src/嵌套必填字段.py:96-138` | 当前手写原型检查根数组、记录必填字段、Assertion 对象及其两个文本字段；它没有检查嵌套额外属性，也没有检查所有记录字段的值类型。 |
| `spikes/spike-08-decomposer-validator/src/topic_02_cross_field.py:16-30` | 当前组合入口在上述检查后追加 Spike 03 的 `dangling_reference` 图目标诊断，再按 `path` 排序；它不执行完整 Schema。 |

这些是当前实现范围观察，不代表上述范围已经成为长期产品边界。

## 比较对象与判定口径

| 一侧 | 本次实际入口 | 输出判定 |
| --- | --- | --- |
| JSON Schema | `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；先调用 `check_schema`，再对每个输入执行 `iter_errors` | 无 Schema error 记为“接受”，否则记为“拒绝”；逐项保留 `keyword`、实例 JSON Pointer 和 Schema JSON Pointer。 |
| 手写 validator | `spikes/spike-08-decomposer-validator/src/compare_topic_02_schema_parity.py` 调用 `topic_02_cross_field.validate_document` | 无诊断记为“接受”，否则记为“拒绝”；逐项保留既有 `code`、`path` 和 `message`。 |

**acceptance parity** 仅指同一输入的接受/拒绝布尔结果相同，不指错误码、消息、数量、排序或路径完全相同。Schema 的 `absolute_path` 与手写 `path` 都规范化为 RFC 6901 字符串后并列展示；没有对两侧消息做字符串等价假设。

## 输入集合与本地复现

比较脚本为 `spikes/spike-08-decomposer-validator/src/compare_topic_02_schema_parity.py`。它输出一个机器可读 JSON 对象，包含引擎版本、24 个 `cases` 及汇总；每项同时列出两侧结果和输入不变性，不包含时间戳或耗时。

输入由以下固定来源组成，没有只汇总类别而省略个案：

| 来源 | 个案 |
| --- | --- |
| `fixtures/嵌套必填字段-valid.json` | `base-valid`。 |
| `fixtures/mutations/topic-02.json` 的 15 个 mutation | 5 个 `missing-*`、5 个 `additional-*`、5 个 `type-*`；脚本用 `#/mutations/{index}` 记录各项来源。 |
| `fixtures/嵌套必填字段-invalid.json` 及三个既有边界夹具 | `nested-required-invalid`、`boundary-null`、`boundary-empty`、`boundary-unicode`。 |
| `fixtures/topic-02-schema-parity-empty-assertions.json` | `empty-assertions`；相对共同有效输入只把 `/tasks/0/assertions` 改为 `[]`。 |
| `fixtures/topic-02-cross-field-valid.json`、`fixtures/topic-02-cross-field-invalid.json` | `cross-field-valid`、`cross-field-invalid`。 |
| `fixtures/topic-02-schema-parity-graph-invalid.json` | `graph-only-invalid`；相对 `cross-field-valid` 只把 `/architecture/0/ideaRefs/0` 和 `/tasks/1/dependsOn/0` 改为不存在的合成 ID。 |

上表 `fixtures/` 均相对于 `spikes/spike-08-decomposer-validator/`。两个新增差异夹具的构造差分由单元测试直接断言，避免把无关文本或结构变化误当作 parity 差异。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_02_schema_parity.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-02-schema-parity-empty-assertions.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-02-schema-parity-graph-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 有效和无效样例逐项观察

下表是 2026-12-03 实际执行比较脚本的观察。“接受”只表示该校验入口没有诊断，不等于已批准的产品语义有效；`[]` 表示零诊断。

| 个案 ID | 输入条件 | JSON Schema 观察 | 手写 validator 观察 | acceptance parity |
| --- | --- | --- | --- | --- |
| `base-valid` | 共同有效基线 | 接受；`[]` | 接受；`[]` | 是 |
| `missing-ideas-0-statement` | 缺少 `/ideas/0/statement` | 拒绝；`required @ /ideas/0` | 拒绝；`missing_required_field @ /ideas/0/statement` | 是 |
| `missing-architecture-0-ideaRefs` | 缺少 `/architecture/0/ideaRefs` | 拒绝；`required @ /architecture/0` | 拒绝；`missing_required_field @ /architecture/0/ideaRefs` | 是 |
| `missing-flows-0-description` | 缺少 `/flows/0/description` | 拒绝；`required @ /flows/0` | 拒绝；`missing_required_field @ /flows/0/description` | 是 |
| `missing-tasks-0-assertions` | 缺少 `/tasks/0/assertions` | 拒绝；`required @ /tasks/0` | 拒绝；`missing_acceptance_assertions @ /tasks/0/assertions` | 是 |
| `missing-tasks-0-assertions-0-expected` | 缺少 `/tasks/0/assertions/0/expected` | 拒绝；`required @ /tasks/0/assertions/0` | 拒绝；`missing_required_field @ /tasks/0/assertions/0/expected` | 是 |
| `additional-00` | 额外 `/ideas/0/synthetic_0_1ff2a489` | 拒绝；`additionalProperties @ /ideas/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-01` | 额外 `/architecture/0/synthetic_1_0f1e89a6` | 拒绝；`additionalProperties @ /architecture/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-02` | 额外 `/flows/0/synthetic_2_4565bf9c` | 拒绝；`additionalProperties @ /flows/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-03` | 额外 `/tasks/0/synthetic_3_071d658d` | 拒绝；`additionalProperties @ /tasks/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-04` | 额外 `/tasks/0/assertions/0/synthetic_4_8f4d14f4` | 拒绝；`additionalProperties @ /tasks/0/assertions/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-ideas-0-statement` | `/ideas/0/statement` 改为 `null` | 拒绝；`type @ /ideas/0/statement` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-architecture-0-ideaRefs` | `/architecture/0/ideaRefs` 改为对象 | 拒绝；`type @ /architecture/0/ideaRefs` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-flows-0-description` | `/flows/0/description` 改为数组 | 拒绝；`type @ /flows/0/description` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-tasks-0-assertions` | `/tasks/0/assertions` 改为 `null` | 拒绝；`type @ /tasks/0/assertions` | 拒绝；`invalid_assertions @ /tasks/0/assertions` | 是 |
| `type-tasks-0-assertions-0-expected` | `/tasks/0/assertions/0/expected` 改为布尔值 | 拒绝；`type @ /tasks/0/assertions/0/expected` | 拒绝；`invalid_text @ /tasks/0/assertions/0/expected` | 是 |
| `nested-required-invalid` | 既有无效夹具；只缺深层 `expected` | 拒绝；`required @ /tasks/0/assertions/0` | 拒绝；`missing_required_field @ /tasks/0/assertions/0/expected` | 是 |
| `boundary-null` | 深层 `expected` 为 `null` | 拒绝；`type @ /tasks/0/assertions/0/expected` | 拒绝；`invalid_text @ /tasks/0/assertions/0/expected` | 是 |
| `boundary-empty` | 深层 `description` 为 `""` | 拒绝；`minLength @ /tasks/0/assertions/0/description` | 拒绝；`invalid_text @ /tasks/0/assertions/0/description` | 是 |
| `boundary-unicode` | 深层 `expected` 为非空 Unicode 字符串 | 接受；`[]` | 接受；`[]` | 是 |
| `empty-assertions` | `/tasks/0/assertions` 为 `[]` | **拒绝**；`minItems @ /tasks/0/assertions` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `cross-field-valid` | 嵌套结构及引用目标均有效 | 接受；`[]` | 接受；`[]` | 是 |
| `cross-field-invalid` | 两个必填字段缺失，加两条悬空引用 | 拒绝；两项 `required`，路径为 `/architecture/0`、`/tasks/0/assertions/0` | 拒绝；两项缺失诊断及 `/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` 的 `dangling_reference` | **接受状态一致；诊断集合不同** |
| `graph-only-invalid` | 只有两条悬空引用 | **接受**；`[]` | **拒绝**；两项 `dangling_reference`，路径为 `/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` | **否：仅手写 validator 拒绝** |

24 项中：双方共同接受 3 项、共同拒绝 11 项，acceptance parity 共 14 项；仅 Schema 拒绝 9 项，仅手写 validator 拒绝 1 项。按单侧统计，Schema 接受 4 项、拒绝 20 项，手写侧接受 12 项、拒绝 12 项。所有 24 项两侧均观察到 `input_unchanged: true`。

## 合成实验观察

1. 五个缺失字段案例在双方均被拒绝，但 Schema 的 `required` 定位现存父对象，手写侧定位缺失属性；`assertions` 缺失还使用特化错误码。因此这五例只有接受状态一致，没有诊断协议等价。
2. 五个嵌套额外属性案例全部由 Schema 拒绝、由手写侧接受，覆盖 Idea、Architecture、Flow、Task 和第二层 Assertion。这直接显示当前手写子集未实现这些对象的 `additionalProperties: false`。
3. Idea 文本、Architecture 引用数组和 Flow 文本的三个类型变异仅由 Schema 拒绝；Task 断言数组及深层 `expected` 的两个类型变异则由双方拒绝。不能把后两例的 parity 外推到其他字段。
4. `empty-assertions` 暴露 `assertions.minItems: 1` 差异：Schema 拒绝，当前组合手写入口返回零诊断。任务 2.13 对手写侧长度 0 返回零诊断的既有观察与此一致，但不表示该输入满足 Schema。
5. `graph-only-invalid` 暴露方向相反的差异：Schema 接受结构有效但目标不存在的引用，组合手写侧拒绝。Schema 接受不代表图语义有效。
6. `cross-field-invalid` 虽被双方拒绝，Schema 只报告两个 Schema 内的必填字段错误，手写侧还报告两条悬空引用。因此共同拒绝也不证明错误覆盖一致。
7. 三个双方接受的样例分别为共同有效基线、Unicode 文本边界和有效引用图；这些零诊断结果只适用于当前 Schema 与当前手写组合。

## 实际测试结果

- 2026-12-03 从仓库根目录实际运行比较 CLI，得到上述 24 项结果；汇总为 `case_count: 24`、`acceptance_match_count: 14`、9 个 `schema_only_invalid` 和 `handwritten_only_invalid: ["graph-only-invalid"]`。
- 两个新增夹具均实际通过 `python -m json.tool` 解析。
- 专项命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_02_schema_parity.py' -v` 实际结果为 **`Ran 4 tests in 0.241s`**、**`OK`**。
- 最终实际运行完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，结果为 **`Ran 66 tests in 1.221s`**、**`OK`**，无失败或跳过。新增 4 项比较测试覆盖全部个案的双方接受状态与诊断、差异夹具差分、汇总和两种 `PYTHONHASHSEED` 下 CLI 输出一致性；既有 62 项测试仍通过。
- 上述耗时仅为本次本地测试运行记录，不是 Schema 或手写 validator 的性能比较、目标或 SLA。

## 限制

1. 样本只有上述 24 个固定合成案例；15 个 mutation 只覆盖五个目标路径及其父对象。`nested-required-invalid` 与语料中的深层 `expected` 缺失语义重复，用于覆盖既有夹具，不构成独立缺陷类别。未覆盖全部 Schema 规则、全部手写分支或真实项目分布。
2. 主判定是接受/拒绝布尔值，并并列展示诊断。本实验没有定义 Schema keyword 到手写错误码的通用映射，也没有验证消息、诊断数量、聚合顺序或排序协议等价。
3. Schema 使用当前本地 `jsonschema 4.19.2`；未验证其他引擎、版本、Python 版本或平台。其消息文本可能随版本变化，回归只对本次需要的 keyword 和实例路径做精确断言。
4. 比较输入均为已解析 JSON 值；未覆盖畸形 JSON、重复键、非对象根值、未知深层结构、循环 Python 引用或随机输入。任务 2.13 的深度、长数组与多错误探针不在这 24 项 parity 输入内，不能混入本次统计。
5. `input_unchanged` 只是本次函数调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存行为。
6. 本实验没有测量或比较耗时、吞吐量和内存，也不从 14/24 推断其他输入上的 parity 比例。完整套件耗时不能用于两侧性能推断。
7. 当前手写侧是 Spike 08 嵌套检查与 Spike 03 图目标检查的本地组合，不是独立完整实现，更不是生产集成方案；结果依赖这些本地文件当前版本。本任务只记录差异，没有宣称差异已关闭。

## 未验证假设

- 本实验暂定“接受状态一致”是有用的第一层 parity 指标；真实消费者是否还需要统一错误码、触发路径、消息、数量及排序尚未验证。
- 当前组合手写入口是否应继续作为后续比较基线尚未决定；本任务没有批准这种组合作为 Specry 架构。
- 嵌套额外属性、非断言字段值类型和空断言数组应如何在手写层处理，仍需独立决策；九项“仅 Schema 拒绝”不自动构成实现任务或产品契约。
- 引用目标存在性应继续作为 Schema 外的图检查、移入其他契约层，还是采用其他分层方式尚未决定；`graph-only-invalid` 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 有证据边界的结论

在这 24 个固定合成样例上，JSON Schema 与当前组合手写 validator 有 14 项接受状态一致、10 项明确不一致；即使一致，也存在路径和诊断覆盖差异。当前证据支持“部分样例具有 acceptance parity”，并具体定位了嵌套额外属性、部分字段类型、空断言数组和图目标检查的差异；它不支持“Schema 与手写 validator 已完整等价”或“差异已关闭”。该结论仅限本 Spike，不是已批准的 Specry 架构结论。
