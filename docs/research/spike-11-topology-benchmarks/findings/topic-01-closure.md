# Topic 01 closure：线性拓扑调度、失败与重算

本文汇总 Spike-11 任务 1.11–1.18 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度、失败处理、资源控制、缓存或背压架构，也不构成生产 API 或性能结论。任务 1.1–1.10 的原始线性 pipeline 契约见 `docs/research/spike-11-topology-benchmarks/findings/线性-pipeline.md`；本文的完整 suite 包含这些前置测试。

所有输入均为仓库内本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 图形、seed 与证据索引

`N/E` 分别表示节点数和依赖边数。“无随机 seed”表示图和事件由夹具显式构造，不表示每次运行可以任意变化。

| 实验 | 图形与固定参数 | seed | 主要材料 |
| --- | --- | --- | --- |
| 随机线性图生成与不变量（1.11） | N 个节点组成单链，E=N-1；同 seed 重复生成并比较完整节点、边和执行结果。主重放为 N=12，另检查 `(seed, N)=(0,1)、(1,2)、(42,8)、(2**32,12)`。 | 主重放及附加用例依次为 `20261203`、`0`、`1`、`42`、`2**32` | `src/线性_pipeline.py`；`tests/test_线性_pipeline.py` |
| FIFO 与 critical-path（1.12） | 随机六节点单链，N/E=6/5，单位节点成本；两种策略共享同一图对象。 | `20261203` | `fixtures/topic-01-schedule.json`；`src/topic_01_schedule.py`；`comparisons/topic-01-schedule.md` |
| 高扇入（1.13） | 8 个 source 指向 1 个 join，N/E=9/8，深度 2；`max_steps=3`。 | 无随机 seed | `fixtures/topic-01-schedule-boundaries.json`；`tests/test_topic_01_schedule_boundaries.py`；`comparisons/topic-01-schedule-boundaries.md` |
| 宽度与深度边界（1.13） | 12 个独立节点，N/E=12/0，`max_steps=4`；64 节点单链，N/E=64/63，`max_steps=5`。 | 无随机 seed | 同上 |
| 环路拒绝（1.13） | `cycle_a → cycle_b → cycle_c → cycle_a`，N/E=3/3；在两种策略及 `max_steps=None、0、1` 下预检。 | 无随机 seed | 同上 |
| 多 task class 公平性（1.14） | 6 条独立链，N/E=24/18：`short` 为 2×2 节点，`medium` 为 2×4，`long` 为 2×6；仅链声明顺序由随机打乱决定。 | `20261203` | `fixtures/topic-01-fairness.json`；`src/topic_01_fairness.py`；`comparisons/topic-01-fairness.md` |
| 规模阶梯（1.15） | 分别独立生成 10、100、1000 节点单链，E 分别为 9、99、999；仅运行 FIFO，不设 `max_steps`。 | 每个规模均使用 `20261203` | `benchmarks/topic-01-scale.py`；`benchmarks/topic-01-scale.json`；`benchmarks/topic-01-scale.md` |
| 失败、重试与取消（1.16） | 显式构造 N/E=8/3；三条边分别连接终态失败、取消和成功前驱到后继；脚本化尝试结果及取消/结果事件顺序。 | 无随机 seed | `fixtures/topic-01-failures.json`；`src/topic_01_failures.py`；`comparisons/topic-01-failures.md` |
| 背压与重算（1.17） | 三个 source 指向一个求和 join，N/E=4/3；默认待输出容量 2，对 join 重算两次；另比较容量 1、2、3、4、8。 | 无随机 seed | `fixtures/topic-01-backpressure-recompute.json`；`src/topic_01_backpressure_recompute.py`；`comparisons/topic-01-backpressure-recompute.md` |

上表中的相对路径在未额外标注目录时，分别位于 `spikes/spike-11-topology-benchmarks/` 或 `docs/research/spike-11-topology-benchmarks/` 下；完整路径见下列复现命令及各分项文档。

