# Topic 01：JSON Schema 与手写 validator parity 比较

## 范围与结论状态

本文对应任务 1.14，比较同一批本地合成输入在 JSON Schema 引擎与当前组合手写 validator 下的行为。该工作属于可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、校验器分层、诊断协议或架构。

实验使用本机已有的 `jsonschema 4.19.2`，没有安装依赖，没有调用外部模型、付费 API 或公网服务。Schema 的 `$ref` 均为文档内部引用；实验未进行远程 Schema 解析。

## 仓库观察

| 来源 | 可定位观察 |
| --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:5-39` | Schema 草案要求对象根值、四个必填根数组，禁止额外根属性，并为 `ideas` 声明 `minItems: 1`。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:49-62` | Schema 对引用数组声明类型、非空或唯一性及 ID 字符串约束；这些关键词声明的是数组和字符串结构，不是目标 ID 存在性检查。 |
| `spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py:4-25` | Spike 08 根校验器拒绝非对象根值及未知根属性。 |
| `spikes/spike-03-decomposer-contract/validator.py:117-142` | Spike 03 手写校验器检查四个根字段是否存在且为数组；这里没有 `ideas.minItems` 检查。 |
| `spikes/spike-03-decomposer-contract/validator.py:182-193`、`:246-279` | 手写校验器另外检查来源想法、架构、流程及任务依赖引用的目标 ID 是否存在。 |
| `spikes/spike-08-decomposer-validator/src/topic_01_cross_field.py:16-20` | 当前组合入口先执行 Spike 08 根检查，再执行 Spike 03 手写校验；非对象根值不重复诊断。 |

这些是实现范围观察，不代表上述范围已经是长期产品边界。

## 比较对象与判定口径

| 一侧 | 本次实际入口 | 输出判定 |
| --- | --- | --- |
| JSON Schema | `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；先调用 `check_schema`，再对每个输入执行 `iter_errors` | 无 Schema error 记为“接受”，否则记为“拒绝”；逐项保留 `keyword`、实例 JSON Pointer 和 Schema JSON Pointer。 |
| 手写 validator | `spikes/spike-08-decomposer-validator/src/compare_topic_01_schema_parity.py` 调用 `topic_01_cross_field.validate_document` | 无诊断记为“接受”，否则记为“拒绝”；逐项保留既有 `code`、`path` 和 `message`。 |

**acceptance parity** 仅指同一输入的接受/拒绝布尔结果相同，不指错误码、消息、数量、排序或路径完全相同。Schema 的 `absolute_path` 与手写 `path` 都规范化为 RFC 6901 字符串后并列展示；没有对两者消息做字符串等价假设。

## 输入集合与本地复现

比较脚本：`spikes/spike-08-decomposer-validator/src/compare_topic_01_schema_parity.py`。它输出一个机器可读 JSON 对象，包含引擎版本、20 个 `cases` 及汇总；每项同时列出两侧结果和输入不变性，不包含时间戳或耗时。

输入由以下固定来源组成，没有只汇总类别而省略个案：

| 来源 | 个案 |
| --- | --- |
| `fixtures/root-object-与-additional-properties-valid.json` | `base-valid`。 |
| `fixtures/mutations/topic-01.json` 的 12 个 mutation | 4 个 `missing-*`、4 个 `additional-*`、4 个 `type-*`；脚本用 `#/mutations/{index}` 记录各项来源。 |
| `fixtures/topic-01-schema-parity-empty-ideas.json` | `empty-ideas`；相对共同有效输入只把 `ideas` 改为 `[]`。 |
| 既有根对象无效/边界夹具 | `root-additional-invalid`、`root-additional-empty-name`、`root-additional-unicode-name`。 |
| `fixtures/topic-01-cross-field-valid.json`、`fixtures/topic-01-cross-field-invalid.json` | `cross-field-valid`、`cross-field-invalid`。 |
| `fixtures/topic-01-schema-parity-graph-invalid.json` | `graph-only-invalid`；相对 `cross-field-valid` 只把 `/architecture/0/ideaRefs/0` 和 `/tasks/1/dependsOn/0` 改为不存在的合成 ID，没有额外根属性。 |

