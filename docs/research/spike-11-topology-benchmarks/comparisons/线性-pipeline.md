# 线性 pipeline：执行前全量预检与逐阶段检查

本比较仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API 或失败处理决策。两种策略使用**同一组固定合成输入**，只改变无来源输入的检查时机；阶段顺序、字符串拼接操作和诊断码保持不变。

## 比较契约

| 策略标识 | 实现与检查时机 | 失败结果语义 |
| --- | --- | --- |
| `preflight_all`（执行前全量预检） | 复用 `spikes/spike-11-topology-benchmarks/src/线性_pipeline.py` 的现有实现；在执行任何阶段前检查全部阶段声明的输入来源。 | 发现无来源输入后返回 `ok=false`、`error` 和 `diagnostics`，不返回 `final_state` 或 `trajectory`，没有阶段被执行。 |
| `check_per_stage`（逐阶段检查） | `spikes/spike-11-topology-benchmarks/src/线性_pipeline_comparison.py` 中的隔离实验实现；在每个阶段执行前，只根据当前实际状态检查该阶段输入。 | 在首个缺失输入处停止，保留此前已完成阶段的 `final_state` 和 `trajectory`；当前及后续阶段不执行。 |

比较报告由 `build_comparison()` 统一提取 `ok`、已执行阶段、最终状态和诊断位置。无效输入下，全量预检结果缺少 `final_state`，报告将该缺失字段规范化为 JSON `null`；这不表示执行器返回了一个值为 `None` 的状态。

## 同一组固定合成输入

| 顺序 | 本地命名夹具 | 固定输入与阶段 |
| --- | --- | --- |
| 1 | `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json` | `raw="x"`；A 读取 `raw`、写入 `a=xA`，B 写入 `b=xAB`，C 写入 `c=xABC`。 |
| 2 | `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json` | 与上一例使用相同 `raw`、阶段及后缀，唯一阶段差异是 B 的输入由 `a` 改为无来源的 `missing`，缺陷位置为 `stages[1].inputs[0]`。 |
| 3 | `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-empty.json` | `raw=""`；单阶段 A 读取空字符串、拼接后缀 `A`。 |
| 4 | `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-unicode.json` | `raw="你好🙂"`；单阶段 `拼接` 读取 `raw`、写入 `结果`，后缀为 `→世界`。 |

脚本按上表顺序加载四个夹具，并把每个夹具的相同 `raw` 和 `stages` 分别传给两种策略。没有使用随机数据、外部模型、付费 API 或公网服务。

## 本地重放

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/src/线性_pipeline_comparison.py
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令向标准输出打印确定性的 UTF-8 JSON；`cases` 顺序与固定输入表一致，每个案例同时包含 `preflight_all` 和 `check_per_stage` 的观察。第二条命令运行包括 `spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline_comparison.py` 在内的完整 Spike 测试套件。

**本次实际结果（2026-12-03）：** 比较命令成功退出并产生下表所列结果；单元测试共运行 **8 项**，结果为 **OK**。两次调用 `build_comparison()` 的完整报告相等也由测试断言。

## 观察结果与取舍

下表的“观察”均来自上述命令的实际输出，而不是性能推测或产品语义声明。

