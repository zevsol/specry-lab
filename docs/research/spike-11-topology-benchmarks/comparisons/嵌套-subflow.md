# 嵌套 subflow：执行前全量预检与进入 subflow 时校验

本比较仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API 或失败处理决策。两种策略使用**同一组固定合成输入**，只改变 subflow 入口/出口引用的检查时机；局部 FIFO、入口整数注入、出口值映射、嵌套轨迹和诊断码保持不变。

## 比较契约

| 策略标识 | 实现与检查时机 | 失败结果语义 |
| --- | --- | --- |
| `preflight_all`（执行前全量预检） | 复用 `spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py` 的 `run_nested_subflow()`；在执行任何外层节点前，递归检查所有 subflow 的 `entry` 和 `output`。 | 发现未声明内部节点后返回 `ok=false`、`error` 和 `diagnostics`，不返回 `final_values` 或 `trajectory`，没有节点被执行。 |
| `validate_at_subflow`（进入 subflow 时校验） | 隔离实现位于 `spikes/spike-11-topology-benchmarks/src/嵌套_subflow_comparison.py` 的 `run_nested_subflow_at_subflow()`；普通节点可直接完成，选中 subflow 节点后、执行内部图前，递归检查该节点的完整内部子树。通过检查后复用现有 `_run_flow()` 执行该子树。 | 在首个被选中的无效 subflow 处停止，保留当前层此前已完成节点的 `completion_sequence`、`trajectory` 和 `final_values`；当前 subflow、其内部节点及后续节点不执行。 |

第二种策略不是内部节点逐个校验：它在 subflow 边界一次性预检完整子树，因此固定无效例不会产生部分内部轨迹。两种策略对同一缺陷使用相同的 `NESTED_SUBFLOW_MISSING_NODE`、完整字段路径和消息。

比较报告由 `build_comparison()` 对每个夹具的同一个 `graph` 对象依次调用两种策略，保留完整输入，并统一提取当前层执行节点、最终值、诊断位置及递归的 `subflows` 摘要。成功结果原本不含 `ok` 字段，摘要规范化为 `ok=true`；全量预检失败时缺少 `final_values`，摘要规范化为 JSON `null`。这些摘要字段不改变原始结果 schema。

## 同一组固定合成输入

| 顺序 | 本地命名夹具 | 固定输入 |
| --- | --- | --- |
| 1 | `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json` | `root(value=1) → child[inner_root → {left, right} → join] → after`；内部出口为 `join`，外层只消费其映射值 `2`。 |
| 2 | `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json` | 与上一例使用相同节点、边和顺序，唯一差异是 `nodes[1].subflow.output` 从 `join` 改为未声明的 `missing`。 |
| 3 | `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-empty.json` | 外层只有 `child`；`subflow.nodes=[]`、`subflow.edges=[]`，但入口和出口仍分别引用 `entry`、`output`。 |
| 4 | `spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-unicode.json` | `根🙂(value=2) → 子流程🧩[入口→一 → 内层∑[入口→二 → 出口→二] → 出口→一]`；包含两层 subflow，全部最终值为 `2`。 |

脚本严格按上表顺序加载四个既有夹具，并把相同的 `nodes` 和 `edges` 分别传给两种策略。没有增加随机数据、真实用户资料、外部模型、付费 API 或公网服务。

## 本地重放

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/src/嵌套_subflow_comparison.py
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令向标准输出打印确定性的 UTF-8 JSON；`cases` 顺序与固定输入表一致，每个案例同时包含 `preflight_all` 和 `validate_at_subflow` 的观察。第二条命令运行包括 `spikes/spike-11-topology-benchmarks/tests/test_嵌套_subflow_comparison.py` 在内的完整 Spike 测试套件。

**本次实际结果（2026-12-03）：** 比较命令成功退出并产生下表所列结果；完整单元测试共运行 **87 项**，结果为 **OK**。测试还断言两次 `build_comparison()` 的完整报告相等、两个成功夹具的两种策略完整结果相等，以及深层出口缺陷在执行所选内部子树前被定位。

## 观察结果与取舍

下表的“观察”均来自上述命令的实际输出，而不是性能推测或产品语义声明。

