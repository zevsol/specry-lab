# Topic 04：10、100、1000 unit 规模校验记录

## 范围与结论状态

本文对应任务 4.15，只记录可替换 Phase-0 Spike 在本地合成输入上的一次规模实验。它不批准 Specry 生产 API、引用解析方式、校验器分层、数据模型、性能目标或架构，也不定义 SLA。

实验仅使用 Python 标准库和本地确定性合成数据，没有调用外部模型、付费 API 或公网服务。

## 仓库观察

- `spikes/spike-08-decomposer-validator/src/topic_04_cross_field.py:16-31` 先执行三类来源引用目标检查，再从 Spike 03 校验结果中追加 Task `dependsOn` 的 `dangling_reference`，最后按 `path` 排序。本基准直接复用该组合入口，没有修改校验语义。
- `spikes/spike-08-decomposer-validator/src/引用目标存在性.py:15-58` 分别收集 Idea、Architecture 和 Flow 的非空字符串 ID，再检查 `architecture[].ideaRefs`、`flows[].architectureRefs` 和 `tasks[].flowRefs`。
- `docs/research/spike-08-decomposer-validator/comparisons/topic-04-schema-parity.md` 已记录当前手写组合入口与 JSON Schema 的差异。因此本文的 `valid` 仅表示该组合入口返回零诊断，不表示完整 Schema parity。

## 合成实验方法

基准文件为 `spikes/spike-08-decomposer-validator/benchmarks/topic-04-scale.py`，测试为 `spikes/spike-08-decomposer-validator/tests/test_topic_04_scale.py`。

一个 **unit** 仅在本实验中定义为一组本地合成记录：一个 Idea、一个 Architecture decision、一个 Flow 和一个带一项 Assertion 的 Task，共四条根记录。Architecture 引用本 unit 的 Idea，Flow 引用本 unit 的 Architecture，Task 引用本 unit 的 Flow；第二个及后续 Task 还依赖前一个 Task。每个规模均校验以下两种场景：

| 场景标识 | 固定合成条件 | 预期诊断口径 |
| --- | --- | --- |
| `valid` | 三类来源引用和 Task 依赖均指向现存目标 | 当前组合入口返回零诊断 |
| `missing_target_per_reference` | 只把每 unit 的三类来源引用分别替换为确定性的缺失 ID；Task 依赖保持不变 | 每 unit 三项 `dangling_reference` |

每个场景对同一已解析文档连续调用 `topic_04_cross_field.validate_document` 五次，使用 `time.perf_counter_ns` 分别计时并报告中位数。没有预热轮次。输入构造、用于不变性检查的 `copy.deepcopy`、校验后的相等性比较和 JSON 输出均不在计时区间。计时单位为纳秒；下表为便于阅读转换为毫秒，保留到 `0.000001 ms`，与原始纳秒值对应。

从仓库根目录复现：

