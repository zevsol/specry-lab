# Topic 03：嵌套 subflow 调度边界图与有界终止（任务 3.13）

本文只记录 Spike-11 的可替换 Phase-0 合成实验，不构成已批准的 Specry 调度架构、生产 API 或通用资源控制语义。

## 实验契约与本地材料

- 图构造与嵌套调度入口：`spikes/spike-11-topology-benchmarks/src/topic_03_schedule.py`。
- 固定合成输入：`spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule-boundaries.json`。
- 行为断言：`spikes/spike-11-topology-benchmarks/tests/test_topic_03_schedule_boundaries.py`。
- `build_nested_boundary_graph()` 复用 `topic_01_schedule.build_boundary_graph()` 构造内部高扇入、宽度或深度图，再放入 `root → child[内部图] → after` 的一层 subflow 外壳。外层固定为 3 个节点、2 条边、单位成本深度 3；本任务没有修改 FIFO 或 critical-path 核心算法。
- 两种策略均为 `fifo` 和 `critical_path`，节点单位成本为 1。模型仍是逐层串行选择并立即记录完成，不模拟并行 worker、节点执行时长或墙钟时间。
- `max_steps` 是每个实际进入的图层的完成步数上限，而不是跨所有嵌套层共享的全局预算。外层每完成一个节点计一步；只有已记录完成的 subflow 节点才进入内部调度，内部图层使用相同数值的独立上限。
- 实际调度前递归预检全部嵌套层。预检通过既有 `schedule(..., max_steps=0)` 复用拓扑排序与环路诊断，不记录调度步骤；因此即使外层预算为 0、不会进入 subflow，内部环路仍会被拒绝。

这些边界图只用于调度拓扑实验，不声明入口注入、出口映射或节点值执行契约，也没有交给 `run_nested_subflow()` 执行。

## 观察结果

以下结果来自上述固定夹具及本地单元测试断言，不来自真实项目或外部服务。

| 内部边界图 | 内部节点 / 边 | 内部初始就绪数 | 内部最大入度 | 内部单位成本深度 | 每层 `max_steps` | 外层完成数 | 内部完成 / 剩余 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 高扇入：8 个 source 指向 1 个 join | 9 / 8 | 8 | 8 | 2 | 3 | 3 | 3 / 6 |
| 宽度：12 个互相独立的节点 | 12 / 0 | 12 | 0 | 1 | 4 | 3 | 4 / 8 |
| 深度：64 个节点组成单链 | 64 / 63 | 1 | 1 | 64 | 5 | 3 | 5 / 59 |

对这三种图和两种策略，测试均观察到：

1. 不设置上限时，外层序列均为 `root → child → after`，内部全部节点完成；各层所有依赖边都满足 source 先于 target 完成，内部完成序列等于内部 `nodes` 声明顺序。
2. 设置上表上限时，外层完成 3 个节点；内部完成数恰好等于上限，剩余数等于内部节点数减上限，内部 `termination.reason` 为 `resource_limit`。重复调度结果一致，输入图未被修改。
3. 对内部 64 层深图，`max_steps=0` 时外层完成序列为空、3 个外层节点全部剩余，不进入内部调度；`max_steps=64` 时外层和内部均完成，内部剩余数为 0。负数、非整数和布尔上限均被拒绝。
4. 内部三节点环路 `cycle_a → cycle_b → cycle_c → cycle_a` 在两种策略及 `max_steps=None、0、1` 下均被拒绝，精确诊断为：

   ```text
   TOPOLOGY_CYCLE: 调度拒绝环路；无法完成节点: cycle_a, cycle_b, cycle_c
   ```

这些断言覆盖了“未进入的 subflow 不会因零步预算而绕过环路检查”和“有效嵌套 DAG 在每个实际进入的图层按完成步数预算有界停止”。在本组固定两层图且上限至少为 3 时，实际完成记录总数为外层 3 步加上内部不超过上限的步数；这不是全局 `max_steps` 上限。

## 本地复现与实际结果

2026-12-03 从仓库根目录实际运行：

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/topic-03-schedule-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -p 'test_topic_03_schedule_boundaries.py' -v
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

实际结果：

- 命名夹具由本地 JSON 解析器成功读取。
- 新增的 5 项专项测试全部通过，运行器报告 `Ran 5 tests in 0.004s` 和 `OK`。
- 完整 Spike 测试套件实际运行 **101 项**，运行器报告 `Ran 101 tests in 0.093s` 和 `OK`，即 101/101 通过；既有 topic-03 调度、嵌套执行器及其他 Spike 测试均未出现回归。
- 所有输入均为本地合成数据，只使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。上述耗时只是本次运行器输出，不是性能指标。

## 限制

- 只验证固定规模的三个一层嵌套构造图和一个内部三节点环路；没有据此推断多层递归、大规模性能、真实拓扑分布或一般 DAG 上两种策略的等价性。8 路扇入、12 节点宽度和 64 层深度都不是生产规模或解释器递归上限。
- `max_steps` 是逐层预算。多个图层或多个 subflow 的累计完成数可以超过该数值；本任务没有实现或验证全局步数、worker 数、内存配额、执行超时、取消或跨层资源竞争。
- 外层把 subflow 节点记为完成后才单独调度内部图，外层 `termination.reason="completed"` 不聚合内部剩余节点，不能解释为整个嵌套 workload 已完成。
- 环路预检会遍历完整嵌套图并计算拓扑顺序及排名，不受 `max_steps` 截断。因此本实验不证明预处理或递归遍历的 CPU、内存、递归深度和总墙钟时间有界。
- 当前测试不覆盖空图、重复节点或边、缺失端点、无效节点成本、外层与内层同时含环路的诊断选择，也不验证嵌套值传递、内部失败传播或部分完成后的恢复。
- 相同完成序列受这些夹具的依赖结构和单位排名并列规则约束，不能推广为 FIFO 与 critical-path 在其他嵌套图上始终相同。测试证明的是当前本地实现的确定性，不承诺跨 Python 版本、跨平台或不同实现的兼容性。

## 未验证假设

- 把任意嵌套层的拓扑环都视为整次调度无效、在任何实际调度步骤前拒绝，并沿用当前错误文本，只是本 Spike 的实验选择；真实系统是否允许其他分支或外层部分执行、如何定位最小环路仍未决定。
- 把“资源上限”建模为每个实际进入图层的独立完成步数预算，只用于隔离本任务的有界终止行为；它是否适合作为 Specry 的资源契约，以及是否应改为全局预算或聚合内部完成状态，均未验证。
- 高扇入、宽度和深度的固定尺寸及一层 subflow 外壳仅用于暴露控制流边界，未验证其是否代表真实工作负载，也不支持调度策略选型或性能结论。
