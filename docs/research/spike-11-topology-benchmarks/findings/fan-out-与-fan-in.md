# fan-out 与 fan-in 发现总结

本文仅汇总 Spike-11 任务 2.1–2.11 的可替换 Phase-0 研究证据。结论限于当前 toy 实现和本地合成输入，不构成已批准的 Specry 架构、生产 API、图调度规则、汇合策略或性能目标。

## 支持证据

### 仓库静态观察

以下来源用于定位本主题建立前的已有 toy 行为；静态阅读本身不代表产品决策。

| 来源 | 可定位观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:13-36`、`:39-72`、`:84-149` | 边界生成器有专用 `high_fan_in`，没有专用 `high_fan_out`；通用邻接表允许一个 source 指向多个 target，target 在前驱计数归零后进入 ready 队列；FIFO 记录顺序完成序列。 | 能表达 fan-out/fan-in 不等于存在并发执行器或专用 fan-out 生成器。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_backpressure_recompute.py:31-59` | 无静态 `value` 的节点对其全部直接前驱的值求和，并记录节点输出。 | 这是背压/重算 toy 的整数行为，不是通用 capability 聚合器。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_failures.py:11-39`；`spikes/spike-11-topology-benchmarks/tests/test_topic_01_failures.py:22-70` | 任一前驱未成功时，dependent 以 `dependency_not_succeeded` 跳过且 attempt 为 0；现存断言覆盖终态、重放和依赖失败。 | 这是另一个脚本的 all-required 行为，不能替本主题决定分支失败后的 join 语义。 |

完整输入输出契约、未知项和可判定验收例见 `docs/research/spike-11-topology-benchmarks/topics/fan-out-与-fan-in.md`。

### 本次本地合成实验观察

本次于 2026-12-03 从仓库根目录重放四个夹具的 JSON 解析、策略比较、规模脚本和完整 Spike 单测。实验只使用 Python 标准库、本地源码和合成数据，没有调用外部模型、付费 API 或公网服务。

| 证据与引用产物 | 固定输入或断言 | 本次运行及测试支持的观察 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json`；`spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py`；`spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in.py` | `root(value=1) → {left, right} → join`，四条边。 | 实际完成顺序为 `root → left → right → join`；两个分支各输出 `1`；join 的输入为 `{"left": 1, "right": 1}`且输出 `2`；轨迹索引连续为 0、1、2、3，完整结果与夹具一致，重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json`；上述实现与测试 | 仅把 `edges[3].source` 改为未声明的 `missing`。 | 执行前返回 `FAN_OUT_FAN_IN_MISSING_NODE`，路径为 `edges[3].source`，`error` 等于首条诊断消息，且不返回轨迹或最终值。另一个测试内双缺陷案例断言诊断按边下标、source/target 端点顺序和诊断码稳定排序。 |
| `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-empty.json`；上述实现与测试 | `nodes=[]`、`edges=[]`。 | 返回空完成序列、空轨迹和空最终值对象，重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-unicode.json`；上述实现与测试 | `根🙂(value=2) → {左→枝, 右→枝} → 汇合∑`。 | Unicode 节点名和输入键精确保留；完成顺序与声明及边顺序一致，两个分支输出 `2`，汇合输出 `4`，重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in_comparison.py`；`spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in_comparison.py`；`docs/research/spike-11-topology-benchmarks/comparisons/fan-out-与-fan-in.md` | 同一组四个夹具分别经过 `preflight_all` 和 `validate_at_node`。 | 三个成功或边界案例中，两种策略完整结果一致。无效案例中，两者诊断相同；全量预检没有已执行节点，逐节点校验已执行 `root、left、right` 并保留值 `1`，join 未执行。比较报告重复构建相等。 |
| `spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py`；`spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in_benchmark.py`；`docs/research/spike-11-topology-benchmarks/benchmarks/fan-out-与-fan-in-scale.json` | 固定 `root.value=1`，规模为 1、10、100 个分支。 | 三个规模均成功；报告重复构建及 JSON 往返一致。本次规模脚本 stdout 与已保存 JSON 逐字节一致。 |

逐节点策略的无效案例没有以部分前驱执行 join；无效边不参与其可执行邻接关系只是该比较原型的局部规则。比较摘要中全量预检失败的 `final_values=null` 表示原结果缺少该字段，不是原执行器返回了 JSON `null`。

规模脚本只产生以下确定性计数，不包含耗时、吞吐、内存或外部 I/O 指标。

| 分支数 | 节点数 | 边数 | root 扇出数 | join 扇入数 | 实际执行节点数 | 轨迹输入条目数 | join 输出 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 3 | 2 | 1 | 1 | 3 | 2 | 1 |
| 10 | 12 | 20 | 10 | 10 | 12 | 20 | 10 |
| 100 | 102 | 200 | 100 | 100 | 102 | 200 | 100 |

**仅限上述证据的结论：** 当前 Spike 原型能在固定合成菱形图上确定性地表达 fan-out 值传递、fan-in 求和、FIFO 完成顺序、轨迹记录及缺失边端点诊断。两种校验策略的可观察差异是失败前是否留下部分轨迹和值；规模阶梯只验证所选图的计数关系，不证明性能、扩展性或产品语义优劣。

## 限制

- 当前执行器是串行 FIFO toy，只支持静态整数值或对全部直接前驱求和；它不是通用 DAG 调度器、并行执行器或生产 capability 运行时。
- 全量预检只诊断边端点引用未声明节点，没有完整定义或验证环路、重复节点名、重复边、字段类型、缺失字段、运行时异常及多类错误的处理。
- 四个比较夹具均为小型固定图，其中只有一个缺失 source 的失败案例；不能外推到多缺陷图、分支失败、取消、重试、背压、副作用或真实工作负载。
- 空图案例不覆盖 JSON `null`、缺键、非数组字段、空节点名或空边端点；Unicode 案例不覆盖规范化、等价字符去重、非法 Unicode、编码转换或长度上限。
- 逐节点校验留下的部分结果不提供事务、回滚或副作用安全保证；本比较没有测量两种策略的耗时、内存或诊断收益。
- 1、10、100 分支共享同一种 root—branches—join 形状。轨迹计数由生成器和实现共同决定，不是复杂度、并行度、吞吐或可扩展性测量。
- 本次完整 suite 在当前工作区和 Python 环境中通过，不构成干净克隆、跨 Python 版本、跨平台或跨实现的一致性承诺。任务 2.11 的随机图实验见文末；任务 2.12–2.18 的调度、公平性、失败和背压实验不在本文证据范围内。

## 未验证假设

- 最小菱形图足以隔离 fan-out 值传递、fan-in 值汇总和依赖顺序，只是研究抽样假设，不代表真实项目拓扑或足够覆盖率。
- 用静态整数和直接前驱求和表示数据流是可复现的合成建模选择；真实 capability 的类型、输出键及聚合策略尚未验证。
- FIFO 完成顺序、节点与边声明顺序及数组位置诊断都是本原型的实验约定，不是唯一合法调度或诊断契约。
- 接受零节点图、精确保留 Unicode 且不做规范化，是当前边界夹具的预期，不是已批准的图校验或标识规则。
- “执行前拒绝所有声明缺陷更适合产品”及“失败前部分轨迹有助于诊断或恢复”都未由真实使用场景验证；后者也可能带来误用、重复副作用和状态管理成本。
- 以分支数同时缩放 fan-out 与 fan-in、使用完整轨迹推导计数，只便于本次复现；独立扇出/扇入、深度、值大小及低开销指标应如何建模仍未验证。

## 未决项

1. **失败汇合语义：** 一个 fan-out 分支失败后，join 应等待全部前驱、跳过、取消，还是支持 partial、quorum 或 best-effort？本主题没有执行分支失败实验，不能预选产品规则。
2. **校验与失败结果：** 应在执行前拒绝完整图中的缺陷，还是允许逐节点校验并保留部分状态？部分输出、副作用、恢复、回滚以及多错误聚合需要怎样的契约，仍待独立决策。
3. **图与调度边界：** 环路、重复节点或边、动态图、不同调度策略、真实并行、资源上限和背压应如何处理，尚未由本主题验证。
4. **输入与标识规则：** 是否允许空图，如何拒绝 `null` 或结构错误，以及 Unicode 规范化、长度限制和整数范围应遵循什么规则，仍未决定。
5. **证据代表性：** 需要哪些可安全使用的工作负载样本、规模维度和性能/资源指标才有决策价值，仍待后续研究；当前确定性计数不能回答这些问题。

## 复现命令

从仓库根目录执行。前四条命令只验证命名夹具可由本地 JSON 解析器读取；比较与规模命令打印 UTF-8 JSON 到标准输出。`PYTHONDONTWRITEBYTECODE=1` 用于避免新增字节码文件。

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-empty.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-unicode.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in_comparison.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py | cmp - docs/research/spike-11-topology-benchmarks/benchmarks/fan-out-与-fan-in-scale.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

可判定的重放点：

- 比较输出的 `cases` 依次对应有效、无效、空图和 Unicode 四个夹具；无效案例中两种策略诊断相同，但只有逐节点策略列出已执行的 `root、left、right`。
- 规模输出包含 1、10、100 三个分支数，`metric_kind` 为 `deterministic_counts`，计数与上表一致；`cmp` 无输出且退出码为 0 表示 stdout 与保存报告逐字节一致。
- 完整单测应无失败或错误。**任务 2.10 完成时的实际结果为 `Ran 51 tests in 0.019s`，随后报告 `OK`，即 51/51 通过。** 加入任务 2.11 后的重跑结果见文末。该耗时仅是测试运行器输出，不作为性能结论。

## 固定种子随机图实验（任务 2.11）

### 合成契约

- `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py` 新增 `generate_random_fan_out_fan_in_graph(seed, branch_count)`。它使用函数私有的 `random.Random(seed)`，要求 `branch_count >= 1`，生成唯一分支名、32 位非负整数根值，并分别打乱完整节点数组和边数组；不读写全局随机状态，也不使用外部服务。
- 图形固定为 `root → {branch_000, ...} → join`：N 个分支对应 `N+2` 个节点和 `2N` 条边。每个分支恰有一条来自 root 的入边和一条指向 join 的出边；只有 root 声明静态值。节点和边的数组位置均属于重放时比较的输入顺序。
- `spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in.py` 的不变量辅助断言检查节点名唯一、边无重复且恰好覆盖上述两类连接、每个节点恰好完成一次、轨迹索引连续、所有 source 先于 target、分支完成顺序与 root 出边的相对顺序一致，以及 root、branch、join 的输入输出和最终值关系。join 的最终值必须为 `root.value * branch_count`。

### 观察结果

- 从仓库根目录运行 `python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v`，实际输出 `Ran 54 tests in 0.019s`，随后为 `OK`，即 54/54 通过；其中 fan-out/fan-in 行为测试由 5 项增至 8 项。
- 固定 `seed=20261203`、`branch_count=12` 独立生成两次，测试分别比较完整 `nodes` 和 `edges` 列表，因而节点顺序与边顺序都参与相等性判断；随后两次 `run_fan_out_fan_in()` 的 `completion_sequence`、`trajectory` 和 `final_values` 完整结果完全相等。该案例包含 14 个节点和 24 条边。
- 另对 `(seed, branch_count) = (0, 1)、(1, 2)、(42, 8)、(2**32, 12)` 检查上述不变量；单分支案例包含 3 个节点和 2 条边。`branch_count` 为 0 和 -1 时，测试明确断言抛出包含 `branch_count` 的 `ValueError`。
- 实验仅使用 Python 标准库和本地内存合成整数及名称，没有调用外部模型、付费 API 或公网服务。

### 限制

- 生成器只随机化分支名排列、节点/边声明顺序和根值，拓扑形状始终是单个 root、单层分支和单个 join；它不产生一般随机 DAG、多层的 fan-out/fan-in、环路、重复边或缺失端点。
- 同 seed 验证来自同一本地测试进程中的独立生成与执行，不构成跨 Python 版本、跨实现或跨平台随机序列兼容承诺。测试也没有要求不同 seed 必须产生不同图，未评估随机分布或覆盖率。
- 最大案例只有 12 个分支、14 个节点；不变量和完整 suite 通过不提供性能、规模代表性、真实项目分布、并行执行或资源控制证据。测试耗时只是运行器输出，不是性能指标。

### 未验证假设

- 将节点和边数组顺序作为重放契约、让分支完成顺序跟随 root 出边顺序，以及让 join 对全部分支求和，都是本 Spike 的合成建模选择，不是已批准的 Specry 图 schema、调度规则或汇合策略。
- 要求随机生成器至少有一个分支是当前局部边界选择；它与既有空图夹具的接受行为服务于不同案例，不能据此决定真实系统是否允许零节点或零分支图。
- 固定 seed 的单一形状是否足以支持后续 FIFO/critical-path 比较、公平性、失败注入或规模实验，仍未验证；这些后续任务需要各自明确新的输入和结论边界。

### 复现命令

```bash
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```
