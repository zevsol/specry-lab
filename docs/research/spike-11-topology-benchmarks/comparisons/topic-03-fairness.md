# Topic 03：多个 synthetic task class 的公平性差异（任务 3.14）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API、策略选型、真实性能结论或通用公平性定义。代码路径与复用关系是仓库观察；下述数值均来自本地合成 workload。

## 可复现实验契约

- 实现：`spikes/spike-11-topology-benchmarks/src/topic_03_fairness.py`。两种策略复用 `topic_03_schedule.schedule_nested()`，外层逐节点等待和类别汇总复用 `topic_01_fairness.measure_fairness()`；本任务没有修改既有调度算法或共享原型。
- 固定输入与精确预期：`spikes/spike-11-topology-benchmarks/fixtures/topic-03-fairness.json`，保存固定 seed、组件/分支顺序、外层与内层完成序列以及未舍入指标预期。
- 行为断言：`spikes/spike-11-topology-benchmarks/tests/test_topic_03_fairness.py`。
- 固定种子为 **`20261203`**。`build_classed_graph()` 使用同一个 `random.Random(20261203)`：先按 `class_specs` 声明顺序建立三个组件描述符并打乱组件顺序，再按打乱后的组件顺序依次打乱每个组件的分支下标。节点名、链内位置、边和指标不再随机生成。
- 两种策略接收同一个图对象，每个节点的逻辑调度成本均为 1。模型仍是每层串行选择并立即记录完成；subflow 节点占一个外层完成位置，内部图使用同一策略另行调度。一个完成下标只是所属层的逻辑调度步，不是墙钟时间。
- **公平性指标只覆盖外层节点。** 内层节点保留相同 task class 标签并重放完成序列，但不进入外层完成下标、等待、slowdown 或 Jain 指数；本实验不构造跨层全局事件序列。

### Synthetic task classes 与固定 workload

每个类只有一个独立组件。外层均为 `root → child[subflow] → 零个或多个 tail`，内部均为 `entry → {多条等深分支链} → join`；组件之间没有依赖，每层的 root、child、tail 和内部节点都继承所属组件的 task class。

| task class | 外层形状 | 外层节点数 | 内部分支数 × 深度 | 内层节点 / 边 |
| --- | --- | ---: | ---: | ---: |
| `short` | `root → child` | 2 | 1 × 1 | 3 / 2 |
| `wide` | `root → child → tail_00` | 3 | 4 × 1 | 6 / 8 |
| `deep` | `root → child → tail_00 → tail_01` | 4 | 2 × 3 | 8 / 8 |

外层合计 3 个独立组件、9 个节点、6 条边；内层合计 17 个节点、18 条边。按层声明数相加为 26 个节点、24 条边，但这个合计不表示存在跨层依赖或统一完成序列。固定 seed 得到的数组顺序为：

```text
component_order = [wide_00, deep_00, short_00]
wide_00  branch order = [0, 2, 3, 1]
deep_00  branch order = [0, 1]
short_00 branch order = [0]
```

组件顺序决定外层初始 root 的 ready 顺序；分支顺序决定内部节点声明和边遍历顺序。外层节点名为 `<component>_root`、`<component>_child` 和 `<component>_tail_<index>`；内部节点名只需在各自 subflow 内唯一。完整图、两种外层序列、逐节点观察、内部逐步调度及未舍入指标均由重放脚本输出。

## 指标定义

以下量只由**外层**完成序列和外层依赖边计算，不使用计时器。对外层节点 `i`：