| 固定输入 | 观察：`preflight_all` | 观察：`validate_at_subflow` | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| 有效单层嵌套链，root 值为 `1` | 摘要 `ok=true`；外层完成顺序 `root → child → after`；内部顺序 `inner_root → left → right → join`；外层最终值为 `root=1、child=2、after=2`；无诊断。 | 完整结果与全量预检相同，包括入口注入、出口映射、每节点输入快照、嵌套轨迹和最终值。 | 本例中检查时机不改变成功结果。全量预检在 root 执行前检查子树；另一种策略直到 child 被选中才检查，但本实验没有测量哪种更快。 | 只有一条外层链和一层四节点内部图；不能据此推断运行时、内存、多层深度、并发或真实工作负载表现。 |
| `nodes[1].subflow.output=missing`，其余与有效链相同 | `ok=false`；已执行节点为 `[]`；原结果不含 `final_values` 和 `trajectory`；诊断路径为 `nodes[1].subflow.output`。 | `ok=false`；仅 root 已完成并保留值 `1`；child、after 和全部内部节点均未执行；诊断码、路径和消息与全量预检相同。 | 全量预检避免产生本例的部分输出。进入 subflow 时校验提供失败前的 root 轨迹，代价是调用方必须显式处理部分结果；它仍在内部图启动前检查完整子树，不提供内部部分执行。 | 只有一个直接位于 child 的缺失出口；未在比较样本中覆盖多个外层 subflow、多个缺陷、恢复、重试、取消、副作用回滚或部分输出的业务可用性。 |
| 空内部图，入口/出口分别为 `entry`、`output` | `ok=false`；依次诊断 `nodes[0].subflow.entry` 和 `nodes[0].subflow.output`；原结果不含执行字段。 | `ok=false`；诊断及顺序相同；没有节点执行，但失败结果显式保留空的 `completion_sequence`、`trajectory` 和 `final_values={}`。 | 两种策略都没有执行节点，因此本例不呈现部分工作量差异，只呈现失败 schema 差异。不能仅用此例证明延迟校验能保留有意义的前序轨迹。 | 空数组不等于 JSON `null`、缺键或非数组字段；本例不覆盖空节点名、入口前驱、环路或空 subflow 的独立产品诊断。 |
| Unicode 两层嵌套链，根值为 `2` | 摘要 `ok=true`；外层完成顺序为 `根🙂 → 子流程🧩`，两层内部顺序分别为 `入口→一 → 内层∑ → 出口→一`、`入口→二 → 出口→二`；无诊断。 | 完整结果与全量预检相同，各层 Unicode 节点名、轨迹输入键和最终值 `2` 精确保留。 | 在当前同步 FIFO 与整数映射路径中，两种检查时机均未引入 Unicode 或跨层值差异；选择检查时机与名称编码是两个独立问题。 | 只覆盖固定字符序列、两层线性嵌套和一个整数值；不覆盖 Unicode 规范化、跨层同名、分支、深度上限、编码转换或真实用户文本。 |

## 结论（仅限上述合成案例）

- 两个成功案例中，两种策略的完整结果一致；含缺失出口的无效案例显示，核心差异是**失败前是否允许前序外层节点留下部分轨迹和值**，而不是诊断码或位置。
- 空内部图案例中，两种策略都在任何节点执行前返回相同的两条诊断；进入 subflow 时校验只额外保留了空的部分结果字段。
- 若实验约束要求“任何入口/出口声明缺陷都不得留下部分输出”，本例的全量预检满足该约束；若需要失败前的外层轨迹，进入 subflow 时校验提供了它，同时引入部分结果处理责任。这些只是两种可替换语义的证据，不选择或批准其中任何一种作为 Specry 产品策略。

## 限制

- 固定比较样本只有四个小型夹具，其中两个成功、两个失败；结论不能外推到多个独立 subflow、多缺陷图、循环、并发、取消、重试或真实项目分布。
- 本次没有采集耗时、吞吐或内存数据，也没有设置性能目标；“执行前检查”与“进入 subflow 时检查”只是控制流程描述，不是性能优劣结论。
- 进入 subflow 时校验的部分结果不提供事务、回滚或副作用安全保证；完整子树预检也不意味着能发现运行中异常。
- 当前实现只诊断 subflow 入口/出口引用未声明内部节点，不覆盖同层边端点、重复节点名、入口前驱、其他 schema 错误或内部运行时失败传播。
- 报告中的 `ok=true` 是成功结果的摘要补充，预检失败的 `final_values=null` 表示原字段缺失；`subflows` 是便于比较的递归摘要，不是新的生产结果契约。

## 未验证假设

- “失败前的外层部分轨迹有助于诊断或恢复”尚未由真实使用场景验证；它也可能造成误用、重复副作用或额外的状态管理成本。
- “在任何节点执行前拒绝所有无效 subflow 更适合产品”尚未验证；当前证据只说明它能避免这一个合成案例的部分输出。
- 在 subflow 边界预检完整子树只是为隔离检查时机而选的实验策略；是否应逐内部节点校验、允许部分内部结果或采用其他恢复语义仍未决定。
- 两种策略沿用同一诊断码、路径和消息是为了隔离检查时机这一变量；未来产品是否应统一这些失败 schema 仍未决定。
- 用四个小型固定案例隔离成功、单点失败、空内部图和 Unicode 两层嵌套只是研究抽样假设，不代表真实项目拓扑、数据类型、工作负载分布或足够的验证覆盖率。