```bash
python -B spikes/spike-08-decomposer-validator/benchmarks/topic-04-scale.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_04_scale.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

脚本输出一个机器可读 JSON 对象，包含 `scale_ladder`、计时口径及六个 `cases`。每项包含五次 `durations_ns`、`median_duration_ns`、`diagnostic_count`、按诊断码汇总的 `diagnostic_counts`、四个数组的 `record_counts` 和 `input_unchanged`。计时随运行变化，不要求两次 CLI 输出逐字相同。

## 合成实验观察

2026-12-03 在本地 Python 3.14.4 环境实际单独运行基准脚本，得到：

| unit 数 | 场景 | 五次耗时（ms，按执行顺序） | 中位数（ms） | 诊断数量与分类 |
| ---: | --- | --- | ---: | --- |
| 10 | `valid` | 0.162263、0.128419、0.122097、0.118430、0.132618 | 0.128419 | 0；`{}` |
| 10 | `missing_target_per_reference` | 0.175928、0.153787、0.145211、0.144329、0.143377 | 0.145211 | 30；`dangling_reference: 30` |
| 100 | `valid` | 1.192913、1.138852、1.139082、1.163728、1.129755 | 1.139082 | 0；`{}` |
| 100 | `missing_target_per_reference` | 1.588580、1.489696、1.424234、1.402894、1.402844 | 1.424234 | 300；`dangling_reference: 300` |
| 1000 | `valid` | 11.574116、11.299906、11.908510、12.031569、11.305687 | 11.574116 | 0；`{}` |
| 1000 | `missing_target_per_reference` | 15.158095、14.714679、15.109474、14.061041、14.062633 | 14.714679 | 3000；`dangling_reference: 3000` |

- 三个规模的四个根数组均分别包含 10、100、1000 项，即每个场景实际校验 40、400、4000 条根记录，以及每个 Task 各一项嵌套 Assertion。
- 缺失目标场景的诊断数严格等于注入缺失来源引用的数量 `3N`，且全部归为 `dangling_reference`；有效场景均为零诊断。这里没有把诊断数解释为错误容量或上限。
- 六个案例均报告 `input_unchanged: true`。这只表示调用前后 Python 值相等。
- 专项测试命令实际结果为 **`Ran 3 tests in 0.394s`**、**`OK`**；完整测试命令实际结果为 **`Ran 147 tests in 5.066s`**、**`OK`**，无失败、错误或跳过。新增 3 项规模基准测试，其余既有测试也全部通过。上述套件耗时不是任一校验案例的耗时或 SLA。
- 新增测试覆盖三个规模、两个场景、诊断数量与分类、记录数量、输入不变性、空 unit 生成边界、缺失来源目标与 Task 依赖隔离，以及 CLI JSON 可解析性；未对耗时样本或中位数设置性能门槛。

## 限制

1. 本实验测量的是当前 Spike 08/Spike 03 手写组合入口，不是 JSON Schema 引擎、生产 Decomposer、完整 CLI、JSON 解析或端到端流程。零诊断不关闭任务 4.14 已记录的 Schema/validator 差异。
2. unit 是固定四条根记录加一项嵌套 Assertion 的本实验计数口径，不是所有真实项目共有的工作负载单位。记录文本、引用数和断言数固定，Task 依赖构成单链；未覆盖真实项目分布、深嵌套、多错误组合或不同图密度。
3. 无效场景同时替换每 unit 的全部三类来源引用。诊断数量结果不能外推到部分缺失、依赖目标缺失、其他引用缺陷、诊断上限、截断策略或排序协议，也不证明五次调用分别产生相同诊断集合。
4. 计时来自单进程、单线程、同一输入连续五次调用，没有预热，也没有控制后台负载、CPU 频率、垃圾回收或解释器优化。未测量内存、吞吐量、并发、首次导入或跨进程冷启动。
5. 三个规模和五次重复不足以建立统计性能模型。本文不比较两个场景谁“更快”，不宣称线性扩展，也不从 1000 unit 推断容量上限。
6. `input_unchanged` 不证明对象别名、序列化 round-trip、并发共享或内存行为。结果只适用于本次本地 Python 3.14.4 环境；其他 Python 版本、操作系统和硬件未验证。

## 未验证假设

- 暂定“四条根记录加一项 Assertion 组成一个 unit”适合作为本主题的规模口径；真实消费者是否需要按 Task、Flow、token、文件、引用数量或其他单位计量尚未验证。
- 暂定三类来源引用加单链 Task 依赖适合隔离本主题规模行为；更密图、跨阶段引用或不同目标作用域下的诊断构成和耗时尚未验证。
- 暂定五次调用的中位数足以作为本轮探索性记录；长期性能实验所需预热、样本量、离群值处理和置信区间尚未决定。
- 暂定当前手写组合入口适合作为后续本地实验基线；它是否进入长期 Specry 架构没有由本任务决定。
- 10、100、1000 只是观察点，不是已批准的最小规模、最大规模、容量、吞吐目标或 SLA；真实负载与可接受延迟仍未验证。

## 有证据边界的结论

任务要求的三个规模均已实际执行当前组合校验，并记录五次耗时、中位耗时和诊断数量。观察仅支持“该隔离原型能在这组本地合成规模上重放校验并报告结果”，不支持任何生产性能、完整 Schema 有效性或 Specry 架构结论。
