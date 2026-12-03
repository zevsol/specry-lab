# Topic 03：10、100、1000 unit 规模校验记录

## 范围与结论状态

本文对应任务 3.15，只记录可替换 Phase-0 Spike 在本地合成输入上的一次规模实验。它不批准 Specry 生产 API、ID 命名空间、校验器分层、数据模型、性能目标或架构，也不定义 SLA。

## 仓库观察

- `spikes/spike-08-decomposer-validator/src/topic_03_cross_field.py:24-30` 先执行四类根记录的全局 ID 查重，再从 Spike 03 校验结果中追加 `dangling_reference` 图目标诊断，最后按 `path` 排序。本基准直接复用该组合入口，没有修改校验语义。
- `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:4-31` 对 `ideas`、`architecture`、`flows`、`tasks` 的非空字符串 ID 使用同一映射检查精确重复，并对后续重复项返回 `duplicate_unit_id`。
- `docs/research/spike-08-decomposer-validator/comparisons/topic-03-schema-parity.md` 已记录当前手写组合入口与 JSON Schema 的差异。因此本文的 `valid` 仅表示该组合入口返回零诊断，不表示完整 Schema parity。

## 合成实验方法

基准文件为 `spikes/spike-08-decomposer-validator/benchmarks/topic-03-scale.py`，测试为 `spikes/spike-08-decomposer-validator/tests/test_topic_03_scale.py`。

一个 **unit** 仅在本实验中定义为一组本地合成记录：一个 Idea、一个 Architecture decision、一个 Flow 和一个带一项 Assertion 的 Task，共四条根记录。Architecture 引用本 unit 的 Idea，Flow 引用本 unit 的 Architecture，Task 引用本 unit 的 Flow。Task 的 `dependsOn` 均为空数组，以避免重复 Task ID 派生额外的依赖目标诊断。每个规模均校验以下两种场景：

| 场景标识 | 固定合成条件 | 预期诊断口径 |
| --- | --- | --- |
| `valid` | 四类根记录 ID 全部两两不同，且本组合入口检查的引用目标均存在 | 当前组合入口返回零诊断 |
| `duplicate_task_id_per_unit` | 只把每个 Task ID 改为本 unit 的 Flow ID，其余结构和引用不变 | 每 unit 一项 `duplicate_unit_id`，无图目标诊断 |

每个场景对同一已解析文档连续调用 `topic_03_cross_field.validate_document` 五次，使用 `time.perf_counter_ns` 分别计时并报告中位数。没有预热轮次。输入构造、用于不变性检查的 `copy.deepcopy`、校验后的相等性比较和 JSON 输出均不在计时区间。计时单位为纳秒；下表为便于阅读转换为毫秒，保留到 `0.000001 ms`，与原始纳秒值对应。

从仓库根目录复现：

