# Topic 01：10、100、1000 节点调度规模阶梯（任务 1.15）

本文只记录 Spike-11 的可替换 Phase-0 本地合成实验，不构成已批准的 Specry 调度架构、生产 API、性能目标或真实项目结论。

## 实验契约

- 实现：`spikes/spike-11-topology-benchmarks/benchmarks/topic-01-scale.py`。
- 图生成：复用 `spikes/spike-11-topology-benchmarks/src/线性_pipeline.py` 的 `generate_random_linear_graph()`，每个规模独立使用固定 seed **20261203**。
- 调度：复用 `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 的 `schedule(graph, "fifo")`；不设置 `max_steps`，节点成本使用默认值 1。模型仍是串行选择并立即完成，不是并行执行或墙钟计时。
- 固定规模：10、100、1000 个节点。每个 workload 都是一条线性依赖链，因此 N 个节点有 N-1 条边。
- 输出只含确定性计数，不含时间戳、耗时或机器相关测量。标准输出是 JSON；保存的报告位于 `docs/research/spike-11-topology-benchmarks/benchmarks/topic-01-scale.json`。
- 行为测试：`spikes/spike-11-topology-benchmarks/tests/test_topic_01_scale.py`，断言规模顺序、重复构建相等、JSON 往返及每个规模的精确计数。

## 字段定义

| 字段 | 定义 |
| --- | --- |
| `node_count` | 本次生成图中的节点数。 |
| `edge_count` | 本次生成图中的依赖边数；本线性链为 `node_count - 1`。 |
| `completed_count` | 调度结果 `termination.completed_count`，即获得完成记录的节点数。 |
| `failure_count` | 调度结果 `termination.remaining_count`，即调度返回时没有完成记录的节点数。它不是已建模的运行异常、重试失败或取消数量。 |
| `termination_reason` | 调度结果的终止原因；完整执行为 `completed`。 |

本任务早于失败注入任务 1.16，当前调度器没有节点运行失败状态。这里的 `failure_count=0` 只表示三个有效线性图在未设资源上限的调度返回后均无未完成节点，不证明失败处理、重试或取消语义正确。

## 观察结果

2026-12-03 从仓库根目录实际运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-01-scale.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-01-scale.py > docs/research/spike-11-topology-benchmarks/benchmarks/topic-01-scale.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_01_scale.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令成功退出并输出机器可读 JSON；第二条命令用于保存同一报告。专项测试实际运行 **2 项**，报告 `Ran 2 tests in 0.009s` 和 `OK`；完整 Spike 测试套件实际运行 **29 项**，报告 `Ran 29 tests in 0.015s` 和 `OK`，即 29/29 通过。测试耗时只是本次运行器输出，不是调度性能指标。

| 节点数 | 边数 | 完成数 | 未完成数（`failure_count`） | 终止原因 |
| ---: | ---: | ---: | ---: | --- |
| 10 | 9 | 10 | 0 | `completed` |
| 100 | 99 | 100 | 0 | `completed` |
| 1000 | 999 | 1000 | 0 | `completed` |

仅在这三个固定合成 workload 中，FIFO 调度返回的完成数等于节点数，边数均等于节点数减一，未完成数均为零。所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 限制

- 本实验没有测量耗时、吞吐、内存、调度开销或渐近复杂度；1000 节点案例成功完成不构成性能或生产可扩展性证据。
- 每个规模只有一条线性链和一个固定 seed，没有分支、汇合、多个同时就绪节点或真实项目分布；相同 seed 独立生成的不同规模图也不应被解释为严格的嵌套样本。
- 本报告只执行 FIFO，没有在此规模阶梯上比较 critical-path 或其他策略，不能据此选择调度策略。
- 没有并行 worker、非零执行时长、资源竞争、动态到达、节点异常、重试、取消或背压；完成数只是串行立即完成模型中的记录数。
- `failure_count` 复用未完成计数只是为了给当前规模报告提供明确、可重放的字段，不能替代后续失败注入实验的逐节点最终状态。
- 固定 seed 与重复报告相等只证明当前本地实现和输入可重复，不承诺跨 Python 版本、跨平台或跨实现的随机序列兼容性。

## 未验证假设

- 以节点数作为唯一规模维度只是本任务选择；边密度、图宽深度、节点成本和状态大小是否应独立变化仍未验证。
- 10、100、1000 的阶梯满足本次计数验收，但其代表性、更大规模行为及合适样本数量仍未验证。
- 将未完成节点数命名为 `failure_count` 是当前报告的局部约定；未来失败、资源上限和取消是否应拆分指标仍是开放问题。
- FIFO 是否适合 Specry、固定 seed 线性图是否足以支持产品调度决策，均未由本探索性实验决定。
