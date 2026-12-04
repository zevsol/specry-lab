# 嵌套 subflow：失败、重试与取消竞态

## 范围与仓库观察

本材料只对应任务 3.16，是可替换的 Phase-0 合成实验，不批准 Specry 的生产 API、调度语义或并发架构。

- `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 已提供确定性 FIFO 拓扑顺序；`topic_01_failures.py` 已提供按显式事件顺序接受首个终态的单层解释器。本实验复用二者，没有修改既有调度器或失败解释器。
- `spikes/spike-11-topology-benchmarks/src/topic_03_failures.py` 增加层级遍历：成功容器展开其 subflow；未成功容器的全部后代以 `skipped` 闭合，且不做任何尝试。
- `spikes/spike-11-topology-benchmarks/fixtures/topic-03-failures.json` 固定外层 4 个节点、`child` 内层 8 个节点和 `cancelled_container` 内层 2 个节点，共 14 个节点；每次尝试的结果及取消/结果事件顺序均为本地合成数据，不使用随机 seed。
- `spikes/spike-11-topology-benchmarks/tests/test_topic_03_failures.py` 递归检查每层节点集合、最终状态集合和最终事件日志，对每个节点断言最终事件恰好一条，并检查输入不变与重复运行一致。

## 合成契约

单层节点沿用既有契约：`outcomes` 中的 `failure` 或 `success` 驱动各次尝试，数组长度是最大尝试次数；`cancellation.attempt` 和 `cancellation.order` 固定取消与结果的到达顺序。第一个被接受的终态写入 `final_events`，之后的竞态事件只写入 `ignored_events`，不能改写终态。前驱未成功的普通节点以 `skipped` 终止且不执行尝试。

容器节点的 `outcomes` 描述进入 subflow 之前的外层尝试。只有外层容器为 `succeeded` 时才进入其 subflow，并且只展开一次；容器为 `failed`、`cancelled` 或 `skipped` 时，后代递归记为 `skipped`，原因是 `parent_not_succeeded`，尝试次数为 0。容器终态由外层脚本给定，不从内部 `output` 节点自动推导。

| 层级节点 | 合成注入 | 预期终态 | 尝试次数 |
| --- | --- | --- | ---: |
| 外层 `root` | 首次成功 | `succeeded` | 1 |
| 外层 `child` | 进入 subflow 前首次失败、重试成功 | `succeeded` | 2 |
| 外层 `after` | 前驱容器成功 | `succeeded` | 1 |
| 外层 `cancelled_container` | 成功结果与取消竞态，取消先处理 | `cancelled` | 1 |
| `child/recover` | 首次失败，重试成功 | `succeeded` | 2 |
| `child/terminal` | 两次失败；第二次先处理结果再处理取消 | `failed`（`retry_exhausted`） | 2 |
| `child/dependent` | 前驱 `terminal` 失败 | `skipped` | 0 |
| `child/cancel_wins` | 成功结果与取消竞态，取消先处理 | `cancelled` | 1 |
| `child/cancel_dependent` | 前驱被取消 | `skipped` | 0 |
| `child/complete_wins` | 成功结果与取消竞态，结果先处理 | `succeeded` | 1 |
| `child/after_complete` | 前驱成功 | `succeeded` | 1 |
| `child/cancel_retry` | 首次失败；重试时取消先于成功结果 | `cancelled` | 2 |
| `cancelled_container/inner_root` | 容器已取消，不进入 subflow | `skipped`（`parent_not_succeeded`） | 0 |
| `cancelled_container/inner_after` | 容器已取消，不进入 subflow | `skipped`（`parent_not_succeeded`） | 0 |

## 合成实验观察

2026-12-04 在仓库根目录运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-failures.json > /dev/null
python spikes/spike-11-topology-benchmarks/src/topic_03_failures.py
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

夹具解析成功；完整 suite 实际结果为 `Ran 113 tests`、`OK`，其中本任务新增 5 项测试。固定夹具的汇总观察为：14 个层级节点对应 14 条最终事件，每个节点在其所属层恰好出现一次；终态计数为 6 个 `succeeded`、1 个 `failed`、3 个 `cancelled`、4 个 `skipped`。共记录 14 次尝试和 5 个终态后忽略的竞态事件。`child` 只在第二次外层尝试成功后展开一次；`cancelled_container` 的两个后代均为零次尝试。同一夹具重复构建的报告完全相等，输入图和行为脚本未被修改。

这里的“恰好一个最终状态”只指该原型按层级最终事件日志观察到的封闭不变量，不代表节点只执行一次，也不代表外部副作用恰好一次。

## 限制

- 竞态由固定事件顺序串行模拟，没有使用线程、时钟、异步运行时或真实任务取消，因此不能证明真实并发系统不存在竞态。
- 仅覆盖一个固定的 14 节点、两个容器的合成图及脚本化结果，不能推断真实项目分布、失败率、性能或调度公平性。
- 容器失败尝试被限定为进入 subflow 之前；没有验证容器在部分内部节点已执行后失败、重试整个 subflow、恢复部分内部状态或内部副作用重复等场景。
- 外层 `child` 的成功是显式脚本输入，不是由内部 `after_complete` 或其他内部终态计算得出；即使内部存在失败和取消，外层仍可按脚本成功。本实验因此不验证跨层终态映射或入口/出口值传播。
- `parent_not_succeeded` 与后代的 `skipped` 是为封闭本实验所有节点终态而采用的局部规则；未验证跨级别联失败、背压、重算、重试退避或资源回收。
- 忽略日志只说明迟到事件没有改变本原型的终态，不证明真实执行器能安全撤销已经产生的副作用。
- 本实验复用线性 pipeline 任务中的单层事件解释器，因此不是两种独立实现之间的交叉验证。

## 未验证假设与未决产品决策

- “先被接受的终态获胜”是否适合未来 Specry 调度器仍未验证；真实实现可能需要不同的线性化点或取消优先级。
- 容器状态是否应由 subflow 的 `output`、全部内部节点、部分汇合或其他规则推导，仍是产品决策；本实验不替该决策定案。
- 容器失败或取消后，未进入及已部分执行的后代应跳过、取消、回滚、重算还是保留待决状态，仍未验证。
- 显式脚本中的事件顺序能否映射到真实并发取消协议尚未验证，需要另行设计并发原型和对抗性交错测试。

以上结论仅限本地合成实验，不构成已批准的 Specry 架构。