| 固定输入 | 观察：`preflight_all` | 观察：`check_per_stage` | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| 有效三阶段链，`raw="x"` | `ok=true`；执行顺序 `A → B → C`；最终状态含 `a=xA`、`b=xAB`、`c=xABC`；无诊断。 | 完整结果与全量预检相同，包括轨迹、连接顺序和最终状态。 | 本例中检查时机不改变成功结果。全量预检提供执行前检查；逐阶段实现把检查嵌入执行循环，但本实验没有测量哪种更快。 | 仅是一条三阶段字符串拼接链；不能据此推断运行时、内存、DAG 调度或真实工作负载表现。 |
| B 的输入为 `missing`，其余与有效链相同 | `ok=false`；已执行阶段为 `[]`；结果不含 `final_state` 和 `trajectory`；诊断为 `LINEAR_PIPELINE_MISSING_INPUT`，路径 `stages[1].inputs[0]`。 | `ok=false`；A 已执行并保留 `raw=x`、`a=xA`；B 产生相同诊断码和路径；C 未执行，状态中没有 `b` 或 `c`。 | 全量预检避免产生本例的部分输出，但在失败前检查完整声明。逐阶段检查能提供失败前的实际轨迹和部分状态，代价是调用方必须显式处理这些部分结果，且尚未执行到的后续声明不会提前检查。 | 只有一个位于 B 的缺陷和一条诊断；未比较多个缺陷的诊断覆盖率，也未验证副作用回滚、恢复、重试或部分输出的业务可用性。 |
| 空字符串边界，`raw=""` | `ok=true`；执行 A；轨迹保留 `inputs.raw=""`，最终 `a="A"`；无诊断。 | 完整结果与全量预检相同。 | 两种策略都把空字符串当作已存在输入；本例没有呈现检查时机方面的差异，因此不能用它支持任一失败策略。 | 单阶段成功案例无法暴露部分执行差异；没有测试 JSON `null`、缺失 `raw`、长度上限或空阶段数组。 |
| Unicode 边界，`raw="你好🙂"` | `ok=true`；执行 `拼接`；最终 `结果="你好🙂→世界"`；无诊断。 | 完整结果与全量预检相同，Unicode 字符精确保留。 | 在当前拼接路径中，两种检查策略均未引入 Unicode 处理差异；选择失败检查时机与是否保留这些字符是两个独立问题。 | 只覆盖一个固定字符序列；不覆盖 NFC/NFD、非法 Unicode、编码转换、不同显示环境或真实用户文本。 |

## 结论（仅限上述合成案例）

- 三个有效或边界案例中，两种策略的完整结果一致；差异只在无效三阶段案例中显现。
- 对无效案例，可观察到的核心差异是**失败前是否允许前序阶段执行并留下部分状态**，而不是最终诊断码或位置：两者都定位到 `stages[1].inputs[0]`。
- 若实验约束要求“任何声明缺陷都不得留下部分输出”，本例的全量预检满足该约束；若需要失败前轨迹，本例的逐阶段检查提供了它，同时引入部分状态处理责任。这只是两种可替换语义的证据，不选择或批准其中任何一种作为 Specry 产品策略。

## 限制

- 样本只有四个固定夹具，其中三个成功、一个失败；结论不能外推到多缺陷图、分支、并行、循环、嵌套 subflow、取消或重试。
- 本次没有采集耗时、吞吐或内存数据，也没有设置性能目标；“检查完整声明”与“嵌入执行循环”只是控制流程描述，不是性能优劣结论。
- 两种实现都只处理当前玩具契约中的字符串拼接和无来源输入；全量预检不意味着能预先发现运行中异常，逐阶段检查也不提供事务或回滚保证。
- 报告中的 `executed_stages` 来自轨迹名称；全量预检失败时没有轨迹字段，因此摘要显示空数组，`final_state` 的缺失显示为 `null`。阅读时应与原始结果 schema 区分。

## 未验证假设

- “失败前的部分轨迹有助于诊断或恢复”尚未由真实使用场景验证；它也可能造成误用、重复副作用或额外的状态管理成本。
- “在任何阶段执行前拒绝无来源输入更适合产品”尚未验证；当前证据只说明它能避免这一个合成案例的部分输出。
- 两种策略沿用同一诊断码、路径和消息是为了隔离检查时机这一变量；未来产品是否应统一这些失败 schema 仍未决定。
- 用四个小型固定案例隔离成功、单点失败、空字符串和 Unicode 行为只是研究抽样假设，不代表真实项目分布或足够的验证覆盖率。
