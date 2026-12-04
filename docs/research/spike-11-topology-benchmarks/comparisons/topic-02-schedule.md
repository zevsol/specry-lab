# Topic 02：FIFO 与 critical-path 完成序列比较

本文仅记录 Spike-11 任务 2.12 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API、策略选型或性能结论。

## 比较契约与相同 workload

比较入口为 `spikes/spike-11-topology-benchmarks/src/topic_02_schedule.py`，固定输入及预期序列位于 `spikes/spike-11-topology-benchmarks/fixtures/topic-02-schedule.json`。`build_comparison()` 只调用一次 `generate_random_fan_out_fan_in_graph()` 生成图，再把同一个图对象依次传给两种策略；两种策略共用 `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 中的 `schedule()`，没有为本次比较复制另一套调度算法。

| 项目 | 本实验的固定定义 |
| --- | --- |
| workload | `seed=20261203`、`branch_count=4`，形状为 `root → {branch_000, branch_001, branch_002, branch_003} → join`；共 6 个节点、8 条边。节点和边数组顺序均由固定 seed 生成，并作为调度输入的一部分。 |
| 节点成本 | 每个节点的 `node_cost=1`。root 的静态合成整数为 `1332674948`，但它只描述图数据，不参与本次排名或完成顺序计算。 |
| FIFO | 就绪节点按入队序号先进先出；初始就绪节点按 `nodes` 数组顺序入队，新就绪节点按前驱完成及 `edges` 遍历顺序入队。 |
| critical-path | 单位成本 bottom-level 排名为 `rank(n) = node_cost + max(rank(successors))`，无后继时最大值按 0 计；优先选择排名较大的就绪节点，排名相同再按 FIFO 入队序号选择。 |
| 完成记录 | 每轮从就绪集合选一个节点并立即记为完成，再激活所有前驱均已完成的后继。`steps[].ready_before` 记录选择前的完整就绪集合，`completion_sequence` 记录完成节点名称。 |

本实验是串行立即完成模型，没有模拟并行 worker、执行时长或墙钟时间。这里的“完成序列”不是并发事件时间线。

### workload 的依赖与排名

节点数组顺序为 `branch_000、branch_003、branch_001、root、join、branch_002`，但唯一入口是 root。root 的四条出边在输入边数组中的相对顺序固定为：

```text
root → branch_002
root → branch_001
root → branch_003
root → branch_000
```

每个分支都只有 root 一个直接前驱和 join 一个直接后继；join 等待四个分支全部完成。单位成本下，root、每个分支和 join 的排名分别为 3、2、1，因此四个分支之间全部并列。

## 本地重放与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-02-schedule.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_02_schedule.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_02_schedule.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 命名夹具由本地 JSON 解析器成功读取；比较脚本成功退出并输出 `same_completion_sequence: true`。两种策略的 `termination.reason` 都是 `completed`，各完成 6 个节点，剩余节点均为 0。
- 新增的 3 项专项测试全部通过，运行器报告 `Ran 3 tests in 0.001s` 和 `OK`。
- 完整 Spike 测试套件实际运行 **57 项**，运行器报告 `Ran 57 tests in 0.020s` 和 `OK`，即 57/57 通过；其中新增测试覆盖相同 workload 的精确序列、逐步就绪集合与排名、依赖顺序、重复构建一致、共享图不被修改及单分支边界。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述耗时只是本次运行器输出，不是性能指标。

## 观察结果

下表直接整理自比较脚本的实际 JSON 输出；“就绪 → 完成”中的就绪集合是选择该节点之前的完整集合。

| 完成下标 | FIFO：就绪 → 完成 | critical-path：就绪 → 完成 | 完成节点的排名 |
| ---: | --- | --- | ---: |
| 0 | `[root]` → `root` | `[root]` → `root` | 3 |
| 1 | `[branch_002, branch_001, branch_003, branch_000]` → `branch_002` | `[branch_002, branch_001, branch_003, branch_000]` → `branch_002` | 2 |
| 2 | `[branch_001, branch_003, branch_000]` → `branch_001` | `[branch_001, branch_003, branch_000]` → `branch_001` | 2 |
| 3 | `[branch_003, branch_000]` → `branch_003` | `[branch_003, branch_000]` → `branch_003` | 2 |
| 4 | `[branch_000]` → `branch_000` | `[branch_000]` → `branch_000` | 2 |
| 5 | `[join]` → `join` | `[join]` → `join` | 1 |

两种策略的完整完成序列均为：

```text
root → branch_002 → branch_001 → branch_003 → branch_000 → join
```

仅对这个 workload 可观察到：

1. 两条完成序列完全相同，所有 source 都先于其 target 完成，join 在四个分支之后完成。
2. root 完成前只有 root 就绪；root 完成后四个分支同时就绪。它们的 critical-path 排名全部为 2，所以 critical-path 策略每次都通过 FIFO tie-break 选择最早入队者，分支顺序与 root 出边的相对顺序一致。
3. 前三个分支完成后 join 仍未就绪；只有最后完成的 `branch_000` 使 join 的全部前驱计数归零。此时就绪集合只有 join，两种策略最后都完成 join。
4. 单分支边界测试的实际序列为 `root → branch_000 → join`，两种策略每轮都只有一个就绪节点，排名依次为 `[3, 2, 1]`。

因此，本例没有观察到 critical-path 相对于 FIFO 的完成顺序变化。这是对称分支、单位成本和并列回退规则共同产生的结果，不表示两种策略在一般 DAG 上等价。

## 限制

- 主要样本只有一个固定 seed 的六节点对称图，另有单分支边界测试。四个分支等深、等成本且排名相同，本实验不能展示不同分支排名时 critical-path 与 FIFO 如何选择，也不能据此推断一般 DAG 的序列相同。
- 本例中两种序列相同不能解释为两种调度器等价、可互换或无调度收益；它只说明当前输入没有产生优先级分歧。
- 串行立即完成模型不包含并行 worker、真实节点时长、同时完成事件、资源竞争或运行时失败；没有测量 makespan、吞吐、公平性、内存、调度开销或实际耗时。
- 本任务只比较调度序列，没有重新验证 fan-out/fan-in 的整数值传递和求和结果，也没有覆盖非单位或异构节点成本、多层分支、多个入口/汇合点及动态图。
- 固定 seed 和重复相等断言只支持当前本地实现的可重复性，不承诺跨 Python 版本、跨平台或跨实现的随机序列兼容性。

## 未验证假设

- 把 FIFO 定义为“就绪入队序号优先”、把 critical-path 定义为“单位成本 bottom-level 优先并以 FIFO 打破并列”，只是本 Spike 的实验选择；真实系统是否采用这些语义仍未决定。
- 假设串行立即完成模型足以隔离本任务的完成序列，尚未在并行 worker、非零执行时长或同时完成事件下验证；这些条件下完成顺序可能不同于选择顺序。
- 假设所有节点成本相等，尚未用真实或可校准的合成时长验证。实际 critical-path 是否应计入数据传输、资源等待、重试或失败成本仍是开放问题。
- 用一个固定 seed 的对称 fan-out/fan-in 图代表 topic-02 只服务于本任务的可复现比较，不代表真实项目分布，也不足以支持调度策略选型。
