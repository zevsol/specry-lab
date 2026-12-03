# 线性 pipeline 发现总结

本文仅总结 Spike-11 的可替换 Phase-0 研究证据。结论限于当前玩具实现和本地合成输入，不构成已批准的 Specry 架构、生产 API、调度策略或性能目标。

## 支持证据

### 仓库静态观察

以下来源在本次任务中进行了源码阅读；这些观察不是对旧 Spike 测试套件的本次运行结果。

| 来源 | 可定位观察 | 证据边界 |
| --- | --- | --- |
| `spikes/topology-lab/pipeline.py:21-66`、`:87-123` | 既有 toy 将阶段声明为名称、输入键、输出键和本地函数；`Pipeline.run()` 按列表顺序读写共享状态，并返回连接顺序、逐阶段轨迹、最终状态和错误。 | 这是固定顺序的内存管道，不是通用 DAG 调度器。 |
| `spikes/topology-lab/fixtures.py:140-178` | 既有合成动作表通过输出键与后续输入键构成顺序数据流。 | 动作名称、组合及顺序均为实验词汇。 |
| `spikes/topology-lab/tests/test_pipeline.py:95-134` | 现存断言检查轨迹顺序、连续索引、相邻阶段值传递及声明输出键。 | 静态阅读不替代本次执行这些旧测试。 |
| `spikes/topology-lab/tests/test_pipeline_failures.py:44-88` | 现存失败测试描述中间异常后的短路、保留前序轨迹及不调用后续阶段。 | 不能据此推出 Spike-11 的全量预检或部分状态语义。 |
| `spikes/topology-lab/README.md:1-21`、`:57-61` | 原 Spike 明确把自身限定为 toy prototype，并禁止从 toy 速度或模块命名外推生产边界。 | 既有材料本身也不构成架构批准。 |

上述基线的汇总及输入输出契约见 `docs/research/spike-11-topology-benchmarks/topics/线性-pipeline.md`。

### 本次本地合成实验观察

本次于 2026-12-03 从仓库根目录重放策略比较、规模脚本和完整 Spike 单测；仅使用 Python 标准库、本地源码和合成 JSON，没有调用外部模型、付费 API 或公网服务。

| 证据与引用产物 | 固定输入或断言 | 本次及测试支持的观察 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json`；`spikes/spike-11-topology-benchmarks/src/线性_pipeline.py`；`spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline.py` | `raw="x"`，A → B → C，各阶段追加一个固定后缀。 | 实际执行顺序为 A → B → C；最终 `c="xABC"`；轨迹索引为 0、1、2；测试比较完整结果并断言重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json`；上述实现与测试 | B 的输入改为无来源键 `missing`。 | 全量预检返回 `LINEAR_PIPELINE_MISSING_INPUT`，路径为 `stages[1].inputs[0]`，`error` 等于首条诊断消息，且不执行阶段。另一个测试内双缺陷案例断言诊断按阶段和输入位置稳定排序。 |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-empty.json`；上述实现与测试 | 单阶段读取 `raw=""`，追加 `A`。 | 空字符串被保留为实际输入并得到 `a="A"`；本原型没有把空字符串当作缺键。 |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-unicode.json`；上述实现与测试 | `raw="你好🙂"`，Unicode 阶段名、输出键及后缀 `→世界`。 | 最终 `结果="你好🙂→世界"`；测试对完整结果及 Unicode 字符作精确比较。 |
| `spikes/spike-11-topology-benchmarks/src/线性_pipeline_comparison.py`；`spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline_comparison.py`；`docs/research/spike-11-topology-benchmarks/comparisons/线性-pipeline.md` | 同一组四个夹具分别经过 `preflight_all` 和 `check_per_stage`。 | 三个成功案例的完整结果一致。无效案例中，两者给出相同诊断；全量预检没有已执行阶段，逐阶段检查已执行 A 并保留 `raw="x"`、`a="xA"`。比较报告重复构建相等。 |
| `spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py`；`spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline_benchmark.py`；`docs/research/spike-11-topology-benchmarks/benchmarks/线性-pipeline-scale.json` | 固定 `raw="x"`，每阶段追加 `.`，规模为 1、10、100。 | 三个规模均成功，实际执行阶段数、轨迹输入条目数和轨迹输出条目数均等于阶段数；最终输出字符数分别为 2、11、101；报告重复构建及 JSON 往返一致。 |

