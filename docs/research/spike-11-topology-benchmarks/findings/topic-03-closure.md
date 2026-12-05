# Topic 03 closure：嵌套 subflow 调度、失败与重算

本文汇总 Spike-11 任务 3.11–3.18 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度、失败处理、资源控制、缓存、背压或嵌套执行架构，也不构成生产 API、策略选型或性能结论。任务 3.1–3.10 的基础契约和前置实验见 `docs/research/spike-11-topology-benchmarks/findings/嵌套-subflow.md`；本文的完整 suite 包含这些前置测试。

所有输入均为仓库内本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 仓库观察与证据边界

- `spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py` 提供固定 seed 的嵌套图生成和基础嵌套执行；`topic_03_schedule.py` 复用 `topic_01_schedule.py` 的单层调度器并逐层调用，没有形成跨层全局调度器。
- `topic_03_failures.py` 复用 `topic_01_failures.py` 的单层事件解释器；`topic_03_backpressure_recompute.py` 沿用任务 1.17 的局部缓冲规则并增加同步容器展开。这些复用关系是代码观察，不是独立实现间的交叉验证。
- 各层分别保存调度、终态和输出结果。当前材料没有把内部事件插入外层序列，也没有证明真实系统必须采用同步、原子或独占的 subflow 执行。

## 图形、seed 与证据索引

`N/E` 分别表示节点数和依赖边数；分层图分别列出外层和内部计数，合计不代表存在跨层依赖边。“无随机 seed”表示图和事件由夹具显式构造，不表示运行时可以任意变化。

| 实验 | 图形与固定参数 | seed | 主要材料 |
| --- | --- | --- | --- |
| 随机嵌套图生成与不变量（3.11） | 外层固定为 `root → child → after`，N/E=3/2；内部为 `entry → {B 个单层分支} → join`，N/E=B+2/2B。主重放 B=12，内部 N/E=14/24，两层合计 17/26；另检查 `(seed, B)=(0,1)、(1,2)、(42,8)、(2**32,12)`。 | 主重放及附加用例依次为 `20261203`、`0`、`1`、`42`、`2**32` | `src/嵌套_subflow.py`；`tests/test_嵌套_subflow.py` |
| FIFO 与 critical-path（3.12） | 同一两层图对象，外层 N/E=3/2，child 内层 N/E=6/8，合计 9/10；B=4，每层单位节点成本，各层独立调度。 | `20261203` | `fixtures/topic-03-schedule.json`；`src/topic_03_schedule.py`；`comparisons/topic-03-schedule.md` |
| 高扇入、宽度与深度（3.13） | 均使用固定外层 N/E=3/2。内部分别为 8 个 source 指向 join，N/E=9/8、每层 `max_steps=3`；12 个独立节点，N/E=12/0、`max_steps=4`；64 节点单链，N/E=64/63、`max_steps=5`。两种策略均重放。 | 无随机 seed | `fixtures/topic-03-schedule-boundaries.json`；`tests/test_topic_03_schedule_boundaries.py`；`comparisons/topic-03-schedule-boundaries.md` |
| 内部环路拒绝（3.13） | 固定外层 N/E=3/2；内部 `cycle_a → cycle_b → cycle_c → cycle_a`，N/E=3/3。在两种策略及 `max_steps=None、0、1` 下递归预检。 | 无随机 seed | 同上 |
| 多 task class 公平性（3.14） | 3 个独立组件，外层合计 N/E=9/6，三个内部图合计 N/E=17/18，按层声明合计 26/24。`short` 为外层 2 节点、内部 1×1 分支；`wide` 为外层 3 节点、内部 4×1 分支；`deep` 为外层 4 节点、内部 2×3 分支。仅组件和分支声明顺序由随机打乱决定；公平性指标只覆盖外层。 | `20261203` | `fixtures/topic-03-fairness.json`；`src/topic_03_fairness.py`；`comparisons/topic-03-fairness.md` |
| 规模阶梯（3.15） | 两层合计 N/E 分别为 10/12、100/192、1000/1992；外层固定 N/E=3/2，规模只增加内部对称分支数。仅运行 FIFO，不设 `max_steps`。 | 每个规模均独立使用 `20261203` | `benchmarks/topic-03-scale.py`；`benchmarks/topic-03-scale.json`；`benchmarks/topic-03-scale.md` |
| 失败、重试与取消（3.16） | 外层 `root → child → after` 且 `root → cancelled_container`，N/E=4/3；child 内层 N/E=8/3，cancelled_container 内层 N/E=2/1，合计 14/7。尝试结果及取消/结果事件顺序均由脚本显式指定。 | 无随机 seed | `fixtures/topic-03-failures.json`；`src/topic_03_failures.py`；`comparisons/topic-03-failures.md` |
| 背压与重算（3.17） | `root → child[entry → {left, right} → join] → after`，外层 N/E=3/2、内层 N/E=4/4，合计 7/6；`root=3`。默认各层独立待输出容量均为 2，仅对外层汇点 after 重算两次；另比较容量 1、2、3、4、8。 | 无随机 seed | `fixtures/topic-03-backpressure-recompute.json`；`src/topic_03_backpressure_recompute.py`；`comparisons/topic-03-backpressure-recompute.md` |

