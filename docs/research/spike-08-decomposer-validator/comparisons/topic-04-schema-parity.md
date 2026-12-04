# Topic 04：JSON Schema 与手写 validator parity 比较

## 范围与结论状态

本文对应任务 4.14，比较同一批本地合成输入在 JSON Schema 引擎与当前组合手写 validator 下的行为。该工作属于可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、引用解析方式、校验器分层、诊断协议或架构，也没有修改现有 validator 来关闭所发现的差异。

实验使用本机已有的 `jsonschema 4.19.2`，没有安装依赖，没有调用外部模型、付费 API 或公网服务。Schema 的 `$ref` 均为文档内部引用；实验未进行远程 Schema 解析。

## 仓库观察

| 来源 | 可定位观察 |
| --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-62` | `$defs/id` 要求非空字符串，`references` 要求至少一项且数组项唯一，`optionalReferences` 允许空数组；这些规则约束引用形状，不比较引用值与其他数组中的目标 ID。 |
| 同一 Schema 的 `:80-96`、`:158-172`、`:178-199` | Architecture、Flow 和 Task 分别把 `ideaRefs`、`architectureRefs`、`flowRefs` 列为必填字段并引用公共引用定义；Task 的 `dependsOn` 使用可选引用定义。 |
| 同一 Schema 的 `:80-113`、`:158-177`、`:178-214` | 三类 unit 对象均设置 `additionalProperties: false`，并声明各自字段结构；Schema 文本没有表达跨数组的引用目标存在性。 |
| `spikes/spike-08-decomposer-validator/src/引用目标存在性.py:15-58` | 隔离手写入口分别收集 Idea、Architecture 和 Flow 的非空字符串 ID，检查三类内部来源引用；它先检查每个引用值是否为非空字符串，再做原始字符串精确成员检查。 |
| 同一文件的 `:26-31` | 手写入口用 `record.get(field, [])` 取得引用字段并直接 `enumerate`；缺失字段得到空数组，但字段容器本身没有类型守卫。字符串和对象会被迭代，数字会触发 Python 异常。 |
| `spikes/spike-08-decomposer-validator/src/topic_04_cross_field.py:16-31` | 当前组合入口在上述检查之外，只从 Spike 03 validator 筛选 Task `dependsOn` 的 `dangling_reference`，再按 `path` 排序；它不执行完整 Schema，也不补齐其他结构诊断。 |

这些是当前实现的范围观察，不代表上述范围已经成为长期产品边界。

## 比较对象与判定口径

| 一侧 | 本次实际入口 | 输出判定 |
| --- | --- | --- |
| JSON Schema | `jsonschema.Draft202012Validator` 执行 `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json`；先调用 `check_schema`，再对每个输入执行 `iter_errors` | 无 Schema error 为 `valid: true`，否则为 `valid: false`；保留 `keyword`、实例 JSON Pointer 和 Schema JSON Pointer。 |
| 手写 validator | `spikes/spike-08-decomposer-validator/src/compare_topic_04_schema_parity.py` 调用 `topic_04_cross_field.validate_document` | 无诊断为 `valid: true`，有诊断为 `valid: false`；保留既有 `code`、`path` 和 `message`。若入口抛出异常，则记录 `valid: null`、异常类型和消息。 |

**acceptance parity** 仅指两侧都得到相同的接受/拒绝布尔结果，不指错误码、消息、数量、排序或路径相同。手写侧异常不是“拒绝”，也不计入 acceptance parity。比较 harness 捕获异常只是为了完成全语料观察并生成机器可读报告，不是给 validator 增加生产错误处理或回退行为。

Schema 的 `absolute_path` 与手写 `path` 都规范化为 RFC 6901 字符串后并列展示；没有对两侧消息做字符串等价假设。

## 输入集合与本地复现

比较脚本输出一个确定性 JSON 对象，包含引擎版本、16 个 `cases` 及汇总；每项同时列出两侧结果和输入不变性，不包含时间戳或耗时。输入由以下固定来源组成，没有只汇总类别而省略个案：

| 来源 | 个案 |
| --- | --- |
| `fixtures/引用目标存在性-valid.json` | `base-valid`。 |
| `fixtures/mutations/topic-04.json` 的 9 个 mutation | 3 个 `missing-*`、3 个 `additional-*`、3 个 `type-*`；脚本用 `#/mutations/{index}` 记录各项来源。 |
| `fixtures/引用目标存在性-invalid.json` 及三个既有边界夹具 | `target-missing-invalid`、`boundary-null`、`boundary-empty`、`boundary-unicode`。 |
| `fixtures/topic-04-cross-field-valid.json`、`fixtures/topic-04-cross-field-invalid.json` | `cross-field-valid`、`cross-field-invalid`。 |

