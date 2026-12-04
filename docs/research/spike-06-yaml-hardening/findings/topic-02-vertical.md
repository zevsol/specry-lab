# Topic 02 本地纵向场景：任务 2.17

本记录只描述可替换的 Spike 06 Phase-0 原型，不批准 Specry 生产 API、阶段划分、诊断 Schema、资源预算或长期架构。

## 复现材料

- 单一合成输入：`spikes/spike-06-yaml-hardening/fixtures/topic-02-vertical.json`，只含逻辑 `source`、内嵌 `yaml` 和显式 `limits`，不预存阶段输出。
- 加载入口：`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py` 中的 `load_document()`。
- 校验与投影入口：`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py` 中已有的 `validate_document()` 和 `project_document()`；本任务没有新增或修改原型源代码。
- 纵向测试：`spikes/spike-06-yaml-hardening/tests/test_topic_02_vertical.py`。

测试中的 `run_vertical()` 从同一份夹具依次生成 alias 预算加载结果、文档类型及数据引用校验结果、数据流投影。有效输入才进入下一阶段；加载或校验失败时，后续阶段明确记为 `null`。测试对完整成功路径字典逐项断言，独立执行两次后比较全部输出及其稳定 JSON 序列化，并检查既有 `topic_02_boundary_combinations.load_and_project()` 对同一 YAML 返回相同投影。

夹具包含两个 data node、两个 operation 和三个 scalar alias。每个 alias 的深度均为 1，全文档展开总数为 3，恰好达到夹具给定的 `max_alias_depth = 1` 与 `max_alias_expansions = 3`。

从仓库根目录复现：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-02-vertical.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

所有输入均为本地合成数据，不访问外部模型、付费 API 或公网服务。

## 观察结果（2026-12-03 实测）

- 新增夹具经 `python -m json.tool` 实际解析成功，命令退出码为 0。
- 单独运行新增测试得到 `Ran 1 test in 0.004s`、`OK`；耗时只是本次环境输出，不是性能指标。
- 加载阶段保留两个 data node 和两个 operation，三个 alias 均构造为其字符串值；加载诊断为 `[]`，文档字段类型及全部输入/输出引用校验诊断也为 `[]`。
- 同一输入生成的投影包含按 ID 排序的四个节点和三条边。operation 的声明顺序与 data node 的声明顺序均被确定性投影规范化；两次完整阶段输出相等，排序后的 JSON 文本也相等。
- 既有组合入口对同一 YAML 返回 `valid=true`、空诊断和相同投影。组合入口使用自身固定的 alias 上限，本断言只比较这个同时处于两套预算内的成功案例，不证明不同上限配置等价。
- 在新增纵向测试后实际运行完整指定命令，输出 `Ran 52 tests in 1.119s`、`OK`。耗时只是本次环境输出，不是性能指标。

## 限制

- 新增纵向证据只覆盖一个小型、有效、单文档、无环且 anchor 已定义的合成输入，不证明加载或校验失败后的纵向恢复、诊断排序或部分投影行为；这些路径仍由既有回归测试分别覆盖。
- 三次展开都是深度为 1 的 scalar alias，不覆盖嵌套 alias 链、容器展开、DAG 共享、Unicode anchor 或超限输入。
- 稳定性检查是当前进程内对同一夹具的两次执行，不是跨进程、跨平台、Python/PyYAML 多版本或长期序列化兼容性保证。
- 直接三阶段场景复用 alias 加载器及共享校验/投影函数，没有加入重复 mapping key 的独立加载检查；既有组合入口仍保留该检查。本夹具不含重复 key，因此本实验不验证重复 key 与三阶段场景的交互。
- `project_document()` 只适用于已通过校验的文档；测试按此前提调用，没有验证它对任意无效文档的防御行为。
- 单个成功案例不能证明真实项目分布、性能、资源上限或生产架构适用性。

## 未验证假设

- 将 alias 预算处理归为“加载”、将类型与数据引用检查归为“校验”、将排序后的数据流构造归为“投影”只是本 Spike 的实验性边界，是否适合长期产品仍待独立决策。
- 假设完整字典相等与稳定 JSON 文本足以支持本任务的本地可重复性检查；跨环境可重复性尚未验证。
- 假设深度 1、展开 3 的显式预算适合作为本例的确定性输入，不表示它们是建议的生产默认值或已验证的资源安全阈值。
- 测试辅助函数、夹具字段和既有组合入口的形状都不是已批准的 Specry API，未来可随本 Spike 整体替换或删除。
