# Topic 01：多个 synthetic task class 的公平性差异（任务 1.14）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API、真实性能结论或通用公平性定义。

## 可复现实验契约

- 实现：`spikes/spike-11-topology-benchmarks/src/topic_01_fairness.py`，复用 `topic_01_schedule.py` 的 `fifo` 与 `critical_path` 调度器。
- 固定输入与精确预期：`spikes/spike-11-topology-benchmarks/fixtures/topic-01-fairness.json`。
- 行为断言：`spikes/spike-11-topology-benchmarks/tests/test_topic_01_fairness.py`。
- 固定种子为 **`20261203`**。`build_classed_graph()` 先按 `class_specs` 声明顺序构造链描述符，再用 `random.Random(20261203).shuffle()` 只打乱链的声明顺序；类名、链编号、链内节点名和边不随机变化。
- 两种策略接收同一个图对象，节点成本均为 1。模型仍是串行选择并立即完成；一个完成下标只是一个逻辑调度步，不是墙钟时间。

### Synthetic task classes 与固定 workload

| task class | 链数 | 每链节点数 | 该类节点数 | 类标签在本实验中的唯一含义 |
| --- | ---: | ---: | ---: | --- |
| `short` | 2 | 2 | 4 | 深度为 2 的独立链 |
| `medium` | 2 | 4 | 8 | 深度为 4 的独立链 |
| `long` | 2 | 6 | 12 | 深度为 6 的独立链 |

合计 6 条独立链、24 个节点、18 条链内依赖边。固定种子得到的链声明顺序为：

```text
long_00 → medium_00 → medium_01 → long_01 → short_00 → short_01
```

这里的箭头只表示数组顺序，不表示链之间存在依赖。初始就绪节点按该顺序入队；每个节点名为 `<class>_<chain>_<position>`。完整节点、边、完成序列和逐节点指标均由重放脚本输出。

## 指标定义

对节点 `i`，以下量全部由完成序列和依赖边计算，不使用计时器：

1. **完成下标 `c_i`**：节点在 `completion_sequence` 中的 0 基下标。
2. **就绪步 `r_i`**：无前驱时 `r_i = 0`；否则 `r_i = max(c_p + 1)`，其中 `p` 遍历其全部前驱。它表示该节点最早可以参与选择的调度步。
3. **等待步数 `w_i = c_i - r_i`**：节点已就绪但未被选择的完整调度轮数，不包含实际执行时间。
4. **类别平均完成下标 `C_k`**：类别 `k` 内所有节点 `c_i` 的算术平均值，数值越低表示在该序列中越早完成。
5. **类别平均等待 `W_k` 与最大等待 `M_k`**：分别为类别内 `w_i` 的算术平均值和最大值。
6. **类别平均 slowdown `s_k = W_k + 1`**：本实验每个节点的逻辑服务成本均为 1，所以 `s_k` 等于类别内 `w_i + 1` 的平均值；它不是实测耗时比。
7. **跨类别 Jain 指数 `J = (Σ s_k)^2 / (K Σ s_k²)`**：对三个类别的平均 slowdown 等权计算。`J` 越接近 1 仅表示这些类别均值越相近，不表示总等待更少，也不单独证明调度“公平”。
8. **类别平均等待极差 `R = max(W_k) - min(W_k)`**：三个类别平均等待的最大差值，单位为逻辑调度步。

计算使用未舍入值；下文表格仅为可读性保留最多 6 位小数。JSON 夹具保存精确预期值，测试从逐节点 `c_i`、`r_i`、`w_i` 重新计算全部汇总指标并断言相等。

## 观察结果

以下结果来自固定夹具的实际本地重放，不来自真实项目、外部模型或公网服务。

