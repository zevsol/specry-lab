# fan-out 与 fan-in：失败、重试与取消竞态

## 范围与仓库观察

本材料只对应任务 2.16，是可替换的 Phase-0 合成实验，不批准 Specry 的生产 API、调度语义或并发架构。

- `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 已提供通用 DAG 的确定性 FIFO 拓扑顺序；本实验通过既有 `topic_01_failures.run_failure_scenario` 复用该顺序，没有修改调度器或既有失败解释器。
- `spikes/spike-11-topology-benchmarks/src/topic_01_failures.py` 的脚本解释器按显式事件顺序接受首个终态，并记录终态后到达的忽略事件；`topic_02_failures.py` 只负责加载本拓扑夹具和输出报告。
- `spikes/spike-11-topology-benchmarks/fixtures/topic-02-failures.json` 固定 7 个节点、10 条依赖边、每次尝试的结果及取消/结果事件顺序，不使用随机 seed。
- `spikes/spike-11-topology-benchmarks/tests/test_topic_02_failures.py` 对每个节点断言最终事件数量恰好为 1，并检查输入不变与重复运行一致。

## 合成契约

图形为 `root → {recover, terminal, cancel_wins, complete_wins, cancel_retry} → join`。节点的每次尝试由 `outcomes` 中的 `failure` 或 `success` 驱动，数组长度就是最大尝试次数。`cancellation.attempt` 指定注入取消的尝试，`cancellation.order` 指定 `cancel` 与 `result` 的先后顺序。第一个被接受的终态写入 `final_events`；同一节点之后的竞态事件只写入 `ignored_events`，不能改写终态。任一前驱未成功时，后继以 `skipped` 终止且不执行尝试。

| 节点 | 合成注入 | 预期终态 | 尝试次数 |
| --- | --- | --- | ---: |
| `root` | 首次成功，扇出到五个分支 | `succeeded` | 1 |
| `recover` | 首次失败，重试成功 | `succeeded` | 2 |
| `terminal` | 两次失败；第二次先处理结果再处理取消 | `failed`（`retry_exhausted`） | 2 |
| `cancel_wins` | 成功结果与取消竞态，取消先处理 | `cancelled` | 1 |
| `complete_wins` | 成功结果与取消竞态，结果先处理 | `succeeded` | 1 |
| `cancel_retry` | 首次失败；重试时取消先于成功结果 | `cancelled` | 2 |
| `join` | 五个分支全部扇入，但至少一个前驱未成功 | `skipped` | 0 |

## 合成实验观察

2026-12-03 在仓库根目录运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-02-failures.json > /dev/null
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

夹具解析成功；完整 suite 实际结果为 `Ran 72 tests`、`OK`，其中本任务新增 4 项测试。固定夹具的观测为：7 个节点对应 7 条最终事件，每个节点名称恰好出现一次；终态计数为 3 个 `succeeded`、1 个 `failed`、2 个 `cancelled`、1 个 `skipped`。共记录 9 次尝试和 4 个终态后忽略的竞态事件；`join` 在五个分支均已终止后最后处理，同一夹具重复构建的报告完全相等。

这里的“恰好一个最终状态”只指该原型最终事件日志的可观察不变量，不代表节点只执行一次，也不代表外部副作用恰好一次。分支重试会产生多次尝试，汇点的 `skipped` 也不代表 partial、quorum 或 best-effort 汇合语义。

## 限制

- 竞态由固定事件顺序串行模拟，没有使用线程、时钟、异步运行时或真实任务取消，因此不能证明真实并发系统不存在竞态。
- 仅覆盖一个 7 节点合成图及脚本化结果，不能推断真实项目分布、失败率、性能或调度公平性。
- `skipped` 是本实验为封闭所有节点终态而采用的局部规则；未验证跨级别联失败、背压、重算、重试退避或资源回收。
- 忽略日志只说明迟到事件没有改变本原型的终态，不证明真实执行器能安全撤销已经产生的副作用。
- 本实验复用线性 pipeline 任务中的通用事件解释器，因此它验证的是该解释器在扇出/扇入图上的局部行为，不是第二种独立实现之间的交叉验证。

## 未验证假设与未决产品决策

- “先被接受的终态获胜”是否适合未来 Specry 调度器仍未验证；真实实现可能需要不同的线性化点或取消优先级。
- fan-in 在部分前驱失败或被取消时应跳过、取消、重算、等待恢复还是允许部分汇合，仍是产品决策；本实验不替该决策定案。
- 显式脚本中的事件顺序能否映射到真实并发取消协议尚未验证，需要另行设计并发原型和对抗性交错测试。

以上结论仅限本地合成实验，不构成已批准的 Specry 架构。