上表中的相对路径在未额外标注目录时，分别位于 `spikes/spike-11-topology-benchmarks/` 或 `docs/research/spike-11-topology-benchmarks/` 下；完整路径见下列复现命令及各分项文档。

## 合成实验观察结果

以下仅是当前实现和上述固定输入的可观察结果，不是一般嵌套 DAG 或真实工作负载结论。

1. **生成与调度：** 同 seed 的各层节点顺序、边顺序和执行结果完全相等。九节点主比较图中，两种策略的外层完成序列均为 `root → child → after`，child 内层均为 `entry → branch_002 → branch_001 → branch_003 → branch_000 → join`。外层每轮只有一个就绪节点，内部四个分支排名相同并由 FIFO 打破并列，因此相同序列不证明两种策略在一般嵌套 DAG 上等价。
2. **边界与有界停止：** 三种有效边界图在两种策略下均能按各层依赖完成。设置上限时，外层均完成 3 个节点；高扇入、宽度、深度图的内部完成数分别为 3/9、4/12、5/64，剩余 6、8、59 个，内部终止原因均为 `resource_limit`。`max_steps` 是逐层预算；内部三节点环路在任何实际调度步骤前以 `TOPOLOGY_CYCLE` 拒绝，包括外层零步预算不会进入 subflow 的情况。
3. **公平性指标：** 固定 workload 中，FIFO 的外层跨类别 Jain 指数和类别平均等待极差为 `0.982675`、`0.75`，critical-path 分别为 `0.966828`、`1.25`。critical-path 使 `deep` 的外层平均完成下标从 `5.0` 降至 `3.75`，但其平均和最大等待保持 `1.25` 和 `2`；`short` 的平均等待从 `2.0` 增至 `2.5`，`wide` 从约 `1.333333` 增至 `1.666667`。这些数字只适用于本文外层指标和样本。
4. **规模计数：** 10、100、1000 节点图的完成数分别为 10、100、1000，未完成数均为 0，聚合终止原因均为 `completed`，边数符合 `2N-8`。报告中的 `failure_count` 是各层调度返回时的未完成计数之和，不是运行异常、重试失败或取消数量。
5. **失败终态：** 14 个层级节点对应 14 条最终事件，每个节点在其所属层恰好一个最终状态；终态计数为 6 个 `succeeded`、1 个 `failed`、3 个 `cancelled`、4 个 `skipped`，共 14 次尝试和 5 个终态后忽略事件。child 只在外层第二次尝试成功后展开一次；cancelled_container 的两个后代均为零次尝试。该不变量不表示节点只执行一次或外部副作用恰好一次。
6. **背压与重算：** 默认容量下，外层提交和输出序列均为 `root → child → after → after → after`，内层均为 `entry → left → right → join`；after 的三次出现分属初始轮和两个显式重算轮。root、child 及全部内层节点各提交一次，两轮重算均复用 `child=6`，after 三轮均输出 6。容量 1、2、3、4、8 下完整分层输出树相同，且各层待输出数和每批 flush 大小均不超过对应容量。

## 独立重跑与完整 suite 的实际结果

2026-12-04 从仓库根目录、Python 3.14.4 环境执行。五个具有 JSON stdout 的 topic-03 入口分别由两个独立 Python 进程运行，两次均退出码为 0 且 stderr 为空；对两次 stdout 的原始字节直接比较，全部完全一致。结果如下，SHA-256 针对单次完整 stdout（含末尾换行）：

| 重放入口 | stdout 字节数 | 两次共同的 SHA-256 |
| --- | ---: | --- |
| `src/topic_03_schedule.py` | 7544 | `afa6e80302e19dec474a9453aa5b368226e5e0487d42a17a8d89f89e8ba23359` |
| `src/topic_03_fairness.py` | 22507 | `33026c8fb0f3986991e4633ab30cb40f86bbd15b1bdb19c84336ca08099c89fa` |
| `benchmarks/topic-03-scale.py` | 798 | `8e1f247722f4810e6d3c89b89ca39db65d206217537d2e046af1f42b11d51333` |
| `src/topic_03_failures.py` | 9055 | `39b79e3d7296c7f0ab2b2360f4cbbb7cc25f6c533d33c7f74c7a479332494d04` |
| `src/topic_03_backpressure_recompute.py` | 4695 | `f9cffdd028342cf043c356bb7c365c890b5de5c0034cf6346856dcb786ca2f2e` |

规模脚本的另一次 stdout 与已保存的 `docs/research/spike-11-topology-benchmarks/benchmarks/topic-03-scale.json` 逐字节相同。五个命名 JSON 夹具均通过 `python -m json.tool` 本地解析。

完整 suite 使用契约规定命令独立运行两次：