上表 `fixtures/` 均相对于 `spikes/spike-08-decomposer-validator/`。两个新增差异夹具的构造差分由单元测试直接断言，避免把无关文本或结构变化误当作 parity 差异。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_01_schema_parity.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-01-schema-parity-empty-ideas.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-01-schema-parity-graph-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 有效和无效样例逐项观察

下表是 2026-12-03 实际执行比较脚本的观察。`@ ""` 表示指向根值的空 JSON Pointer；“接受”只表示该校验入口没有诊断，不等于已批准的产品语义有效。

| 个案 ID | 输入条件 | JSON Schema 观察 | 手写 validator 观察 | acceptance parity |
| --- | --- | --- | --- | --- |
| `base-valid` | 共同有效基线 | 接受；`[]` | 接受；`[]` | 是 |
| `missing-ideas` | 缺少 `/ideas` | 拒绝；`required @ ""` | 拒绝；`missing_required_field @ /ideas` | 是 |
| `missing-architecture` | 缺少 `/architecture` | 拒绝；`required @ ""` | 拒绝；`missing_required_field @ /architecture` | 是 |
| `missing-flows` | 缺少 `/flows` | 拒绝；`required @ ""` | 拒绝；`missing_required_field @ /flows` | 是 |
| `missing-tasks` | 缺少 `/tasks` | 拒绝；`required @ ""` | 拒绝；`missing_required_field @ /tasks` | 是 |
| `additional-00` | 额外根字段 `synthetic_0_c41c7404` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /synthetic_0_c41c7404` | 是 |
| `additional-01` | 额外根字段 `synthetic_1_a3473629` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /synthetic_1_a3473629` | 是 |
| `additional-02` | 额外根字段 `synthetic_2_1280883f` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /synthetic_2_1280883f` | 是 |
| `additional-03` | 额外根字段 `synthetic_3_454868de` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /synthetic_3_454868de` | 是 |
| `type-ideas` | `/ideas` 改为字符串 | 拒绝；`type @ /ideas` | 拒绝；`invalid_collection @ /ideas` | 是 |
| `type-architecture` | `/architecture` 改为字符串 | 拒绝；`type @ /architecture` | 拒绝；`invalid_collection @ /architecture` | 是 |
| `type-flows` | `/flows` 改为布尔值 | 拒绝；`type @ /flows` | 拒绝；`invalid_collection @ /flows` | 是 |
| `type-tasks` | `/tasks` 改为数值 | 拒绝；`type @ /tasks` | 拒绝；`invalid_collection @ /tasks` | 是 |
| `empty-ideas` | `/ideas` 为 `[]` | **拒绝**；`minItems @ /ideas` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `root-additional-invalid` | 额外根字段 `unexpected` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /unexpected` | 是 |
| `root-additional-empty-name` | 额外空名根字段，值为 `null` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /` | 是 |
| `root-additional-unicode-name` | 额外根字段 `雪/配置~` | 拒绝；`additionalProperties @ ""` | 拒绝；`unknown_root_property @ /雪~1配置~0` | 是 |
| `cross-field-valid` | 结构及引用目标均有效 | 接受；`[]` | 接受；`[]` | 是 |
| `cross-field-invalid` | `unexpected` 加两条悬空引用 | 拒绝；仅报告 `additionalProperties @ ""` | 拒绝；依次报告 `/unexpected`、`/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` | **接受状态一致；诊断集合不同** |
| `graph-only-invalid` | 只有两条悬空引用 | **接受**；`[]` | **拒绝**；两项 `dangling_reference`，路径为 `/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` | **否：仅手写 validator 拒绝** |

20 项中：双方共同接受 2 项、共同拒绝 16 项，acceptance parity 共 18 项；仅 Schema 拒绝 1 项，仅手写 validator 拒绝 1 项。所有 20 项两侧均观察到 `input_unchanged: true`。

## 合成实验观察