## 合成实验观察结果

以下仅是当前实现和上述固定输入的可观察结果，不是一般 DAG 或真实工作负载结论。

1. **生成与调度：** 同 seed 的节点顺序、边顺序和 pipeline 结果完全相等。六节点单链中 FIFO 与 critical-path 的完成序列均为 `node_004 → node_002 → node_003 → node_005 → node_000 → node_001`；每轮只有一个就绪节点，因此该相同序列由拓扑强制，不证明两种策略等价。
2. **边界与有界停止：** 三种有效边界图在两种策略下均能按依赖完成。设置上限时，高扇入、宽度、深度图分别完成 3/9、4/12、5/64 个节点，剩余 6、8、59 个，终止原因均为 `resource_limit`。零上限不完成节点，上限等于节点数时完成。三节点环路在任何调度步骤前以 `TOPOLOGY_CYCLE` 拒绝。
3. **公平性指标：** 固定 24 节点 workload 中，FIFO 的跨类别 Jain 指数和类别平均等待极差为 `0.975506`、`1.833333`，critical-path 分别为 `0.867677`、`5.833333`。critical-path 使 `long` 的平均完成下标从 `13.833333` 降至 `9.833333`，但使 `short` 从 `7.5` 升至 `15.5`；这些数字只适用于本文指标和样本。
4. **规模计数：** 10、100、1000 节点链的完成数分别为 10、100、1000，未完成数均为 0，终止原因均为 `completed`。报告中的 `failure_count` 是调度返回时的未完成计数，不是运行异常、重试失败或取消数量。
5. **失败终态：** 八节点失败脚本产生 3 个 `succeeded`、1 个 `failed`、2 个 `cancelled`、2 个 `skipped`，共 9 次尝试、8 条最终事件和 4 个终态后忽略事件。每个节点恰好一个最终状态是最终事件日志的不变量，不表示只执行一次或外部副作用恰好一次。
6. **背压与重算：** 默认容量下提交和输出序列均为 `source_a → source_b → source_c → join → join → join`；三个前驱各提交一次，join 的额外两次出现来自显式重算。容量 1、2、3、4、8 下完整输出事件列表相同，且待输出数和每批 flush 大小均不超过容量。两轮重算复用前驱值 2、3、5，三轮 join 均输出 10。

## 独立重跑与完整 suite 的实际结果

2026-12-03 从仓库根目录执行。五个具有 JSON stdout 的 topic-01 入口分别由两个独立 Python 进程运行，两次均退出码为 0；对两次 stdout 的原始字节直接比较，全部完全一致。结果如下，SHA-256 针对单次完整 stdout（含末尾换行）：

| 重放入口 | stdout 字节数 | 两次共同的 SHA-256 |
| --- | ---: | --- |
| `src/topic_01_schedule.py` | 5245 | `314795239292e29cd9050ef4210fbef21611c4e50b57fb6c7f9cf6347c193434` |
| `src/topic_01_fairness.py` | 15123 | `2d734e22b48ed6c363df98b488844c171237e43e44134dfcf01835450c78baf2` |
| `benchmarks/topic-01-scale.py` | 779 | `d80b41c4e3e4e830253a4c7ea58932c3e60329128a4e3be844d1115178750268` |
| `src/topic_01_failures.py` | 4464 | `7932eb0417c127bd8b1e5a21ef7217f1f875d9bd8871d56f22d30a6c12fb221d` |
| `src/topic_01_backpressure_recompute.py` | 2733 | `14bfa9dc44f36b07b55566a6a0692c2534af4f73d671948cfe253be89e38e74e` |

规模脚本的另一次 stdout 与已保存的 `docs/research/spike-11-topology-benchmarks/benchmarks/topic-01-scale.json` 逐字节相同。五个命名 JSON 夹具均通过 `python -m json.tool` 本地解析。

