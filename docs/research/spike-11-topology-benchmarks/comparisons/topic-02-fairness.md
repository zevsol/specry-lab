# Topic 02：多个 synthetic task class 的公平性差异（任务 2.14）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API、策略选型、真实性能结论或通用公平性定义。

## 可复现实验契约

- 实现：`spikes/spike-11-topology-benchmarks/src/topic_02_fairness.py`。两种策略复用 `topic_01_schedule.py` 的 `schedule()`，逐节点等待及类别汇总复用 `topic_01_fairness.py` 的 `measure_fairness()`；本任务没有修改调度算法或既有原型。
- 固定输入与精确预期：`spikes/spike-11-topology-benchmarks/fixtures/topic-02-fairness.json`，包含固定 seed、完整完成序列和未舍入指标预期。
- 行为断言：`spikes/spike-11-topology-benchmarks/tests/test_topic_02_fairness.py`。
- 固定种子为 **`20261203`**。`build_classed_graph()` 使用同一个 `random.Random(20261203)`：先按 `class_specs` 声明顺序建立三个组件描述符并打乱组件顺序，再按打乱后的组件顺序依次打乱每个组件的分支下标。节点名、分支内位置、边和指标本身不再随机生成。
- 每类恰好一个组件，组件名为 `<task_class>_00`。节点按“root、逐分支的链内节点、join”写入数组；分支按下标打乱后的顺序展开，链内 position 从 0 递增。边按分支依次生成，最后一条分支边连接该分支末尾与 join。
- 两种策略接收同一个图对象，节点成本均为 1。模型仍是串行选择并立即完成；一个完成下标只是一个逻辑调度步，不是墙钟时间。

### Synthetic task classes 与固定 workload

每个组件都是 `root → {多条等深分支链} → join`；join 等待本组件全部分支完成。三个组件之间没有依赖，root、分支节点和 join 都继承所属组件的 task class。

| task class | 分支数 | 每分支节点数（深度） | 该类节点数 | 该类边数 | 类标签在本实验中的唯一含义 |
| --- | ---: | ---: | ---: | ---: | --- |
| `compact` | 2 | 1 | 4 | 4 | 较窄、深度为 1 的独立 fan-out/fan-in 组件 |
| `broad` | 4 | 1 | 6 | 8 | 较宽、深度为 1 的独立 fan-out/fan-in 组件 |
| `deep` | 2 | 3 | 8 | 8 | 较窄、深度为 3 的独立 fan-out/fan-in 组件 |

合计 3 个独立组件、18 个节点、20 条边。固定 seed 得到的组件数组顺序和分支下标顺序为：

```text
component_order = [broad_00, deep_00, compact_00]
broad_00   branch order = [0, 2, 3, 1]
deep_00    branch order = [0, 1]
compact_00 branch order = [1, 0]
```

这些数组顺序只决定初始 ready 顺序、后续入队和并列回退，不添加组件间依赖。节点名为 `<component>_root`、`<component>_branch_<branch>_<position>` 和 `<component>_join`。完整节点、边、两种完成序列及逐节点指标均由重放脚本输出。

## 指标定义

对节点 `i`，以下量全部由完成序列和依赖边计算，不使用计时器：

1. **完成下标 `c_i`**：节点在 `completion_sequence` 中的 0 基下标。
2. **就绪步 `r_i`**：无前驱时 `r_i = 0`；否则 `r_i = max(c_p + 1)`，其中 `p` 遍历其全部前驱。它表示该节点最早可以参与选择的调度步。
3. **等待步数 `w_i = c_i - r_i`**：节点已就绪但未被选择的完整调度轮数，不包含实际执行时间。
4. **类别平均完成下标 `C_k`**：类别 `k` 内所有节点 `c_i` 的算术平均值，数值越低表示在该序列中越早完成。
5. **类别平均等待 `W_k` 与最大等待 `M_k`**：分别为类别内 `w_i` 的算术平均值和最大值。
6. **类别平均 slowdown `s_k = W_k + 1`**：本实验每个节点的逻辑服务成本均为 1，所以 `s_k` 等于类别内 `w_i + 1` 的平均值；它不是实测耗时比。
7. **跨类别 Jain 指数 `J = (Σ s_k)^2 / (K Σ s_k²)`**：对三个类别的平均 slowdown 等权计算，`K = 3`。`J` 越接近 1 仅表示这些类别均值越相近，不表示总等待更少，也不单独证明调度“公平”。
8. **类别平均等待极差 `R = max(W_k) - min(W_k)`**：三个类别平均等待的最大差值，单位为逻辑调度步。

类别按夹具声明顺序 `compact、broad、deep` 汇总。计算使用未舍入值；下文表格仅为可读性保留最多 6 位小数。测试从逐节点完成下标、依赖边和等待重新计算全部汇总指标，并与 JSON 中的精确预期断言相等。

## 观察结果

以下结果来自固定夹具的实际本地重放，不来自真实项目、外部模型或公网服务。

