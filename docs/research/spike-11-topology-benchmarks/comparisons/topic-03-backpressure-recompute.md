# 嵌套 subflow：拓扑、背压与重算组合场景（任务 3.17）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度、缓存、背压、嵌套执行或重算架构。

## 仓库观察与本地材料

- 既有 `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py` 提供本实验逐层调用的确定性 FIFO 拓扑顺序；`topic_01_backpressure_recompute.py` 已给出单层容量、依赖和轮末 flush 的局部规则。本任务没有修改这些既有文件。
- 新增 `spikes/spike-11-topology-benchmarks/src/topic_03_backpressure_recompute.py`，在上述单层规则上增加同步容器展开、入口值注入、出口值映射和分层结果树。
- 固定输入为 `spikes/spike-11-topology-benchmarks/fixtures/topic-03-backpressure-recompute.json`，行为断言位于 `spikes/spike-11-topology-benchmarks/tests/test_topic_03_backpressure_recompute.py`。
- 夹具不使用随机 seed，形状固定为 `root → child[entry → {left, right} → join] → after`。外层 3 个节点、2 条边，内层 4 个节点、4 条边，共 7 个层级节点和 6 条边；`root=3`，普通节点对直接前驱求和。

## 合成契约

1. 每层各有独立的待输出缓冲区，容量都取同一个 `pending_capacity`。缓冲区满时按提交顺序执行 `capacity` flush；后继需要仍待输出的前驱时先执行 `dependency` flush；每轮结束执行 `wave_end` flush。
2. 容器 `child` 在外层只占一个提交和输出位置。容器求值时同步执行一次内部图：内层 `entry` 接收外层前驱值之和，内层 `output=join` 的值映射为 `child` 的外层值。内层事件保存在 `subflows.child`，不插入外层输出序列。
3. 初始轮后，两个重算轮只提交外层汇点 `after`，复用 `child=6`。内层不重算，外层 `root`、`child` 以及全部内层节点都不重新提交。`after` 的三次出现分别属于初始轮和两个显式重算轮。
4. 稳定输出顺序指相同输入重放以及只改变缓冲区容量时，每一层包含 `wave`、`node`、`value` 的完整 `outputs` 列表都保持一致；本实验不定义跨层全局事件顺序。

## 合成实验观察结果

2026-12-04 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-backpressure-recompute.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/topic_03_backpressure_recompute.py > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_03_backpressure_recompute.py' -v
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

夹具解析和比较脚本均成功退出。专项测试报告 `Ran 5 tests in 0.002s`、`OK`；完整套件报告 `Ran 118 tests in 0.135s`、`OK`，即 118/118 通过，其中本任务新增 5 项测试。耗时只是本次运行器输出，不是性能指标。所有输入均为本地合成整数，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。

默认 `pending_capacity=2` 时直接观察到：

| 项目 | 外层 | `child` 内层 |
| --- | --- | --- |
| 提交序列 | `root → child → after → after → after` | `entry → left → right → join` |
| 依赖提交次数 | 依赖边 source `root`、`child` 各 1 次 | 依赖边 source `entry`、`left`、`right` 各 1 次 |
| 其他提交次数 | 汇点 `after` 共 3 次，对应初始 1 次和重算 2 次 | 汇点 `join` 仅初始轮 1 次 |
| 输出序列 | 与外层提交序列相同，三个 `after` 分属 wave 0、1、2 | 与内层提交序列相同，全部属于 wave 0 |
| 默认 flush | `[root]`（dependency）；`[child]`（dependency）；三次 `[after]`（wave_end） | `[entry]`（dependency）；`[left, right]`（capacity）；`[join]`（wave_end） |
| 重算输入 | 两轮都复用 `child=6` | 无重算轮 |
| 最终值 | `root=3`、`child=6`、`after=6` | `entry=3`、`left=3`、`right=3`、`join=6` |

测试还分别把各层容量设为 1、2、3、4、8：每层的 `max_pending` 和每个 flush 的节点数均不超过对应容量，完整分层输出树与默认容量相同。相同图和参数重复运行的报告完全相等，输入图未被修改。零次重算边界只执行初始外层轮次且内层观察不变；无效容量、无效重算次数、未知重算目标和非汇点重算目标均被明确拒绝。

## 限制

- 这是分层、串行、同步、立即计算的逻辑缓冲区模型，没有线程、异步队列、并行 worker、真实执行时长或内存压力；不能据此推断真实系统吞吐、延迟、资源利用率或并发安全性。
- 样本只有一个固定七节点、两层、单容器、单汇点图，未覆盖多个或深层容器、跨层同名节点、多入口、多出口、多汇点、动态图或随机图分布。
- 只重算外层普通汇点 `after`；未验证上游值变化、容器或内层节点显式重算、级联失效、失败、取消、重试、并发重算请求或副作用节点。
- 各层使用相同容量且各自独立计数，没有验证跨层共享容量、全局排队上限、容器执行期间的外层阻塞或内外层缓冲区资源竞争。
- 结果按层保存，不证明内部节点和外层节点的全局交错顺序，也不证明 subflow 必须在真实系统中原子或独占执行。
- 节点均为确定性纯求和，实验只验证提交次数、缓冲区上限和输出顺序不变量，不验证缓存陈旧性、结果新鲜度或变化传播。
- “稳定”仅指当前夹具重复运行及所列五种容量之间一致，不承诺跨 Python 版本、跨平台、跨实现或任意节点排列的顺序兼容。
- 背压与重算逻辑沿用任务 1.17 的实验规则并增加嵌套路径，不是两种独立实现之间的交叉验证。

## 未验证假设

- 假设 `child` 的既有出口值可在外层汇点重算时直接复用；对于有时效性、非确定性或外部副作用的 subflow，这种复用是否正确尚未验证。
- 假设同步入口注入、出口映射以及容器占外层一个事件位置适合作为本实验契约；真实系统采用同步嵌套、扁平化事件流还是跨层并发仍未决定。
- 假设分层 FIFO flush 和分层输出树足以表达所需稳定性；真实系统应采用拓扑、提交、完成或其他顺序仍是未决产品决策。
- 假设显式分轮足以隔离背压与重算行为；真实并发下重算请求与内外层待输出批次交错时是否仍满足这些不变量，需要另外的并发原型验证。
- 有界待输出缓冲区是否适合作为 Specry 的背压机制、依赖值是否应缓存，以及容量和重算策略应如何配置，均未由本实验决定。