| task class | policy | 节点数 | 平均完成下标 `C_k` | 平均等待 `W_k` | 最大等待 `M_k` |
| --- | --- | ---: | ---: | ---: | ---: |
| `short` | FIFO | 4 | 7.5 | 4.75 | 5 |
| `short` | critical-path | 4 | 15.5 | 8.75 | 13 |
| `medium` | FIFO | 8 | 10.0 | 3.625 | 5 |
| `medium` | critical-path | 8 | 12.0 | 4.375 | 5 |
| `long` | FIFO | 12 | 13.833333 | 2.916667 | 5 |
| `long` | critical-path | 12 | 9.833333 | 2.916667 | 5 |

| policy | Jain `J` | 平均等待极差 `R` |
| --- | ---: | ---: |
| FIFO | 0.975506 | 1.833333 |
| critical-path | 0.867677 | 5.833333 |

仅对这个固定 workload 可观察到：

1. 相比 FIFO，critical-path 使 `long` 的平均完成下标从 13.833333 降至 9.833333，但 `short` 从 7.5 升至 15.5，`medium` 从 10.0 升至 12.0。
2. `short` 的平均等待增加 4 步、最大等待从 5 增至 13；`medium` 的平均等待增加 0.75 步。`long` 的平均和最大等待在这组序列中未变，因此平均完成位置改善不能被解释为所有等待指标都改善。
3. 本实验定义的 Jain 指数从 0.975506 降至 0.867677，平均等待极差从 1.833333 增至 5.833333。按**本文特定指标**，critical-path 的跨类别等待差异更大；这不是对一般 DAG、其他种子或其他公平性定义的结论。
4. 两种策略都恰好完成 24 个节点一次，所有依赖均满足。有限序列内没有出现永久未完成任务，但最大等待值不能证明一般意义上的 starvation freedom。
5. 同一 seed 的图、完整报告和指标重复构建相等；调度与测量前后输入图保持不变的断言均通过。

## 本地复现与实际执行结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-fairness.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_fairness.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_01_fairness.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 夹具通过本地 JSON 解析；比较脚本成功退出，输出 seed、固定链顺序、两种完整完成序列、逐节点观察及上述指标。
- 公平性专项测试运行 **4 项**，报告 `Ran 4 tests in 0.002s` 和 `OK`。
- 完整 Spike 测试套件运行 **27 项**，报告 `Ran 27 tests in 0.006s` 和 `OK`，即 27/27 通过。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述测试耗时只是本次运行器输出，不是调度性能指标。

## 限制

- 只有一个 seed、三类各两条独立线性链和两种策略；没有统计采样、置信区间或真实项目分布，不能推广到其他 seed、一般 DAG、汇合拓扑或动态到达 workload。
- 类标签与链深度完全相关，而 critical-path 也使用单位成本深度排名。因此本实验同时改变了“类别”和“路径长度”，不能把差异归因于独立的业务优先级、任务大小或用户群体。
- 串行立即完成模型没有并行 worker、非零/异质执行时长、抢占、资源竞争、重试、取消或新任务持续到达。完成下标和等待步数不是延迟、吞吐、SLO 或生产资源指标。
- Jain 指数只比较三个类别均值的相近程度并对类别等权，不反映类别节点数差异、类别内分布、总完成时间或最坏节点体验；等待极差也只使用类别均值。
- 所有任务都在有限运行中完成，本实验没有构造无限到达或永久饿死场景，不能证明或否定 starvation freedom。
- 固定 seed 与精确预期证明当前本地实现可重复；`random.Random.shuffle()` 的结果不承诺跨 Python 版本、跨平台或跨实现兼容。

## 未验证假设

- 用链深度定义 `short`、`medium`、`long`，以及用单位 slowdown、类别等权 Jain 指数和等待极差衡量公平性，都只是本 Spike 的实验选择；它们是否适合 Specry 尚未决定。
- 假设“所有前驱完成后的下一调度步才就绪”足以描述依赖等待，尚未在并行完成、事件同一时间戳或异步到达语义下验证。
- 是否需要 aging、优先级、类别配额、加权公平或防止长期饥饿的机制仍是开放问题；本实验不支持直接选择 FIFO 或 critical-path 作为产品策略。
- 真实 task class 的划分、成本分布和公平性目标均未验证；任何产品化语义都需要独立决策，不能由本探索性比较自动批准。