1. **完成下标 `c_i`**：节点在外层 `completion_sequence` 中的 0 基下标。
2. **就绪步 `r_i`**：无外前驱时 `r_i = 0`；否则 `r_i = max(c_p + 1)`，其中 `p` 遍历其全部外层直接前驱。它表示该节点最早可以参与外层选择的逻辑调度步。
3. **等待步数 `w_i = c_i - r_i`**：节点已就绪但未被外层选择的完整逻辑调度轮数，不包含实际执行时间，也不把内部 subflow 步数折算进来。
4. **类别平均完成下标 `C_k`**：类别 `k` 内全部外层节点 `c_i` 的算术平均值，数值越低表示在该外层序列中越早完成。
5. **类别平均等待 `W_k` 与最大等待 `M_k`**：分别为类别内外层节点 `w_i` 的算术平均值和最大值。
6. **类别平均 slowdown `s_k = W_k + 1`**：本实验把每个外层节点的逻辑服务成本均设为 1，所以 `s_k` 等于类别内 `w_i + 1` 的平均值；它不是实测耗时比，也不代表整个嵌套组件的 slowdown。
7. **跨类别 Jain 指数 `J = (Σ s_k)^2 / (K Σ s_k²)`**：对三个类别的平均 slowdown 等权计算，`K = 3`。`J` 越接近 1 仅表示这些类别均值越相近，不表示总等待更少，也不单独证明调度“公平”。
8. **类别平均等待极差 `R = max(W_k) - min(W_k)`**：三个类别外层平均等待的最大差值，单位为逻辑调度步。

类别按夹具声明顺序 `short、wide、deep` 汇总。计算使用未舍入值；下文表格仅为可读性保留最多 6 位小数。测试从外层逐节点完成下标、依赖边和等待重新计算全部汇总指标，并与 JSON 中的精确预期断言相等；内部完成序列另有逐组件精确断言，但不参与这些指标。

## 观察结果

以下结果来自固定夹具的实际本地重放，不来自真实项目、外部模型或公网服务。

| task class | policy | 外层节点数 | 平均完成下标 `C_k` | 平均等待 `W_k` | 最大等待 `M_k` | 平均 slowdown `s_k` |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `short` | FIFO | 2 | 3.5 | 2.0 | 2 | 3.0 |
| `short` | critical-path | 2 | 4.5 | 2.5 | 3 | 3.5 |
| `wide` | FIFO | 3 | 3.0 | 1.333333 | 2 | 2.333333 |
| `wide` | critical-path | 3 | 4.0 | 1.666667 | 2 | 2.666667 |
| `deep` | FIFO | 4 | 5.0 | 1.25 | 2 | 2.25 |
| `deep` | critical-path | 4 | 3.75 | 1.25 | 2 | 2.25 |

| policy | Jain `J` | 平均等待极差 `R` |
| --- | ---: | ---: |
| FIFO | 0.982675 | 0.75 |
| critical-path | 0.966828 | 1.25 |

两种策略的外层完成序列为：

```text
FIFO:
wide_00_root → deep_00_root → short_00_root → wide_00_child → deep_00_child
→ short_00_child → wide_00_tail_00 → deep_00_tail_00 → deep_00_tail_01

critical-path:
deep_00_root → wide_00_root → deep_00_child → short_00_root → wide_00_child
→ deep_00_tail_00 → short_00_child → wide_00_tail_00 → deep_00_tail_01
```

仅对这个固定 workload 可观察到：

1. 相比 FIFO，critical-path 使 `deep` 的外层平均完成下标从 5.0 降至 3.75，但平均和最大等待均保持 1.25 和 2。其四个节点的等待由 FIFO 的 `[1, 2, 2, 0]` 变为 `[0, 1, 2, 2]`，因此平均完成位置提前不能解释为该类所有等待指标都改善。
2. `short` 的平均完成下标增加 1、平均等待增加 0.5、最大等待从 2 增至 3；`wide` 的平均完成下标增加 1、平均等待增加约 0.333333，最大等待保持 2。本例中较长外层路径的优先处理伴随着另外两类部分指标变差。
3. 外层单位成本下，`deep、wide、short` 的 root 排名分别为 4、3、2。critical-path 因而先选 `deep_00_root`；随后 `wide_00_root` 与新就绪的 `deep_00_child` 排名都为 3，由较早的 FIFO 入队序号选择前者。这解释了本次序列分歧，但不是一般因果证明。
4. 本实验定义的 Jain 指数从约 0.982675 降至 0.966828，平均等待极差从 0.75 增至 1.25。按**本文特定外层指标**，critical-path 的跨类别均值差异更大；这不是对一般嵌套 DAG、其他 seed 或其他公平性定义的结论。
5. 按 child 名称对齐后，两种策略的内部完成序列分别相同：`short` 为 `entry → branch_00_00 → join`；`wide` 为 `entry → branch_00_00 → branch_02_00 → branch_03_00 → branch_01_00 → join`；`deep` 为 `entry → branch_00_00 → branch_01_00 → branch_00_01 → branch_01_01 → branch_00_02 → branch_01_02 → join`。报告中的 subflow 字典插入顺序跟随外层 child 完成顺序，不参与指标。
6. 两种策略都恰好完成 9 个外层节点一次，全部 6 条外层边及 18 条内层边均满足 source 先于所属层 target 完成，三个内部图都以 `completed` 终止且剩余节点为 0。有限运行内没有出现永久未完成任务，但不能据此证明一般意义上的 starvation freedom。
7. 同一 seed 的图、完整报告和指标重复构建相等；两种策略调度与测量前后输入图保持不变的断言均通过。单组件、单分支、无外层 tail 的边界在两种策略下均为外层零等待、`J = 1`。

