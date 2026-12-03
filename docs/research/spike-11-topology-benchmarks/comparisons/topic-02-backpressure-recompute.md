# fan-out 与 fan-in：拓扑、背压与重算组合场景（任务 2.17）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度、缓存、背压或重算架构。

## 仓库观察与本地材料

- 既有 `spikes/spike-11-topology-benchmarks/src/topic_01_backpressure_recompute.py` 已定义串行待输出缓冲区、容量/依赖/轮末 flush，以及只重提汇点的重算规则；本任务没有修改该解释器。
- 新增 `spikes/spike-11-topology-benchmarks/src/topic_02_backpressure_recompute.py` 仅加载本主题夹具并调用上述解释器，因此这是对既有局部语义在新拓扑上的复用测试，不是两种独立实现的交叉验证。
- 固定输入为 `spikes/spike-11-topology-benchmarks/fixtures/topic-02-backpressure-recompute.json`，行为断言位于 `spikes/spike-11-topology-benchmarks/tests/test_topic_02_backpressure_recompute.py`。
- 夹具使用固定五节点图，不使用随机 seed：`root → {branch_left, branch_middle, branch_right} → join`。`root=4`，三个分支分别对唯一前驱求和而得到 4，`join` 对三个直接前驱求和而得到 12。

本场景的局部契约是：已提交但未输出的节点进入容量为 `pending_capacity` 的待输出缓冲区；容量满时按提交顺序输出，后继需要仍待输出的前驱时先执行依赖 flush，每轮结束清空余量。初始轮之后，两个重算轮只提交 `join` 并复用三个分支的既有值。稳定输出顺序指相同输入重放以及仅改变缓冲区容量时，包含 `wave`、`node`、`value` 的完整 `outputs` 列表一致。

## 合成实验观察结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

测试运行器报告 `Ran 77 tests in 0.065s` 和 `OK`，即完整套件 77/77 通过，其中本任务新增 5 项测试。运行器耗时不是性能指标；实验仅使用 Python 标准库和本地合成整数，没有调用外部模型、付费 API 或公网服务。

默认 `pending_capacity=2` 时直接观察到：

| 项目 | 实际观察 |
| --- | --- |
| 提交序列 | `root → branch_left → branch_middle → branch_right → join → join → join` |
| 依赖提交次数 | `root` 和三个分支均恰好 1 次；它们都是至少一条依赖边的 source |
| 汇点提交次数 | `join` 共 3 次，明确对应初始 1 次和重算 2 次，不是依赖重复提交 |
| 输出序列 | 与上述提交序列相同；三个 `join` 输出分别属于 wave 0、1、2 |
| 默认 flush | `[root]`（dependency）；`[branch_left, branch_middle]`（capacity）；`[branch_right]`（dependency）；三次 `[join]`（wave_end） |
| 重算输入 | 两个重算轮都复用 `branch_left=4`、`branch_middle=4`、`branch_right=4` |
| 最终值 | `root` 和三个分支均为 4，`join=12` |

测试还分别使用容量 1、2、3、4、8：每种容量下 `max_pending` 和每个 flush 的节点数均不超过容量，完整输出事件列表与默认容量相同。相同图和参数重复运行的报告完全相等，输入图未被修改。零次重算边界只执行初始轮；无效容量、无效重算次数、未知重算目标和非汇点重算目标均被明确拒绝。

## 限制

- 这是串行、立即计算的逻辑缓冲区模型，没有线程、异步队列、并行 worker、真实执行时长或内存压力；不能据此推断真实系统吞吐、延迟、资源利用率或并发安全性。
- 样本只有一个五节点、三层、单根三分支的单汇点图，未覆盖上游值变化、多汇点、级联重算、失败、取消、重试、并发重算请求或副作用节点。
- 三个分支和汇点都是确定性纯求和；本实验只验证提交与输出顺序不变量，不验证缓存陈旧性、结果新鲜度、变化传播或 fan-in 的部分汇合语义。
- “稳定”仅指当前夹具重复运行及所列五种容量之间一致，不承诺跨 Python 版本、跨平台、跨实现或任意节点排列的顺序兼容。
- 重算目标仍被既有解释器限制为汇点，未验证中间节点重算后的后继失效与调度。

## 未验证假设

- 假设三个分支的既有值在汇点重算时可以直接复用；对于有时效性、非确定性或外部副作用的节点，这种复用是否正确尚未验证。
- 假设按轮次及 FIFO flush 保持输出顺序适合作为实验契约；真实系统应采用拓扑、提交、完成或其他顺序仍是未决产品决策。
- 假设显式分轮足以隔离背压与重算行为；真实并发下重算请求与待输出批次交错时是否仍满足这些不变量，需要另外的并发原型验证。
- 有界待输出缓冲区是否适合作为 Specry 的背压机制、依赖值是否应缓存，以及容量和重算策略应如何配置，均未由本实验决定。
