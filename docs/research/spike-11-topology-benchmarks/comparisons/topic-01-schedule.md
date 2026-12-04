# Topic 01：FIFO 与 critical-path 完成序列比较

本文仅记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API 或性能结论。

## 比较契约与相同 workload

比较实现位于 `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py`，输入配置与预期序列位于 `spikes/spike-11-topology-benchmarks/fixtures/topic-01-schedule.json`。`build_comparison()` 只生成一次图，并把同一个图对象依次传给两种策略；测试还断言调度前后图内容不变。

| 项目 | 本实验的固定定义 |
| --- | --- |
| workload | 复用 `generate_random_linear_graph(seed=20261203, node_count=6)`，生成六个节点、五条相邻依赖边；`raw="raw-d9714b40"`。节点名、后缀和边顺序均由固定 seed 决定。 |
| 节点成本 | 每个节点的 `node_cost=1`。它只用于计算 critical-path 排名，不是测得的执行耗时。 |
| FIFO | 就绪节点按入队序号先进先出；初始就绪节点按 `nodes` 数组顺序入队，后续节点在前驱完成后入队。 |
| critical-path | 单位成本 bottom-level 排名为 `rank(n) = node_cost + max(rank(successors))`，无后继时最大值按 0 计；优先选择排名较大的就绪节点，排名相同再按 FIFO 入队序号选择。 |
| 完成记录 | 每轮从就绪集合选一个节点并立即记为完成，再激活其已满足依赖的后继。`steps[].ready_before` 记录选择前的就绪集合，`completion_sequence` 记录完成节点名称。 |

本实验没有模拟并行 worker 或墙钟时间，因此这里的完成序列是**串行立即完成模型的观察**，不是并发事件时间线。

### workload 的节点、依赖与排名

| 链位置 | 节点 | 输入键 | 输出键 | critical-path 排名 |
| ---: | --- | --- | --- | ---: |
| 0 | `node_004` | `raw` | `value_000` | 6 |
| 1 | `node_002` | `value_000` | `value_001` | 5 |
| 2 | `node_003` | `value_001` | `value_002` | 4 |
| 3 | `node_005` | `value_002` | `value_003` | 3 |
| 4 | `node_000` | `value_003` | `value_004` | 2 |
| 5 | `node_001` | `value_004` | `value_005` | 1 |

相邻输出键与输入键构成唯一依赖链，即 `node_004 → node_002 → node_003 → node_005 → node_000 → node_001`。完整节点后缀、边对象和两种策略的逐步结果可通过下述命令以 JSON 重放。

## 本地重放与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-schedule.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 夹具由本地 JSON 解析器成功读取；比较脚本成功退出，输出 `same_completion_sequence: true`。
- 完整 Spike 测试套件运行 **18 项**，测试运行器报告 `Ran 18 tests in 0.003s` 和 `OK`。其中新增 4 项测试覆盖固定序列与逐步就绪集合、依赖顺序、重复构建一致、共享 workload 不被修改、单节点边界及未知策略拒绝。
- 两次 `build_comparison()` 的完整报告相等由测试断言；测试同时把两种策略的实际序列与夹具中的预期序列逐项比较。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述测试耗时只是本次运行器输出，不是性能指标。

## 观察结果

下表直接整理自比较脚本的实际 JSON 输出；“就绪 → 完成”中的就绪集合是选择该节点之前的完整集合。

| 完成下标 | FIFO：就绪 → 完成 | critical-path：就绪 → 完成 | 完成节点的排名 |
| ---: | --- | --- | ---: |
| 0 | `[node_004]` → `node_004` | `[node_004]` → `node_004` | 6 |
| 1 | `[node_002]` → `node_002` | `[node_002]` → `node_002` | 5 |
| 2 | `[node_003]` → `node_003` | `[node_003]` → `node_003` | 4 |
| 3 | `[node_005]` → `node_005` | `[node_005]` → `node_005` | 3 |
| 4 | `[node_000]` → `node_000` | `[node_000]` → `node_000` | 2 |
| 5 | `[node_001]` → `node_001` | `[node_001]` → `node_001` | 1 |

两种策略的完整完成序列均为：

```text
node_004 → node_002 → node_003 → node_005 → node_000 → node_001
```

仅对这个 workload 可观察到：

1. 两条完成序列完全相同，并且每个源节点都在其目标节点之前完成。
2. 每次选择前的就绪集合都只有一个节点，所以两种策略在本例中没有任何一次二选一；critical-path 的优先级和 FIFO 的入队顺序都没有机会产生不同选择。
3. 排名沿链从 6 递减到 1，等于从当前节点到链尾（含当前节点）的单位成本节点数。排名的变化本身不构成调度优劣或耗时差异证据。

## 限制

- 主要样本只有一条六节点线性链，另有单节点边界测试。没有分支、多个独立入口、汇合或同时就绪的多个节点，因此本实验**不能说明两种策略在一般 DAG 上会相同，也不能展示它们何时不同**；critical-path 的排名并列及 FIFO tie-break 未被实际选择场景覆盖。
- 本例的相同序列由单链依赖强制得出，不是两种调度器等价、无差异或可互换的通用证据。
- 串行立即完成模型没有并发、 worker 数量、实际节点时长、开始/结束时间戳或资源竞争；没有测量 makespan、吞吐、公平性、内存或调度开销，单位成本也不代表真实工作成本。
- critical-path 排名按生成器给出的拓扑顺序反向计算，当前输入范围是有效线性图。本任务没有定义或验证环路、缺失节点、重复边、无效成本及资源上限处理。
- 固定 seed 和重复相等测试只证明当前本地实现的确定性，不承诺跨 Python 版本、跨平台或跨实现的随机序列兼容性。

## 未验证假设

- 把 FIFO 定义为“就绪入队序号优先”、把 critical-path 定义为“单位成本 bottom-level 优先并以 FIFO 打破并列”，只是本 Spike 的实验选择；真实系统是否采用这些语义仍未决定。
- 假设串行立即完成模型足以隔离完成序列，尚未在并行 worker、非零执行时长或同时完成事件下验证；这些条件下完成顺序可能与选择顺序不同。
- 假设所有节点成本相等，尚未用真实或可校准的合成时长验证。实际 critical-path 是否应计入数据传输、资源等待、重试或失败成本仍是开放问题。
- 用一条固定 seed 的小线性链代表 topic-01 只服务于本任务的可复现比较，不代表真实项目分布，也不足以支持调度策略选型。