上表 `fixtures/` 均相对于 `spikes/spike-08-decomposer-validator/`。本任务没有新增或修改夹具；专项测试逐项核对 9 个 mutation 的文档、类别、声明路径和来源指针。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_topic_04_schema_parity.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_04_schema_parity.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 有效和无效样例逐项观察

下表是 2026-12-03 实际执行比较脚本的观察。“接受”只表示该校验入口返回 `valid: true`，不等于已批准的产品语义有效；`[]` 表示零诊断。除两个明确标为 valid 的夹具外，其余 14 项都是定向构造的无效输入。

| 个案 ID | 输入条件 | JSON Schema 观察 | 手写 validator 观察 | acceptance parity |
| --- | --- | --- | --- | --- |
| `base-valid` | 三类内部来源引用均指向现存目标，结构有效 | 接受；`[]` | 接受；`[]` | 是 |
| `missing-architecture-0-ideaRefs` | 缺少 `/architecture/0/ideaRefs` | 拒绝；`required @ /architecture/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `missing-flows-0-architectureRefs` | 缺少 `/flows/0/architectureRefs` | 拒绝；`required @ /flows/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `missing-tasks-0-flowRefs` | 缺少 `/tasks/0/flowRefs` | 拒绝；`required @ /tasks/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-00` | 额外 `/architecture/0/synthetic_0_1ccf15df` | 拒绝；`additionalProperties @ /architecture/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-01` | 额外 `/flows/0/synthetic_1_5e7cfac1` | 拒绝；`additionalProperties @ /flows/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `additional-02` | 额外 `/tasks/0/synthetic_2_a2079d96` | 拒绝；`additionalProperties @ /tasks/0` | **接受**；`[]` | **否：仅 Schema 拒绝** |
| `type-architecture-0-ideaRefs` | `ideaRefs` 改为字符串 `synthetic-type-mutation` | 拒绝；一项 `type @ /architecture/0/ideaRefs` | 拒绝；23 项 `dangling_reference`，把每个字符当作引用，路径索引为 0–22 并按路径字符串排序 | **接受状态一致；诊断类别、数量和路径不同** |
| `type-flows-0-architectureRefs` | `architectureRefs` 改为数字 `17` | 拒绝；`type @ /flows/0/architectureRefs` | **异常**；`valid: null`，`TypeError: 'int' object is not iterable`，无诊断 | **否：Schema 拒绝，手写侧未返回校验结果** |
| `type-tasks-0-flowRefs` | `flowRefs` 改为对象 `{"synthetic":"type-mutation"}` | 拒绝；`type @ /tasks/0/flowRefs` | 拒绝；把键 `synthetic` 当作引用，一项 `dangling_reference @ /tasks/0/flowRefs/0` | **接受状态一致；诊断类别和路径不同** |
| `target-missing-invalid` | 结构有效，但 Idea 引用改为不存在的 `idea.synthetic.missing` | **接受**；`[]` | **拒绝**；`dangling_reference @ /architecture/0/ideaRefs/0` | **否：仅手写 validator 拒绝** |
| `boundary-null` | `/architecture/0/ideaRefs/0` 为 `null` | 拒绝；`type`，路径指向该引用元素 | 拒绝；`invalid_reference`，路径相同 | **接受状态一致；诊断类别不同** |
| `boundary-empty` | `/flows/0/architectureRefs/0` 为空字符串 | 拒绝；`minLength`，路径指向该引用元素 | 拒绝；`invalid_reference`，路径相同 | **接受状态一致；诊断类别不同** |
| `boundary-unicode` | 首项 Idea 引用精确匹配 NFC ID，第二项使用原始不同但 NFC 等价的 NFD 字符串 | **接受**；`[]` | **拒绝**；只在 `/architecture/0/ideaRefs/1` 返回 `dangling_reference` | **否：仅手写 validator 拒绝** |
| `cross-field-valid` | 两个 Task 的来源引用及前向 `dependsOn` 均有现存目标，结构有效 | 接受；`[]` | 接受；`[]` | 是 |
| `cross-field-invalid` | 结构有效，但 Idea 来源目标和 Task 依赖目标均不存在 | **接受**；`[]` | **拒绝**；两项 `dangling_reference`，路径为 `/architecture/0/ideaRefs/0`、`/tasks/1/dependsOn/0` | **否：仅手写 validator 拒绝** |

16 项中：双方共同接受 2 项、共同拒绝 4 项，acceptance parity 共 6 项；仅 Schema 拒绝 6 项，仅手写 validator 拒绝 3 项，手写侧异常 1 项。按单侧统计，Schema 接受 5 项、拒绝 11 项；手写侧接受 8 项、拒绝 7 项、异常 1 项。所有 16 项两侧均观察到 `input_unchanged: true`，包括抛出异常的案例。

## 合成实验观察

1. 三个缺失引用数组案例均由 Schema 拒绝、由手写侧接受。当前 `record.get(field, [])` 把缺失字段当作空引用数组，组合入口没有另一层 `required` 检查。
2. 三个额外属性案例均由 Schema 拒绝、由手写侧接受，直接显示当前组合没有实施这些 unit 对象的 `additionalProperties: false`。
3. 非数组引用容器暴露三种不同手写行为：字符串被逐字符迭代并产生 23 项缺失目标诊断；对象键被当作一个引用并产生一项诊断；数字不可迭代并抛出 `TypeError`。前两项虽然与 Schema 一样给出拒绝状态，却不是对容器类型错误的等价诊断；数字案例连校验结果都未返回。
4. `target-missing-invalid` 与 `cross-field-invalid` 表明，结构有效的未知目标可以通过 Schema，而当前手写侧能分别定位来源引用和 Task 依赖。Schema 的接受不表示目标存在。
5. `boundary-null` 与 `boundary-empty` 在双方均被拒绝且实例路径相同，但 Schema 分别报告 `type`、`minLength`，手写侧统一报告 `invalid_reference`。共同拒绝不等于诊断协议一致。
6. Unicode 案例中，Schema 接受两个形状有效且原始不同的字符串；手写侧精确命中 NFC 形式，并把 NFD 形式报告为缺失目标。本实验没有据此决定长期 ID 规范化规则。
7. 两个共同接受样例分别覆盖最小有效来源引用和含有效前向依赖的引用图；这些零诊断结果只适用于当前 Schema 与当前手写组合。

## 实际测试结果

- 2026-12-03 从仓库根目录实际运行比较 CLI，得到上述 16 项结果；汇总为 `case_count: 16`、`acceptance_match_count: 6`、6 个 `schema_only_invalid`、3 个 `handwritten_only_invalid` 和 1 个 `handwritten_errors`，引擎版本为 `jsonschema 4.19.2`。
- 专项命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_04_schema_parity.py' -v` 实际结果为 **`Ran 4 tests in 0.361s`**、**`OK`**。测试覆盖全部个案的双方接受状态、关键诊断和异常、9 个 mutation 的来源对应、汇总，以及两种 `PYTHONHASHSEED` 下 CLI 输出一致性。
- 完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v` 实际结果为 **`Ran 144 tests in 4.780s`**、**`OK`**，无失败、错误或跳过；其中新增 4 项比较测试，完整套件其余测试也全部通过。
- 上述耗时仅为本次本地测试运行记录，不是 Schema 或手写 validator 的性能比较、目标或 SLA。

## 限制

1. 样本只有上述 16 个固定合成案例；9 个 mutation 只覆盖一条 Architecture、一条 Flow 和一条 Task 上的引用字段或其父对象，未覆盖全部 Schema 规则、全部手写分支或真实项目分布。
2. 主判定是接受/拒绝布尔值，异常另列；并列展示关键诊断不代表定义了 Schema keyword 到手写错误码的通用映射。四个共同拒绝案例均存在诊断类别、数量或路径差异，本实验没有证明消息、聚合、排序或定位协议等价。
3. `valid: null` 与 `handwritten_errors` 是本比较报告的观察约定，不是新增 validator 诊断码或生产错误契约。异常消息来自当前 Python 环境，未定义为跨版本稳定文本。
4. Schema 使用当前本地 `jsonschema 4.19.2`；未验证其他引擎、版本、Python 实现或平台。字符串和对象的迭代行为以及数字异常消息也不应外推为其他语言 validator 的行为。
5. 比较输入均为已解析 JSON 值；未覆盖畸形 JSON、重复键、非对象根值、循环 Python 引用、随机输入或远程 `$ref`。任务 4.13 的深度、长数组与多错误探针不在这 16 项 parity 输入内，不能混入本次统计。
6. `dependsOn` 只由两个 cross-field 案例覆盖；`skillRefs`、`platformRefs`、ID 全局唯一性、DAG 环路、外部注册表和跨文档目标不在本次组合校验范围内。
7. `input_unchanged` 只是本次函数调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存行为；异常后的进程恢复和资源状态也未验证。
8. 本实验没有测量或比较耗时、吞吐量和内存，也不从 6/16 推断其他输入上的 parity 比例。完整套件耗时不能用于两侧性能推断。
9. 当前手写侧是 Spike 08 来源引用检查与 Spike 03 Task 依赖检查的本地组合，不是独立完整实现，更不是生产集成方案；结果依赖这些本地文件当前版本。本任务只记录差异，没有宣称差异已关闭。

## 未验证假设

- 本实验暂定“接受状态一致”是有用的第一层 parity 指标，并把未处理异常单独分类；真实消费者是否还需要统一错误码、触发路径、消息、数量、排序及异常协议尚未验证。
- 当前组合手写入口是否应继续作为后续比较基线尚未决定；本任务没有批准这种组合作为 Specry 架构。
- 缺失引用字段、额外属性和非数组容器应由哪一层诊断，以及遇到容器类型错误后是否继续图检查，均需独立决策；本实验没有提出或实施修复方案。
- 字符串或对象被意外迭代后产生的 `dangling_reference` 应被抑制、替换还是与其他诊断聚合，尚未验证；这些派生诊断不构成目标存在性结论。
- 三类来源引用和 Task 依赖是否必须指向当前预期阶段、是否采用原始字符串精确相等，以及 Unicode 规范化、大小写折叠和空白清理语义，均需独立决策。
- 引用目标存在性应继续作为 Schema 外的图检查、移入其他契约层，还是采用其他分层方式尚未决定；手写侧检出缺失目标不构成架构选择。
- 本机 `jsonschema` 仅用于研究重放；是否成为任何长期工具依赖尚未评估。

## 有证据边界的结论

在这 16 个固定合成样例上，JSON Schema 与当前组合手写 validator 有 6 项接受状态一致、9 项接受状态明确不一致，另有 1 项因手写侧异常而没有可比校验结果。即使接受状态一致，四个共同拒绝案例也都存在诊断类别、数量或路径差异。

当前证据具体定位了必填引用字段、unit 额外属性、非数组引用容器、未知引用目标和原始字符串 Unicode 比较的行为差异；它支持“Schema 的形状检查与当前手写目标检查在这批样例上互补但不等价”，不支持“Schema 与手写 validator 已完整等价”或“差异已关闭”。该结论仅限本 Spike，不是已批准的 Specry 架构结论。