- 第一次：`Ran 118 tests in 0.136s`，`OK`，118/118 通过。
- 第二次：`Ran 118 tests in 0.133s`，`OK`，118/118 通过。

两次的测试集合、测试顺序、通过数量和最终状态一致；去除 `Ran ... in ...s` 耗时行后的完整 verbose 日志相同，SHA-256 均为 `d19dbeb793779e653601399908dc7a6e58572cfab5ff3087344fe907c9606d02`。运行耗时字段不参与确定性相等判断，也不是性能指标。这里的“独立重跑”仅指同一工作区、同一环境中的新 Python 进程，不是干净克隆、跨机器或跨 Python 版本验证。

## 复现命令

从仓库根目录运行。以下命令只读取本地材料并向 stdout 或 `/dev/null` 输出；`PYTHONDONTWRITEBYTECODE=1` 用于避免新增字节码文件。

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule-boundaries.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-fairness.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-failures.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-backpressure-recompute.json > /dev/null

PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_schedule.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_fairness.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-03-scale.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_failures.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_backpressure_recompute.py

PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-03-scale.py | cmp - docs/research/spike-11-topology-benchmarks/benchmarks/topic-03-scale.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

要复查独立重放，应对上述五个脚本分别再启动一个进程，并比较两次完整 stdout；不能仅比较退出码。边界图、生成器附加 seed、容量变体及精确失败断言由完整 suite 重放，没有独立 JSON 命令入口。

## 限制

- 随机实验只有一个主 seed，主要形状是单外层 subflow、对称内部分支或少量显式构造图；没有统计采样、置信区间或真实项目分布，不能推广到其他 seed、多层随机递归、一般 DAG、动态到达或生产规模。
- 调度是逐层串行选择并立即完成的逻辑模型，没有并行 worker、非零执行时长、时钟、资源竞争、真实队列或跨层全局事件序列。完成下标、等待步数、flush 次数和 1000 节点完成都不是延迟、吞吐、内存或可扩展性证据。
- critical-path 使用各层独立的单位成本 bottom-level，child 排名不聚合内部路径。公平性指标只覆盖外层，且类别同时与外层链长、内部宽度、深度和节点数相关；单个 workload 的 Jain 指数、等待极差和最大等待不能支持策略选型，也不能证明或否定一般 starvation freedom。
- `max_steps` 是每个实际进入图层的独立完成步数预算，不是全局预算；外层 `completed` 不聚合内部剩余节点。递归预检和排名仍遍历完整图，因此不证明预处理 CPU、内存、递归深度或总墙钟时间有界。固定边界尺寸和 1000 节点规模都不是已验证的生产上限。
- 失败与取消由固定事件顺序串行模拟，没有真实线程、异步取消或副作用。容器成功由外层脚本指定，并非从内部终态推导；未覆盖部分内部执行后的容器失败、整层重试、跨层终态映射、恢复、退避或资源回收。最终事件不变量也不证明真实副作用安全。
- 背压模型只有一个纯求和容器和外层汇点，各层容量独立且输入不变；仅重算外层 after，未验证缓存陈旧性、上游变化、容器或内层重算、级联失效、并发重算、共享容量或副作用节点。稳定顺序仅覆盖当前夹具及所列容量。
- 当前输入校验和诊断范围有限，未覆盖所有重复节点/边、缺失端点、schema 错误、多入口、多出口或各层组合缺陷。固定 seed 和确定性结果不承诺跨 Python 版本、跨平台或跨实现的随机序列与顺序兼容。

## 未验证假设与未决产品决策

- 把 subflow 作为外层单个调度节点、各层独立使用 FIFO 或 critical-path、分别保存结果树，都是本 Spike 的实验选择；真实系统采用同步嵌套、扁平化事件流、跨层并发、全局排名或混合策略仍未决定。
- 用外层链长和内部拓扑联合定义 task class，以及用单位 slowdown、类别等权 Jain 指数和平均等待极差定义公平性，尚未由真实任务类别、成本分布或产品目标验证；是否需要内部成本聚合、aging、配额或防饥饿机制仍待独立研究。
- 逐层完成步数上限、整棵嵌套图执行前环路拒绝和外层终止状态不聚合内部剩余，仅是局部资源与诊断模型；是否采用全局预算、部分执行或聚合状态仍是未决产品决策。
- 首个终态获胜、未成功容器的后代零尝试跳过，以及容器状态不从内部 output 自动推导，均未由真实并发协议验证；内部失败应映射为容器失败、部分成功、恢复、取消还是重算，仍未定案。
- 假设 child 的出口值可在外层汇点重算时直接复用、各层按 FIFO flush 并独立计数，只适用于当前纯函数场景；真实系统的新鲜度、失效传播、跨层背压、输出顺序及容量配置仍是开放问题。
- 固定 seed 和小型合成图足以支持本次局部不变量重放，但其代表性、跨环境可重复性以及是否足以支持任何产品调度或架构决策，均未验证。