无效案例的比较摘要中，全量预检的 `final_state` 显示为 JSON `null`，这是比较器对缺失字段的摘要表示；原始预检失败结果不包含 `final_state` 或 `trajectory` 字段。

规模脚本本次实际输出如下确定性计数；这些计数不是耗时、吞吐、内存或外部 I/O 指标。

| 阶段数 | 相邻依赖数 | 实际执行阶段数 | 轨迹输入条目数 | 轨迹输出条目数 | 最终输出字符数 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 1 | 1 | 1 | 2 |
| 10 | 9 | 10 | 10 | 10 | 11 |
| 100 | 99 | 100 | 100 | 100 | 101 |

**仅限上述证据的结论：** 当前 Spike 原型能够在固定合成链上确定性地表达顺序、相邻值传递、轨迹记录和无来源输入诊断；两种检查策略的可观察差异是失败前是否留下部分执行状态。规模阶梯只验证所选案例的计数关系，不证明性能、扩展性或产品语义优劣。

## 限制

- 当前执行器只实现本地字符串 `append`，并只消费每阶段第一个输入键、写入第一个输出键；它不是通用能力图、DAG、并行调度器或生产执行引擎。
- 静态诊断只覆盖“输入既不是 `raw`，也不是前序阶段输出”。其他 schema 错误、重复或缺失名称、多个输入输出、运行中异常、副作用、重试、取消、资源上限和失败恢复均未由本原型验证。
- 空字符串和 Unicode 案例各只有一个阶段；未定义或验证 JSON `null`、缺失 `raw`、空阶段数组、长度上限、Unicode 规范化、非法 Unicode 或编码转换语义。
- 四个比较夹具中只有一个小型无效案例；不能外推到多缺陷图、分支、fan-out/fan-in、嵌套 subflow、共享依赖或真实用户工作负载。
- 1、10、100 的规模阶梯只生成单字符追加链并记录轨迹计数；没有测量耗时、吞吐、内存或渐进复杂度，也没有设置性能门槛。
- 本次运行的是 `spikes/spike-11-topology-benchmarks/tests` 下的完整套件；对 `spikes/topology-lab` 的证据仅为静态源码阅读，未在本次任务中运行其独立测试套件。

## 未验证假设

- 用有序数组位置表示线性连接、用“连接顺序等于轨迹顺序”判定本例顺序性，只是实验建模选择，不排除其他合法执行模型。
- 在执行前收集全部无来源输入并拒绝运行，只是 `preflight_all` 的实验语义；它是否优于逐阶段检查、阻塞、跳过或其他产品策略尚未验证。
- 保留失败前轨迹和部分状态可能有助于诊断，也可能引入误用、重复副作用或状态管理成本；本实验没有验证其真实收益与风险。
- 接受空字符串、精确保留 Unicode 且不做规范化，是当前合成契约的预期，不是已批准的输入校验或文本处理规则。
- 以阶段数作为唯一规模维度，以及使用完整轨迹推导计数，便于本次复现，但不代表未来系统应采用相同规模模型或可观测性设计。
- 小型固定夹具足以隔离本任务的若干行为，不代表真实项目分布、足够覆盖率或跨 Python 版本和环境的一致性。

## 未决项

1. **缺失输入的产品语义：** 应在执行前拒绝、逐阶段停止，还是标记为阻塞或跳过？失败结果是否应保留部分状态，以及如何处理副作用和回滚，仍需独立决策。
2. **诊断契约范围：** 除无来源输入外，结构错误、运行时异常和多错误聚合需要怎样的错误码、位置、排序及失败 schema，尚未定义。
3. **拓扑扩展：** 当前顺序、诊断及计数结论能否扩展到随机图、不同调度策略、高扇入、并行、取消、重试和背压，尚未验证。
4. **输入边界：** 空阶段、`null`、缺键、重复键、超长字符串和 Unicode 规范化应采用何种规则，仍未决定。
5. **证据代表性：** 需要哪些真实但可安全使用的负载样本，以及哪些性能与资源指标才有决策价值，仍待后续研究；当前计数不能回答这些问题。

