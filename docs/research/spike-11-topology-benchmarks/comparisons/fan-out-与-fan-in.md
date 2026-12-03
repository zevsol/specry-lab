# fan-out 与 fan-in：执行前全量预检与逐节点校验

本比较仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API、汇合规则或失败处理决策。两种策略使用**同一组固定合成输入**，只改变缺失节点诊断的时机；FIFO 完成顺序、静态整数值、直接前驱求和和诊断码保持不变。

## 比较契约

| 策略标识 | 实现与检查时机 | 失败结果语义 |
| --- | --- | --- |
| `preflight_all`（执行前全量预检） | 复用 `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py` 的 `run_fan_out_fan_in()`；在执行任何节点前检查全部边端点。 | 发现未声明节点后返回 `ok=false`、`error` 和 `diagnostics`，不返回 `final_values` 或 `trajectory`，没有节点被执行。 |
| `validate_at_node`（逐节点校验） | 隔离实现位于 `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in_comparison.py` 的 `run_fan_out_fan_in_at_node()`；节点执行前校验其声明入边，节点产生输出后、释放后继前校验其声明出边，成功返回前再检查尚未触及的边。 | 在首个与当前处理节点相关的缺陷处停止，保留此前已完成节点的 `completion_sequence`、`trajectory` 和 `final_values`；当前 target 或后续节点不执行。 |

逐节点策略只用两端均已声明的边构建可执行邻接关系和就绪计数，无效边不会作为可满足的前驱参与求和。固定无效例中的 `join` 因有效的 `left → join` 边进入 ready 队列，但在真正执行前检查全部声明入边，发现 `missing → join` 后停止；因此它**没有**以部分前驱执行 join，也不表示 partial、quorum 或 best-effort 汇合语义。

比较报告由 `build_comparison()` 对每个夹具的同一个 `graph` 对象依次调用两种策略，并统一提取执行节点、最终值和诊断位置。成功结果原本不含 `ok` 字段，摘要规范化为 `ok=true`；全量预检失败时缺少 `final_values`，摘要规范化为 JSON `null`。这些摘要字段不改变原始结果 schema。

## 同一组固定合成输入

| 顺序 | 本地命名夹具 | 固定输入 |
| --- | --- | --- |
| 1 | `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json` | `root(value=1) → {left, right} → join`；四条有效边，两个分支各输出 `1`，join 的两个直接前驱为 left 和 right。 |
| 2 | `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json` | 与上一例使用相同节点和边顺序，唯一差异是 `edges[3].source` 从 `right` 改为未声明的 `missing`；其余三条边不变。 |
| 3 | `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-empty.json` | `nodes=[]` 且 `edges=[]`，表示零节点、零边的退化 DAG。 |
| 4 | `spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-unicode.json` | `根🙂(value=2) → {左→枝, 右→枝} → 汇合∑`；四条有效边，两个分支各输出 `2`。 |

脚本严格按上表顺序加载四个既有夹具，报告中的 `input` 完整保留实际传入两种策略的 `nodes` 和 `edges`。没有增加随机数据、真实用户资料、外部模型、付费 API 或公网服务。

## 本地重放

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in_comparison.py
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令向标准输出打印确定性的 UTF-8 JSON；`cases` 顺序与固定输入表一致，每个案例同时包含 `preflight_all` 和 `validate_at_node` 的观察。第二条命令运行包括 `spikes/spike-11-topology-benchmarks/tests/test_fan_out_与_fan_in_comparison.py` 在内的完整 Spike 测试套件。

**本次实际结果（2026-12-03）：** 比较命令成功退出并产生下表所列结果；完整单元测试共运行 **48 项**，结果为 **OK**。测试还断言两次 `build_comparison()` 的完整报告相等，以及三个成功或边界夹具的两种策略完整结果相等。

## 观察结果与取舍

下表的“观察”均来自上述命令的实际输出，而不是性能推测或产品语义声明。

