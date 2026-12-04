# Topic 03：FIFO 与 critical-path 完成序列比较

本文仅记录 Spike-11 任务 3.12 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API、策略选型或性能结论。

## 比较契约与相同 workload

比较入口为 `spikes/spike-11-topology-benchmarks/src/topic_03_schedule.py`，固定输入及预期序列位于 `spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule.json`。`build_comparison()` 只调用一次任务 3.11 的 `generate_random_nested_subflow_graph()`，再把同一个嵌套图对象依次传给两种策略；`schedule_nested()` 复用 `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 中的 `schedule()`，没有复制另一套 DAG 调度算法。

| 项目 | 本实验的固定定义 |
| --- | --- |
| workload | `seed=20261203`、`branch_count=4`，形状为 `root → child[entry → {branch_000, branch_001, branch_002, branch_003} → join] → after`。外层有 3 个节点、2 条边，`child` 内层有 6 个节点、8 条边；两层合计 9 个节点、10 条边。 |
| 节点成本 | 每层每个节点的 `node_cost=1`。root 的静态合成整数为 `1332674948`，但它不参与本次排名或完成顺序计算。 |
| FIFO | 每层就绪节点按本层入队序号先进先出；初始就绪节点按本层 `nodes` 数组顺序入队，新就绪节点按前驱完成及本层 `edges` 遍历顺序入队。 |
| critical-path | 每层独立使用单位成本 bottom-level 排名：`rank(n) = node_cost + max(rank(successors))`，无后继时最大值按 0 计；优先选择排名较大的就绪节点，排名相同再按 FIFO 入队序号选择。 |
| 嵌套边界 | 当前层的 subflow 节点占一个本层完成位置；其内部图使用同一策略另行调度，结果保存在 `subflows[节点名]`。本实验不把内部节点插入外层就绪集合，也不构造跨层全局事件序列。 |
| 完成记录 | 每层每轮从本层就绪集合选一个节点并立即记为完成，再激活本层所有前驱均已完成的后继。`steps[].ready_before` 记录选择前的本层完整就绪集合，`completion_sequence` 记录本层完成节点名称。 |

本实验是分层串行立即完成模型，没有模拟并行 worker、执行时长或墙钟时间。这里的“完成序列”不是并发事件时间线；`child` 的本层单位排名也不聚合其内部 critical path。

### workload 的依赖与排名

外层节点数组顺序为 `root、child、after`，唯一依赖链为 `root → child → after`，所以三节点排名依次为 3、2、1。内层节点数组顺序为 `branch_000、branch_003、branch_001、entry、join、branch_002`，但唯一入口是 entry。entry 的四条出边在输入边数组中的相对顺序固定为：

```text
entry → branch_002
entry → branch_001
entry → branch_003
entry → branch_000
```

每个内部分支都只有 entry 一个直接前驱和 join 一个直接后继；join 等待四个分支全部完成。单位成本下，entry、每个分支和 join 的本层排名分别为 3、2、1，因此四个分支之间全部并列。

## 本地重放与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_schedule.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_03_schedule.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 命名夹具由本地 JSON 解析器成功读取；比较脚本成功退出并输出 `same_completion_sequence: true`。该布尔值比较包含各层 `subflows` 的完成序列树，而非只比较外层。两种策略在外层和内层的 `termination.reason` 都是 `completed`，分别完成 3 个和 6 个节点，剩余节点均为 0。
- 新增的 3 项专项测试全部通过，运行器报告 `Ran 3 tests in 0.001s` 和 `OK`。
- 完整 Spike 测试套件实际运行 **96 项**，运行器报告 `Ran 96 tests in 0.087s` 和 `OK`，即 96/96 通过；新增测试覆盖相同 workload 的各层精确序列、逐步就绪集合与排名、依赖顺序、重复构建一致、共享嵌套图不被修改及单分支边界。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述耗时只是本次运行器输出，不是性能指标。

## 观察结果

下表直接整理自比较脚本的实际 JSON 输出；“就绪 → 完成”中的就绪集合是选择该节点之前的本层完整集合。两种策略在每层的对应行完全相同。

### 外层

| 完成下标 | FIFO：就绪 → 完成 | critical-path：就绪 → 完成 | 完成节点的本层排名 |
| ---: | --- | --- | ---: |
| 0 | `[root]` → `root` | `[root]` → `root` | 3 |
| 1 | `[child]` → `child` | `[child]` → `child` | 2 |
| 2 | `[after]` → `after` | `[after]` → `after` | 1 |

两种策略的外层完成序列均为：

```text
root → child → after
```

### child 内层

| 完成下标 | FIFO：就绪 → 完成 | critical-path：就绪 → 完成 | 完成节点的本层排名 |
| ---: | --- | --- | ---: |
| 0 | `[entry]` → `entry` | `[entry]` → `entry` | 3 |
| 1 | `[branch_002, branch_001, branch_003, branch_000]` → `branch_002` | `[branch_002, branch_001, branch_003, branch_000]` → `branch_002` | 2 |
| 2 | `[branch_001, branch_003, branch_000]` → `branch_001` | `[branch_001, branch_003, branch_000]` → `branch_001` | 2 |
| 3 | `[branch_003, branch_000]` → `branch_003` | `[branch_003, branch_000]` → `branch_003` | 2 |
| 4 | `[branch_000]` → `branch_000` | `[branch_000]` → `branch_000` | 2 |
| 5 | `[join]` → `join` | `[join]` → `join` | 1 |

两种策略的 `child` 内层完成序列均为：

```text
entry → branch_002 → branch_001 → branch_003 → branch_000 → join
```

仅对这个 workload 可观察到：

1. 两种策略的外层和内层完成序列分别完全相同；两层所有 source 都先于其 target 完成，内层 join 在四个分支之后完成。
2. 外层每轮只有一个就绪节点，因此没有发生策略选择分歧。内层 entry 完成前只有 entry 就绪；entry 完成后四个分支同时就绪。
3. 四个内部分支的 critical-path 排名全部为 2，所以 critical-path 每次都通过 FIFO tie-break 选择最早入队者，分支顺序与 entry 出边的相对顺序一致。
4. 前三个内部分支完成后 join 仍未就绪；只有最后完成的 `branch_000` 使 join 的全部前驱计数归零。此时内层就绪集合只有 join，两种策略最后都完成 join。
5. 单分支边界测试的外层实际序列为 `root → child → after`，内层为 `entry → branch_000 → join`；两层每轮都只有一个就绪节点，排名依次均为 `[3, 2, 1]`。

因此，本例没有观察到 critical-path 相对于 FIFO 的完成顺序变化。这是外层单链、内层对称分支、单位成本和并列回退规则共同产生的结果，不表示两种策略在一般嵌套 DAG 上等价。

## 限制

- 主要样本只有一个固定 seed 的两层九节点图，另有单分支边界测试。外层没有同时就绪的多个节点，内层四个分支等深、等成本且排名相同；本实验不能展示不同分支排名时 critical-path 与 FIFO 如何选择，也不能据此推断一般嵌套 DAG 的序列相同。
- 各层独立计算单位成本排名，`child` 的排名不包含内部路径长度。本任务没有验证跨层成本聚合、不同层使用不同策略、把嵌套图扁平化后排名，或非单位/异构节点成本。
- 本任务新增调度断言只覆盖一层 subflow；未专项比较多层递归、多个 subflow、多个入口/汇合点或动态图。现有嵌套执行器的其他测试通过不等于这些调度情形已验证。
- 报告分别保存各层序列，不定义内部节点与外层节点的全局交错顺序，也不证明 subflow 必须同步、原子或独占执行。串行立即完成模型不包含并行 worker、真实节点时长、同时完成事件、资源竞争或运行时失败。
- 本任务只比较调度序列，没有重新验证入口注入、出口映射、整数求和等嵌套执行结果，也没有测量 makespan、吞吐、公平性、内存、调度开销或实际耗时。
- 固定 seed 和重复相等断言只支持当前本地实现的可重复性，不承诺跨 Python 版本、跨平台或跨实现的随机序列兼容性。

## 未验证假设

- 把 FIFO 定义为“本层就绪入队序号优先”、把 critical-path 定义为“本层单位成本 bottom-level 优先并以 FIFO 打破并列”，只是本 Spike 的实验选择；真实系统是否采用这些语义仍未决定。
- 假设 subflow 可作为当前层的单个调度节点、内部图可复用同一策略且各层序列应分别记录，只用于隔离本任务的策略差异。真实系统采用同步嵌套、扁平化事件流、跨层并发或混合策略仍未验证。
- 假设每层所有节点成本相等且 subflow 不聚合内部成本，尚未用真实或可校准的合成时长验证。跨层 critical path 是否应计入入口/出口映射、数据传输、资源等待、重试或失败成本仍是开放问题。
- 假设分层串行立即完成模型足以隔离本任务的完成序列，尚未在并行 worker、非零执行时长或同时完成事件下验证；这些条件下完成顺序可能不同于选择顺序。
- 用一个固定 seed 的对称嵌套图代表 topic-03 只服务于本任务的可复现比较，不代表真实项目分布，也不足以支持调度策略选型。