```bash
python -B spikes/spike-08-decomposer-validator/benchmarks/topic-03-scale.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_03_scale.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

脚本输出一个机器可读 JSON 对象，包含 `scale_ladder`、计时口径及六个 `cases`。每项包含五次 `durations_ns`、`median_duration_ns`、`diagnostic_count`、按诊断码汇总的 `diagnostic_counts`、四个数组的 `record_counts` 和 `input_unchanged`。计时随运行变化，不要求两次 CLI 输出逐字相同。

## 合成实验观察

2026-12-03 在本地 Python 3.14.4 环境实际运行基准，得到：

| unit 数 | 场景 | 五次耗时（ms，按执行顺序） | 中位数（ms） | 诊断数量与分类 |
| ---: | --- | --- | ---: | --- |
| 10 | `valid` | 0.161770、0.110405、0.103293、0.102090、0.102361 | 0.103293 | 0；`{}` |
| 10 | `duplicate_task_id_per_unit` | 0.118110、0.111869、0.119612、0.104103、0.102581 | 0.111869 | 10；`duplicate_unit_id: 10` |
| 100 | `valid` | 1.022724、0.959396、0.954226、0.945570、0.945590 | 0.954226 | 0；`{}` |
| 100 | `duplicate_task_id_per_unit` | 1.024988、1.004239、0.976037、0.975075、0.981487 | 0.981487 | 100；`duplicate_unit_id: 100` |
| 1000 | `valid` | 10.154292、9.445513、9.451073、10.294123、10.642170 | 10.154292 | 0；`{}` |
| 1000 | `duplicate_task_id_per_unit` | 9.939262、10.022186、11.272343、9.672856、9.707952 | 9.939262 | 1000；`duplicate_unit_id: 1000` |

- 三个规模的四个根数组均分别包含 10、100、1000 项，即每个场景实际校验 40、400、4000 条根记录，以及每个 Task 各一项嵌套 Assertion。
- 重复 ID 场景的诊断数严格等于注入缺陷的 unit 数，且全部归为 `duplicate_unit_id`；有效场景均为零诊断。这里没有把诊断数解释为错误容量或上限。
- 六个案例均报告 `input_unchanged: true`。这只表示调用前后 Python 值相等。
- 专项测试命令实际结果为 **`Ran 3 tests in 0.313s`**、**`OK`**；完整测试命令实际结果为 **`Ran 107 tests in 3.751s`**、**`OK`**，无失败、错误或跳过。新增 3 项规模基准测试，既有 104 项测试仍通过。上述套件耗时不是任一校验案例的耗时或 SLA。
- 新增测试覆盖三个规模、两个场景、诊断数量与分类、记录数量、输入不变性、空 unit 生成边界、重复 ID 与图错误隔离以及 CLI JSON 可解析性；未对耗时样本或中位数设置性能门槛。
- 实验只使用本地确定性合成数据与 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 限制

1. 本实验测量的是当前 Spike 08/Spike 03 手写组合入口，不是 JSON Schema 引擎、生产 Decomposer、完整 CLI、JSON 解析或端到端流程。零诊断不关闭任务 3.14 已记录的 Schema/validator 差异。
2. unit 是固定四条根记录加一项嵌套 Assertion 的本实验计数口径，不是所有真实项目共有的工作负载单位。记录文本、引用数和断言数固定，Task 均无依赖；未覆盖真实项目分布、深嵌套、多错误组合或不同图密度。
3. 无效场景只让每个 Task 复用本 unit 的 Flow ID。诊断数量结果不能外推到其他重复位置、悬空引用、诊断上限、截断策略或排序协议，也不证明五次调用分别产生相同诊断集合。
4. 计时来自单进程、单线程、同一输入连续五次调用，没有预热，也没有控制后台负载、CPU 频率、垃圾回收或解释器优化。未测量内存、吞吐量、并发、首次导入或跨进程冷启动。
5. 三个规模和五次重复不足以建立统计性能模型。本文不比较两个场景谁“更快”，不宣称线性扩展，也不从 1000 unit 推断容量上限。
6. `input_unchanged` 不证明对象别名、序列化 round-trip、并发共享或内存行为。结果只适用于本次本地 Python 3.14.4 环境；其他 Python 版本、操作系统和硬件未验证。

## 未验证假设

- 暂定“四条根记录加一项 Assertion 组成一个 unit”适合作为本主题的规模口径；真实消费者是否需要按 Task、Flow、token、文件或其他单位计量尚未验证。
- 暂定无 Task 依赖的固定局部图适合隔离全局 ID 查重规模行为；带依赖链或更密图时的诊断构成和耗时尚未验证。
- 暂定五次调用的中位数足以作为本轮探索性记录；长期性能实验所需预热、样本量、离群值处理和置信区间尚未决定。
- 暂定当前手写组合入口适合作为后续本地实验基线；它是否进入长期 Specry 架构没有由本任务决定。
- 10、100、1000 只是观察点，不是已批准的最小规模、最大规模、容量、吞吐目标或 SLA；真实负载与可接受延迟仍未验证。

## 有证据边界的结论

任务要求的三个规模均已实际执行当前组合校验，并记录五次耗时、中位耗时和诊断数量。观察仅支持“该隔离原型能在这组本地合成规模上重放校验并报告结果”，不支持任何生产性能、完整 Schema 有效性或 Specry 架构结论。
