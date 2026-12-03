# 嵌套 subflow 发现总结

本文仅汇总 Spike-11 任务 3.1–3.10 的可替换 Phase-0 研究证据。结论限于当前 toy 实现和本地合成输入，不构成已批准的 Specry 架构、生产 API、调度规则、失败传播语义或性能目标。

## 支持证据

### 仓库静态观察

以下来源用于定位本主题建立前的已有行为；静态阅读本身不代表产品决策。

| 来源 | 可定位观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/src/topic_01_schedule.py:39-72`、`:84-149` | 既有调度器按当前层的节点名、前驱计数和 FIFO ready 队列工作。 | 没有定义跨层节点展开、入口注入、出口映射或嵌套调用。 |
| `spikes/spike-11-topology-benchmarks/src/topic_01_failures.py:11-39` | 平坦图中，直接前驱未成功会使后继以 `dependency_not_succeeded` 跳过。 | 没有定义内部节点失败如何映射到 subflow 节点和外层后继。 |
| `spikes/spike-01-yaml-projector/projector.py:28-60` | 另一个 Spike 能把 `parent_id` 投影为树并处理父级环。 | 结构父子关系不是可执行 subflow，也不证明运行时数据传递。 |

完整基线、最小输入输出契约和验收例见 `docs/research/spike-11-topology-benchmarks/topics/嵌套-subflow.md`。这些来源没有证明仓库在本主题之前已经支持嵌套 subflow。

### 本次本地合成实验观察

本次于 2026-12-03 从仓库根目录重放四份夹具的 JSON 解析、策略比较、规模脚本和完整 Spike 单测。实验只使用 Python 标准库、本地源码和合成整数及名称，没有调用外部模型、付费 API 或公网服务。

| 证据与引用产物 | 固定输入或断言 | 本次运行及测试支持的观察 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json`；`spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py:49-125`；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py:14-23` | `root(value=1) → child[inner_root → {left, right} → join] → after`。 | 外层完成顺序为 `root → child → after`，内部为 `inner_root → left → right → join`；根值 `1` 注入内部入口，`join=2` 映射为 `child=2`，`after` 只消费该映射值并输出 `2`。各层轨迹分离、索引连续，完整结果与夹具相等且重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json`；`spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py:4-46`、`:116-125`；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py:25-66` | 仅把 `nodes[1].subflow.output` 从 `join` 改为未声明的 `missing`。 | 执行前返回 `NESTED_SUBFLOW_MISSING_NODE`，路径为 `nodes[1].subflow.output`，`error` 等于首条诊断消息，不返回轨迹或最终值。另一个测试内双缺陷案例断言入口先于出口的位置排序及重复运行一致性。 |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-empty.json`；上述实现；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py:68-90` | `subflow.nodes=[]`、`subflow.edges=[]`，但入口和出口仍引用 `entry`、`output`。 | 依次返回指向 `nodes[0].subflow.entry` 和 `nodes[0].subflow.output` 的两条缺失节点诊断，没有部分轨迹，重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-unicode.json`；上述实现；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow.py:92-115` | `根🙂(value=2) → 子流程🧩[入口→一 → 内层∑[入口→二 → 出口→二] → 出口→一]`。 | 精确保留两层 subflow 的 Unicode 名称、输入键和嵌套轨迹；外层及两层内部完成序列分别包含 2、3、2 个节点，深层出口输入为 `{"入口→二": 2}`，全部最终值为 `2`，重复运行相等。 |
| `spikes/spike-11-topology-benchmarks/src/嵌套_subflow_comparison.py:60-177`；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow_comparison.py:25-128`；`docs/research/spike-11-topology-benchmarks/comparisons/嵌套-subflow.md` | 同一组四个夹具分别经过 `preflight_all` 和 `validate_at_subflow`。 | 两个成功案例的完整结果一致。缺失出口案例中，两者诊断相同；全量预检没有已执行节点，进入 subflow 时校验仅保留已完成的 `root=1`，child、after 和内部节点均未执行。空内部图案例中两者都无节点执行，后者额外保留空的部分结果字段。报告重复构建相等。 |
| `spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py:12-45`、`:84-115`；`spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow_benchmark.py:19-64`；`docs/research/spike-11-topology-benchmarks/benchmarks/嵌套-subflow-scale.json` | 固定 `root.value=1`，规模为 1、10、100 层 subflow 的单链。 | 三个规模均成功；报告重复构建及 JSON 往返一致。本次规模脚本 stdout 与已保存 JSON 逐字节一致。 |

比较中的 `validate_at_subflow` 会在被选中的 subflow 边界预检完整内部子树，不是逐个内部节点校验。其部分结果不提供事务、回滚或副作用安全保证。摘要中全量预检失败的 `final_values=null` 表示原结果缺少该字段，不是执行器返回了 JSON `null`。

规模脚本只产生以下确定性计数，不包含耗时、吞吐、内存或外部 I/O 指标。

| subflow 层数 | 声明节点数 | 声明边数 | 声明 subflow 数 | 实际执行节点数 | 实际执行 subflow 数 | 轨迹输入条目数 | 外层最终输出 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 5 | 3 | 1 | 5 | 1 | 3 | 1 |
| 10 | 23 | 12 | 10 | 23 | 10 | 12 | 1 |
| 100 | 203 | 102 | 100 | 203 | 100 | 102 | 1 |