1. 四个缺失根字段、四个额外根字段和四个根数组类型变异在双方均得到拒绝，因此这 12 项具有**接受状态 parity**。这不表示诊断协议一致：Schema 的 `required` 和 `additionalProperties` 错误定位根对象 `""`，手写入口分别定位缺失字段或额外字段；类型变异的两侧路径相同，但关键词/错误码不同。
2. `empty-ideas` 暴露了明确差异：Schema 按 `ideas.minItems: 1` 拒绝，当前组合手写入口返回零诊断。该零诊断不能解释为符合 Schema。
3. `graph-only-invalid` 暴露方向相反的差异：现有 Schema 不检查引用目标存在性，因此接受结构有效的文档；组合手写入口执行图目标检查并拒绝。Schema 接受不代表图语义有效。
4. `cross-field-invalid` 虽被双方拒绝，但 Schema 只发现其 Schema 内的额外根属性，手写入口还报告两条悬空引用。因此“双方都拒绝”也不能作为错误覆盖等价的证据。
5. 两个有效样例均由双方接受；三个既有额外根属性夹具均由双方拒绝。空名和 Unicode 属性名的手写精确路径保持既有行为，但本实验没有要求 Schema 生成相同路径。

## 实际测试结果

- 2026-12-03 从仓库根目录实际运行比较 CLI，得到上述 20 项结果；汇总为 `case_count: 20`、`acceptance_match_count: 18`、`schema_only_invalid: ["empty-ideas"]`、`handwritten_only_invalid: ["graph-only-invalid"]`。
- 两个新增夹具均实际通过 `python -m json.tool` 解析。
- 最终实际运行完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，结果为 **`Ran 27 tests in 0.349s`**、**`OK`**，无失败或跳过。新增 4 项比较测试覆盖全部个案的双方接受状态与诊断、差异夹具差分、汇总和两种 `PYTHONHASHSEED` 下 CLI 输出一致性；既有 23 项测试仍通过。
- `0.349s` 仅为本次测试套件运行记录，不是 Schema 或手写 validator 的性能比较、目标或 SLA。

## 限制

1. 样本只有上述 20 个固定合成案例；12 个 mutation 只改变根字段。未覆盖全部嵌套 Schema 规则、全部手写校验分支、真实项目分布、畸形 JSON、重复键或随机输入，不能据此宣称完整 parity。
2. 本实验的主判定是接受/拒绝布尔值，并并列展示诊断。没有定义 Schema keyword 到手写错误码的通用映射，也没有验证消息、诊断数量、聚合顺序或排序协议等价。
3. Schema 使用当前本地 `jsonschema 4.19.2`；未验证其他引擎、版本、Python 版本或平台。其消息文本可能随版本变化，回归只对本次需要的 keyword 和实例路径做精确断言。
4. `input_unchanged` 只是本次函数调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存行为。
5. 本实验没有测量或比较耗时、吞吐量和内存，也不从 18/20 推断其他输入上的 parity 比例。
6. 当前手写侧是 Spike 08 根检查与 Spike 03 校验器的本地组合，不是独立完整实现，更不是生产集成方案；结果依赖这些本地文件当前版本。

## 未验证假设

- 本实验暂定“接受状态一致”是有用的第一层 parity 指标；真实消费者是否还需要统一错误码、触发路径、消息、数量及排序尚未验证。
- 当前组合手写入口是否应继续作为后续比较基线尚未决定；本任务没有批准这种组合作为 Specry 架构。
- `ideas.minItems` 是否应由手写层补齐，以及空数组在产品流程中的实际语义，仍需独立决策；本任务只记录差异，没有修改校验器。
- 引用目标存在性应继续作为 Schema 外的图检查、移入其他契约层，还是采用其他分层方式尚未决定；`graph-only-invalid` 不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 有证据边界的结论

在这 20 个固定合成样例上，JSON Schema 与当前组合手写 validator 有 18 项接受状态一致、2 项明确不一致；即使一致，也存在路径和诊断覆盖差异。因此当前证据支持“部分样例具有 acceptance parity”，不支持“Schema 与手写 validator 已完整等价”或“差异已关闭”。该结论仅限本 Spike，不是已批准的 Specry 架构结论。