| task class | policy | 节点数 | 平均完成下标 `C_k` | 平均等待 `W_k` | 最大等待 `M_k` | 平均 slowdown `s_k` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `compact` | FIFO | 4 | 8.75 | 4.5 | 7 | 5.5 |
| `compact` | critical-path | 4 | 10.75 | 5.0 | 7 | 6.0 |
| `broad` | FIFO | 6 | 4.833333 | 3.0 | 5 | 4.0 |
| `broad` | critical-path | 6 | 8.666667 | 4.166667 | 6 | 5.166667 |
| `deep` | FIFO | 8 | 11.125 | 3.0 | 6 | 4.0 |
| `deep` | critical-path | 8 | 7.25 | 2.875 | 7 | 3.875 |

| policy | Jain `J` | 平均等待极差 `R` |
| --- | ---: | ---: |
| FIFO | 0.975904 | 1.5 |
| critical-path | 0.970495 | 2.125 |

仅对这个固定 workload 可观察到：

1. 相比 FIFO，critical-path 使 `deep` 的平均完成下标从 11.125 降至 7.25，平均等待从 3.0 降至 2.875；同时 `compact` 的平均完成下标增加 2、平均等待增加 0.5，`broad` 的平均完成下标增加约 3.833333、平均等待增加约 1.166667。
2. 单位成本下，`deep` 的 root、分支首节点排名分别为 5、4，高于 `compact` 和 `broad` 的 root 排名 3。critical-path 因而先完成 `deep_00_root` 及两个分支首节点；FIFO 则按固定组件顺序先完成 `broad_00_root、deep_00_root、compact_00_root`。这解释了本例的优先级分歧，但不是一般因果证明。
3. `deep` 的最大等待反而从 6 增至 7，`broad` 从 5 增至 6，`compact` 保持 7。因此，`deep` 的平均完成位置和平均等待改善不能解释为该类每个节点或最坏节点都改善。
4. 本实验定义的 Jain 指数从约 0.975904 降至 0.970495，平均等待极差从 1.5 增至 2.125。按**本文特定指标**，critical-path 的跨类别均值差异更大；这不是对一般 DAG、其他种子或其他公平性定义的结论。
5. 两种策略都恰好完成 18 个节点一次，所有 20 条依赖边均满足 source 先于 target。有限序列内没有出现永久未完成任务，但这些结果不能证明一般意义上的 starvation freedom。
6. 同一 seed 的图、完整报告和指标重复构建相等；调度与测量前后输入图保持不变的断言均通过。单组件、单分支、单位深度边界在两种策略下均为零等待、`J = 1`。

## 本地复现与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-02-fairness.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_02_fairness.py > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_02_fairness.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 夹具通过本地 JSON 解析；比较脚本成功退出。去掉输出重定向即可查看 seed、组件和分支顺序、完整图、两种完成序列、逐节点观察及上述未舍入指标。
- 公平性专项测试运行 **4 项**，报告 `Ran 4 tests in 0.002s` 和 `OK`，即 4/4 通过。
- 完整 Spike 测试套件运行 **66 项**，报告 `Ran 66 tests in 0.024s` 和 `OK`，即 66/66 通过。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述测试耗时只是本次运行器输出，不是调度性能指标。

## 限制

- 只有一个 seed、每类一个组件和两种策略；没有统计采样、置信区间或真实项目分布，不能推广到其他 seed、组件比例、一般 DAG 或动态到达 workload。
- 类标签同时与组件宽度、分支深度和节点数相关：`compact` 与 `broad` 深度相同但宽度不同，`deep` 又改变了深度。因此不能把差异归因于独立的业务优先级、任务大小、用户群体或单一拓扑维度。
- 串行立即完成模型没有并行 worker、非零/异质执行时长、抢占、资源竞争、重试、取消或新任务持续到达。完成下标和等待步数不是延迟、吞吐、SLO 或生产资源指标。
- Jain 指数只比较三个类别均值的相近程度并对类别等权，不反映类别节点数差异、类别内分布、总完成时间或最坏节点体验；等待极差也只使用类别均值。`deep` 最大等待的反向变化正是这些汇总指标的信息边界。
- 本任务只比较调度顺序及由其派生的等待，没有重新验证 fan-out/fan-in 的整数值传递、求和、失败传播或资源上限语义。
- 所有任务都在有限运行中完成，本实验没有构造无限到达或永久饿死场景，不能证明或否定 starvation freedom。
- 固定 seed 与精确预期证明当前本地实现可重复；`random.Random.shuffle()` 的结果不承诺跨 Python 版本、跨平台或跨实现兼容。

## 未验证假设

- 用独立 fan-out/fan-in 组件的宽度和深度定义 `compact`、`broad`、`deep`，只是本 Spike 的实验选择；真实 task class 的划分、成本分布和公平性目标均未验证。
- 假设“所有前驱完成后的下一调度步才就绪”足以描述依赖等待，尚未在并行完成、事件同一时间戳或异步到达语义下验证。
- 用单位 slowdown、类别等权 Jain 指数和平均等待极差衡量公平性，不代表这些指标适合 Specry；是否需要类别配额、加权公平、aging 或最坏等待约束仍是开放问题。
- FIFO 入队与 critical-path 排名/并列回退均沿用现有 toy 契约。本实验不支持直接选择任一策略作为产品策略，也不自动批准任何 Specry 架构。