| 固定输入 | 观察：`preflight_all` | 观察：`validate_at_node` | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| 有效菱形图，root 值为 `1` | 摘要 `ok=true`；完成顺序 `root → left → right → join`；最终值依次为 `1、1、1、2`；无诊断。 | 完整结果与全量预检相同，包括 FIFO 顺序、每节点输入快照和 join 输出 `2`。 | 本例中检查时机不改变成功结果。全量预检在执行前检查完整声明；逐节点策略把检查嵌入节点处理并在结束前补查未触及边，但本实验没有测量哪种更快。 | 只有四节点、四条边和一个整数汇合；不能据此推断运行时、内存、并发、更大扇出/扇入或真实工作负载表现。 |
| `edges[3].source=missing`，其余与有效菱形图相同 | `ok=false`；已执行节点为 `[]`；原结果不含 `final_values` 和 `trajectory`；诊断为 `FAN_OUT_FAN_IN_MISSING_NODE`，路径 `edges[3].source`。 | `ok=false`；`root、left、right` 已完成并保留值 `1`；join 未执行且没有最终值；诊断码、路径和消息与全量预检相同。 | 全量预检避免产生本例的部分输出，但在失败前检查完整声明。逐节点校验提供失败前的实际轨迹和部分值，代价是调用方必须显式处理部分结果，而且未触及的声明缺陷不会提前阻止节点执行。 | 只有一个缺失 source 缺陷；未在比较样本中覆盖多个缺陷、缺失 target、恢复、重试、取消、副作用回滚或部分输出的业务可用性。 |
| 空图，`nodes=[]`、`edges=[]` | 摘要 `ok=true`；执行节点为 `[]`，最终值为 `{}`，无诊断。 | 完整结果与全量预检相同，三个原始结果字段均为空。 | 两种策略都接受当前实验契约中的零节点图；本例没有呈现检查时机差异，因此不能用它支持任一失败策略。 | 空数组不等于 JSON `null`、缺键或非数组字段；本例也不覆盖空节点名、空边端点、环路或规模上限。 |
| Unicode 菱形图，根值为 `2` | 摘要 `ok=true`；完成顺序 `根🙂 → 左→枝 → 右→枝 → 汇合∑`；汇合最终值为 `4`，无诊断。 | 完整结果与全量预检相同，节点名和轨迹输入键精确保留 Unicode。 | 在当前 FIFO 与整数求和路径中，两种校验时机均未引入 Unicode 处理差异；选择失败检查时机与名称编码是两个独立问题。 | 只覆盖一个固定字符序列和一个小型图；不覆盖 Unicode 规范化、等价字符去重、非法 Unicode、编码转换或真实用户文本。 |

## 结论（仅限上述合成案例）

- 三个有效或边界案例中，两种策略的完整结果一致；差异只在含未声明 source 的无效菱形图中显现。
- 对该无效案例，可观察到的核心差异是**失败前是否允许可执行节点留下部分轨迹和值**，而不是诊断码或位置：两者都定位到 `edges[3].source`。
- 若实验约束要求“任何声明缺陷都不得留下部分输出”，本例的全量预检满足该约束；若需要失败前轨迹，本例的逐节点校验提供了它，同时引入部分结果处理责任。join 在两种策略中都没有以部分前驱汇合。这些只是两种可替换语义的证据，不选择或批准其中任何一种作为 Specry 产品策略。

## 限制

- 固定比较样本只有四个小型夹具，其中三个成功、一个失败；结论不能外推到多缺陷图、并发执行、循环、嵌套 subflow、取消、重试或真实项目分布。
- 本次没有采集耗时、吞吐或内存数据，也没有设置性能目标；“检查完整声明”与“嵌入节点处理”只是控制流程描述，不是性能优劣结论。
- 逐节点校验的部分结果不提供事务、回滚或副作用安全保证；无效边不参与就绪计数只是本实验为了形成可观察部分轨迹而采用的规则，不是通用图执行语义。
- 本比较不决定 fan-in 的 all-required、partial、quorum 或 best-effort 失败汇合策略；固定无效例中的 join 在执行前即停止。
- 报告中的 `ok=true` 是成功结果的摘要补充，预检失败的 `final_values=null` 表示原字段缺失；阅读时应与原始结果 schema 区分。

## 未验证假设

- “失败前的部分轨迹有助于诊断或恢复”尚未由真实使用场景验证；它也可能造成误用、重复副作用或额外的状态管理成本。
- “在任何节点执行前拒绝未声明边端点更适合产品”尚未验证；当前证据只说明它能避免这一个合成案例的部分输出。
- 两种策略沿用同一诊断码、路径和消息是为了隔离检查时机这一变量；未来产品是否应统一这些失败 schema 仍未决定。
- 用四个小型固定案例隔离成功、单点失败、空图和 Unicode 行为只是研究抽样假设，不代表真实项目拓扑、数据类型、工作负载分布或足够的验证覆盖率。