完整 suite 使用契约规定命令独立运行两次：

- 第一次：`Ran 38 tests in 0.017s`，`OK`，38/38 通过。
- 第二次：`Ran 38 tests in 0.016s`，`OK`，38/38 通过。

两次的测试集合、测试顺序、通过数量和最终状态一致；运行耗时字段不同，不参与确定性相等判断，也不是性能指标。这里的“独立重跑”仅指同一工作区、同一环境中的新 Python 进程，不是干净克隆、跨机器或跨 Python 版本验证。

## 复现命令

从仓库根目录运行。以下命令只读取本地材料并向 stdout 或 `/dev/null` 输出；`PYTHONDONTWRITEBYTECODE=1` 用于避免新增字节码文件。

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-schedule.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-schedule-boundaries.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-fairness.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-failures.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-01-backpressure-recompute.json > /dev/null

PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_fairness.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/topic-01-scale.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_failures.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_01_backpressure_recompute.py

PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

要复查独立重放，应对上述五个脚本分别再启动一个进程，并比较两次完整 stdout；不能仅比较退出码。边界图、生成器附加 seed、容量变体及精确失败断言由完整 suite 重放，没有独立 JSON 命令入口。

## 限制

- 随机实验只有一个主 seed，且主要拓扑是线性链或少量显式构造图；没有统计采样、置信区间或真实项目分布，不能推广到其他 seed、一般 DAG、动态到达或生产规模。
- 调度是串行选择并立即完成的逻辑模型，没有并行 worker、非零执行时长、时钟、资源竞争或真实队列。完成下标、等待步数、flush 次数和 1000 节点完成都不是延迟、吞吐、内存或可扩展性证据。
- critical-path 使用单位成本 bottom-level；公平性实验中的类别与链深度完全相关。单个 workload 的 Jain 指数、等待极差和最大等待不能支持策略选型，也不能证明或否定一般 starvation freedom。
- `max_steps` 只限制完成步数；拓扑预检和排名仍遍历完整图，因此不证明预处理 CPU、内存或总墙钟时间有界。64 层深度和 1000 节点规模也不是已验证的生产上限。
- 失败与取消由固定事件顺序模拟，没有真实线程、异步取消或副作用。“首个终态获胜”和 `skipped` 只是局部规则，未覆盖真实竞态、副作用撤销、跨级传播、重试退避或资源回收。
- 背压模型只有一个纯求和汇点和不变输入；三轮结果相同，未验证缓存陈旧性、变化传播、下游失效、并发重算或副作用节点。稳定顺序仅覆盖当前夹具及所列容量。
- 当前输入校验和诊断范围有限，未覆盖所有重复节点/边、缺失节点、成本/schema 错误或部分图含环路的情况。确定性结果不承诺跨 Python 版本、跨平台或跨实现的随机序列与顺序兼容。

## 未验证假设与未决产品决策

- FIFO 入队规则、critical-path 排名及 tie-break、完成步数资源上限、整图环路拒绝，都是本 Spike 的实验选择；是否适合 Specry 尚未决定。
- 用链深度定义 task class，以及用单位 slowdown、类别等权 Jain 指数和平均等待极差定义公平性，尚未由真实任务类别、成本分布或产品目标验证；是否需要 aging、配额或防饥饿机制仍待独立研究。
- 前驱失败或取消后应跳过、取消、重算还是保留待决状态，以及真实取消协议的线性化点和迟到事件处理，均未由脚本化实验定案。
- 假设前驱值可在汇点重算时直接复用、按轮次和 FIFO flush 输出，只适用于当前纯函数场景；真实系统的新鲜度、失效传播、输出顺序及背压容量配置仍是开放问题。
- 固定 seed 和小型合成图足以支持本次局部不变量重放，但其代表性、跨环境可重复性以及是否足以支持任何产品调度或架构决策，均未验证。