## 本地复现与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-fairness.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_fairness.py > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_03_fairness.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 夹具通过本地 JSON 解析；比较脚本成功退出。去掉输出重定向即可查看 seed、组件/分支顺序、完整图、两种外层序列、逐节点观察、内部逐步调度及上述未舍入指标。
- 公平性专项测试运行 **4 项**，报告 `Ran 4 tests in 0.003s` 和 `OK`，即 4/4 通过。
- 完整 Spike 测试套件运行 **105 项**，报告 `Ran 105 tests in 0.092s` 和 `OK`，即 105/105 通过。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述测试耗时只是本次运行器输出，不是调度性能指标。

## 限制

- 只有一个 seed、每类一个组件和两种策略；没有统计采样、置信区间或真实项目分布，不能推广到其他 seed、组件比例、多层递归、一般 DAG 或动态到达 workload。
- 类标签同时与外层 tail 数、内部宽度、内部深度和节点数相关。本实验不能把差异归因于独立的业务优先级、任务大小、用户群体或单一拓扑维度。
- 所有公平性数值都只描述外层逻辑序列。subflow 内部工作不占外层完成下标，报告也不定义内部节点与外层节点的全局交错顺序；因此这些指标不是整个嵌套任务的端到端等待、延迟、makespan、吞吐或 SLO。
- 分层串行立即完成模型没有并行 worker、非零/异质执行时长、抢占、资源竞争、重试、取消或新任务持续到达。内部序列一致也不证明两种策略在其他内部形状上 equivalent。
- Jain 指数只比较三个外层类别均值的相近程度并对类别等权，不反映类别节点数差异、类别内分布、内部节点、总完成时间或最坏节点体验；等待极差也只使用类别均值。
- 所有任务都在有限运行中完成，本实验没有构造无限到达或永久饿死场景，不能证明或否定 starvation freedom。
- 固定 seed 与精确预期证明当前本地实现可重复；`random.Random.shuffle()` 的结果不承诺跨 Python 版本、跨平台或跨实现兼容。

## 未验证假设

- 用外层链长度和内部 fan-out/fan-in 形状联合定义 `short`、`wide`、`deep`，只是本 Spike 的实验选择；真实 task class 的划分、成本分布和公平性目标均未验证。
- 假设“所有外层前驱完成后的下一逻辑调度步才就绪”足以描述本实验的依赖等待，尚未在并行完成、事件同一时间戳、跨层调度或异步到达语义下验证。
- 把 subflow 作为外层单个单位成本节点、把内部序列与外层公平性指标分离，只用于隔离本任务的外层策略差异；是否应聚合内部成本、等待或资源消耗仍是开放问题。
- 用单位 slowdown、类别等权 Jain 指数和平均等待极差衡量公平性，不代表这些指标适合 Specry；是否需要类别配额、加权公平、aging、最坏等待约束或嵌套任务级指标仍未决定。
- FIFO 入队与 critical-path 排名/并列回退均沿用现有 toy 契约。本实验不支持直接选择任一策略作为产品策略，也不自动批准任何 Specry 架构。