**仅限上述证据的结论：** 当前 Spike 原型能在固定合成图上确定性地表达递归 subflow、整数入口注入、单出口值映射、局部 FIFO 完成顺序和嵌套轨迹，并能定位未声明的入口或出口引用。两种校验策略的核心可观察差异是失败前是否留下前序外层轨迹和值；规模阶梯只验证所选嵌套链的计数关系，不证明性能、扩展性或产品语义优劣。

## 限制

- 当前执行器是同步串行 FIFO toy，只支持静态整数值、直接前驱求和和单出口映射；它不是通用 DAG 调度器、并行执行器或生产 capability 运行时。
- 全量预检只诊断 subflow 入口/出口引用未声明内部节点，没有完整定义或验证同层边端点、重复节点名、入口前驱、环路、重复边、字段类型、缺失字段及其他 schema 错误。
- 失败案例都是声明缺陷，不覆盖内部运行时异常、节点失败、重试、取消、恢复或外层失败传播；声明预检通过也不保证运行时成功。
- 空内部图案例不覆盖 JSON `null`、缺键、非数组字段或空名称；Unicode 案例不覆盖规范化、等价字符去重、非法 Unicode、编码转换、跨层同名或长度上限。
- 进入 subflow 时校验留下的部分结果不提供事务、回滚或副作用安全保证；本比较没有测量两种策略的耗时、内存或实际诊断收益。
- 1、10、100 层共享同一种单入口、单出口、无分支的嵌套链形状。轨迹计数由生成器和实现共同决定，不是复杂度、并行度、吞吐或可扩展性测量；100 层也不是已证明的最大支持深度。
- 本次完整 suite 在当前工作区和 Python 环境中通过，不构成干净克隆、跨 Python 版本、跨平台或跨实现的一致性承诺。任务 3.11–3.18 的随机图、调度、公平性、失败和背压实验不在本文证据范围内。

## 未验证假设

- 用显式 `entry`/`output` 表达单值跨层映射足以隔离嵌套边界，只是研究抽样假设；真实 capability 可能需要多输入、多输出、类型或键名映射。
- 把 subflow 当作外层的一个同步完成节点并保留嵌套 `FlowResult`，只是可重复的观测模型；扁平化事件流、流式输出、原子性和并发语义均未验证。
- 整数求和、FIFO、局部命名和精确保留 Unicode 均为本原型的实验约定，不是唯一合法聚合、调度或标识契约。
- “执行前拒绝所有声明缺陷更适合产品”及“失败前外层部分轨迹有助于诊断或恢复”都未由真实使用场景验证；后者也可能带来误用、重复副作用和状态管理成本。
- 以深度作为规模维度、让非最深层出口承载下一层 subflow，以及使用完整轨迹推导计数，只便于本次复现；宽度、并列 subflow、边密度、值大小和低开销指标应如何建模仍未验证。

## 未决项

1. **内部失败边界：** 内部节点失败时，subflow 是否作为原子节点失败、是否暴露内部部分成功、是否保留内部轨迹，以及外层后继是跳过、恢复还是取消，仍未决定。
2. **校验时机与部分结果：** 应在执行前拒绝完整子树中的缺陷，还是允许进入 subflow 时校验并保留前序外层状态？部分输出、副作用、恢复、回滚及多错误聚合需要怎样的契约，仍待独立决策。
3. **图与 schema 边界：** 环路、重复节点或边、非法字段、空 subflow、多入口、多出口、跨层同名和最大深度应如何处理，尚未由本主题验证。
4. **执行与资源语义：** 真实并发、调度策略、失败传播、重试、取消、背压和资源上限如何跨越 subflow 边界，仍待后续实验。
5. **证据代表性：** 需要哪些可安全使用的工作负载样本、规模维度和性能/资源指标才有决策价值，仍待后续研究；当前确定性计数不能回答这些问题。

## 复现命令

从仓库根目录执行。前四条命令只验证命名夹具可由本地 JSON 解析器读取；比较与规模命令打印 UTF-8 JSON 到标准输出。`PYTHONDONTWRITEBYTECODE=1` 用于避免新增字节码文件。

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-empty.json > /dev/null
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-unicode.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/src/嵌套_subflow_comparison.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py | cmp - docs/research/spike-11-topology-benchmarks/benchmarks/嵌套-subflow-scale.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

可判定的重放点：

- 比较输出的 `cases` 依次对应有效、无效、空内部图和 Unicode 四个夹具；无效案例中两种策略诊断相同，但只有进入 subflow 时校验列出已执行的 `root`。
- 规模输出包含 1、10、100 三个 subflow 深度，`metric_kind` 为 `deterministic_counts`，计数与上表一致；`cmp` 无输出且退出码为 0 表示 stdout 与保存报告逐字节一致。
- 完整单测应无失败或错误。**任务 3.10 本次实际结果为 `Ran 90 tests in 0.068s`，随后报告 `OK`，即 90/90 通过。** 该耗时仅是测试运行器输出，不作为性能结论。
- 本次四份 JSON 解析、比较脚本及规模报告 `cmp` 均以退出码 0 完成；并以 `test -f` 核验上述四份夹具、三个实现/基准文件和三个对应测试文件均存在。
