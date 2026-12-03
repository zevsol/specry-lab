# Topic 03：10、100、1000 节点调度规模阶梯（任务 3.15）

本文只记录 Spike-11 的可替换 Phase-0 本地合成实验，不构成已批准的 Specry 调度架构、生产 API、性能目标或真实项目结论。

## 实验契约

- 实现：`spikes/spike-11-topology-benchmarks/benchmarks/topic-03-scale.py`。
- 图生成：复用 `spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py` 的 `generate_random_nested_subflow_graph()`，每个规模独立使用固定 seed **20261203**。
- 调度：复用 `spikes/spike-11-topology-benchmarks/src/topic_03_schedule.py` 的 `schedule_nested(graph, "fifo")`；不设置 `max_steps`，节点成本使用默认值 1。模型是分层串行选择并立即完成，不是并行执行或墙钟计时。
- 固定规模：内外层合计 10、100、1000 个节点。目标总节点数为 N 时，`branch_count=N-5`；外层固定为 3 个节点、2 条边，内层为 `N-3` 个节点、`2(N-5)` 条边，因此总边数为 `2N-8`。
- 输出只含确定性计数，不含时间戳、耗时或机器相关测量。标准输出是 JSON；保存的报告位于 `docs/research/spike-11-topology-benchmarks/benchmarks/topic-03-scale.json`。
- 行为测试：`spikes/spike-11-topology-benchmarks/tests/test_topic_03_scale.py`，断言规模顺序、重复构建相等、JSON 往返、各层合计计数，以及生成器支持的最小六节点图边界。

## 字段定义

| 字段 | 定义 |
| --- | --- |
| `node_count` | 递归统计外层及所有 subflow 的声明节点总数，包含承载内部图的 `child` 节点。 |
| `edge_count` | 递归统计外层及所有 subflow 的依赖边总数；本两层图为 `2 * node_count - 8`。 |
| `completed_count` | 递归汇总各层 `termination.completed_count`，即获得完成记录的节点总数。 |
| `failure_count` | 递归汇总各层 `termination.remaining_count`，即调度返回时没有完成记录的节点总数。它不是已建模的运行异常、重试失败或取消数量。 |
| `termination_reason` | 所有已返回层均为 `completed` 时为 `completed`，否则为 `resource_limit`。本报告三档均为前者。 |

本任务早于失败注入任务 3.16，当前规模脚本没有注入节点运行失败、重试失败或取消竞态。这里的 `failure_count=0` 只表示三个有效嵌套图在未设资源上限的调度返回后均无未完成节点，不证明失败处理、重试或取消语义正确。

## 观察结果

2026-12-03 从仓库根目录实际运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-03-scale.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-03-scale.py > docs/research/spike-11-topology-benchmarks/benchmarks/topic-03-scale.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_03_scale.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令成功退出并输出机器可读 JSON，第二条命令保存同一报告。专项测试实际运行 **3 项**，报告 `Ran 3 tests in 0.050s` 和 `OK`；完整 Spike 测试套件实际运行 **108 项**，报告 `Ran 108 tests in 0.139s` 和 `OK`，即 108/108 通过。测试耗时只是本次运行器输出，不是调度性能指标。

| 节点数 | 边数 | 完成数 | 未完成数（`failure_count`） | 终止原因 |
| ---: | ---: | ---: | ---: | --- |
| 10 | 12 | 10 | 0 | `completed` |
| 100 | 192 | 100 | 0 | `completed` |
| 1000 | 1992 | 1000 | 0 | `completed` |

仅在这三个固定合成 workload 中，FIFO 分层调度返回的完成数等于内外层节点总数，边数符合 `2N-8`，未完成数均为零。所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 限制

- 本实验没有测量耗时、吞吐、内存、调度开销或渐近复杂度；1000 节点案例成功完成不构成性能或生产可扩展性证据。
- 每个规模只有一个固定 seed 的两层图；外层始终是单链，规模只改变内层对称分支宽度，没有增加嵌套深度、多个 subflow 或真实项目分布。相同 seed 独立生成的不同规模图也不是严格的嵌套样本。
- 本报告只执行 FIFO，没有在此规模阶梯上比较 critical-path 或其他策略，不能据此选择调度策略。
- 没有并行 worker、非零执行时长、资源竞争、动态到达、节点异常、重试、取消或背压；完成数只是分层串行立即完成模型中的记录数。
- `failure_count` 复用各层未完成计数只是为了给当前规模报告提供明确、可重放的字段，不能替代后续失败注入实验的逐节点最终状态。
- 固定 seed 与重复报告相等只证明当前本地实现和输入可重复，不承诺跨 Python 版本、跨平台或跨实现的随机序列兼容性。

## 未验证假设

- 以内外层总节点数作为唯一规模维度只是本任务选择；边密度、嵌套深度、图宽深度、节点成本和状态大小是否应独立变化仍未验证。
- 10、100、1000 的阶梯满足本次计数验收，但其代表性、更大规模行为及合适样本数量仍未验证。
- 将各层未完成节点数汇总并命名为 `failure_count` 是当前报告的局部约定；未来失败、资源上限和取消是否应拆分指标仍是开放问题。
- FIFO、同步分层执行及当前嵌套图形状是否适合 Specry，均未由本探索性实验决定。