## 复现命令

从仓库根目录执行。前四条命令只验证命名夹具可由本地 JSON 解析器读取；随后两条打印 UTF-8 JSON 到标准输出，不写入文件。

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-empty.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-unicode.json > /dev/null
python spikes/spike-11-topology-benchmarks/src/线性_pipeline_comparison.py
python spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

可判定的重放点：

- 比较输出的 `cases` 依次对应有效、无效、空字符串和 Unicode 四个夹具；无效案例中两种策略的诊断码与路径相同，但只有逐阶段策略列出已执行阶段 A。
- 规模输出包含 1、10、100 三个阶段数，`metric_kind` 为 `deterministic_counts`，计数与上表一致。
- 完整单测应无失败或错误。**本次实际结果为 `Ran 11 tests in 0.002s`，随后报告 `OK`，即 11 项全部通过。** 该耗时仅是测试运行器输出，不作为性能结论。

## 固定种子随机图实验（任务 1.11）

### 合成契约

- `spikes/spike-11-topology-benchmarks/src/线性_pipeline.py` 新增 `generate_random_linear_graph(seed, node_count)`。它使用函数私有的 `random.Random(seed)` 打乱唯一节点名，为各节点生成确定性的本地 `append` 后缀，并生成 `raw` 字符串；不使用全局随机状态或外部服务。
- 返回图的 `nodes` 数组顺序就是链式执行顺序，每项沿用 `run_pipeline()` 的阶段结构。`edges` 按相同顺序描述相邻节点，每条边的 `key` 同时是源节点输出键和目标节点输入键。`node_count` 必须至少为 1；单节点图的边列表为空。
- `spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline.py` 的不变量辅助断言检查节点名和输出键唯一、边数等于节点数减一、每条边连接相邻节点、首节点读取 `raw`、轨迹索引和名称与节点顺序一致，以及每个输出等于初始值与截至该节点的全部后缀拼接。

### 观察结果

- 本地从仓库根目录运行 `python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v`，实际执行 14 项测试，全部通过并报告 `OK`。
- 固定 `seed=20261203`、`node_count=12` 独立生成两次，测试分别比较完整 `nodes` 和 `edges` 列表，因此节点顺序与边顺序均参与相等性判断；随后两次调用 `run_pipeline()` 的完整结果也完全相等。
- 另对 `(seed, node_count) = (0, 1)、(1, 2)、(42, 8)、(2**32, 12)` 检查上述不变量；单节点案例明确断言无边，`node_count` 为 0 和 -1 时明确断言抛出包含 `node_count` 的 `ValueError`。
- 实验仅使用 Python 标准库和本地合成字符串，没有调用外部模型、付费 API 或公网服务。

### 限制

- 生成器只产生随机命名和随机后缀的**线性链**，不产生分支、汇合、环路或一般 DAG；本实验没有实现或验证 FIFO、critical-path、资源控制、失败传播及并行调度。
- 固定种子测试证明同一本地测试运行中的重复生成与执行一致，不构成跨 Python 版本、跨实现或跨平台随机序列兼容承诺。
- 测试规模最大为 12 个节点，只验证结构、顺序和值传递，不提供性能、规模代表性或真实项目分布证据。

### 未验证假设

- 将“节点数组顺序即连接顺序”和“相邻边共用输出/输入键”作为线性图不变量，是本 Spike 的合成建模选择，不是已批准的 Specry 图 schema。
- 使用 `random.Random` 的打乱和 32 位随机值生成可复现工作负载，是否足以支持未来调度比较、故障注入或规模实验仍未验证。
- 拒绝零节点和负节点数是当前生成器的局部边界选择；真实系统是否允许空图仍未决定。

### 复现命令

```bash
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```
