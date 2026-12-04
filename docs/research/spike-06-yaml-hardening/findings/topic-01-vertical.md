# Topic 01 本地纵向场景：任务 1.17

本记录只描述可替换的 Spike 06 Phase-0 原型，不批准 Specry 生产 API、阶段划分、诊断 Schema 或长期架构。

## 复现材料

- 单一合成输入：`spikes/spike-06-yaml-hardening/fixtures/topic-01-vertical.json`，只含逻辑 `source` 和内嵌 `yaml`，不预存阶段输出。
- 加载入口：`spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py` 中的 `load_document()`。
- 校验与投影入口：`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py` 中的 `validate_document()` 和 `project_document()`；二者由既有 `load_and_project()` 中的同一段逻辑提取，组合入口仍调用它们。
- 纵向测试：`spikes/spike-06-yaml-hardening/tests/test_topic_01_vertical.py`。

测试中的 `run_vertical()` 从同一份夹具依次生成加载文档与诊断、文档类型及数据引用校验结果、数据流投影。有效输入才进入下一阶段；任一阶段输出都保留在观察字典中。测试对完整字典逐项断言，独立执行两次后比较全部输出及其稳定 JSON 序列化，并检查既有 `load_and_project()` 的投影与纵向结果一致。

从仓库根目录复现：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-01-vertical.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

所有输入均为本地合成数据，不访问外部模型、付费 API 或公网服务。

## 观察结果（2026-12-03 实测）

- 新增夹具经 `python -m json.tool` 实际解析成功，命令退出码为 0。
- 纵向场景加载出两个 operation、两个 data node 和一个额外 `metadata` mapping；加载诊断为 `[]`，文档字段类型及全部输入/输出引用校验诊断也为 `[]`。
- 同一输入生成的投影包含按 ID 排序的四个节点和三条边；operation 的声明顺序与 data node 的声明顺序均被确定性投影规范化。测试内两次完整阶段输出相等，排序后的 JSON 文本也相等。
- 既有组合入口对同一输入返回 `valid=true`、空诊断和相同投影。完整指定命令实际输出 `Ran 26 tests in 0.521s`、`OK`；耗时只是本次环境输出，不是性能指标。

## 限制

- 新增纵向证据只覆盖一个小型、有效、单文档合成输入，不证明无效输入在三阶段纵向场景中的恢复或部分投影行为；既有无效路径仍由其原有回归测试分别覆盖。
- 稳定性检查是当前进程内对同一夹具的两次执行，不是跨进程、跨平台、Python/PyYAML 多版本或长期序列化兼容性保证。
- 直接三阶段场景复用 `load_document()`，没有为 alias 深度新增独立阶段；既有组合入口的 alias 预检仍保留。本夹具不含 alias，因此本实验不验证 alias 与三阶段场景的交互。
- `project_document()` 只适用于已通过校验的文档；测试按此前提调用，没有验证它对任意无效文档的防御行为。
- 函数提取和单个成功案例不能证明真实项目分布、性能、资源上限或生产架构适用性。

## 未验证假设

- 将类型与数据引用检查归为“校验”、将排序后的数据流构造归为“投影”只是本 Spike 的实验性边界，是否适合长期产品仍待独立决策。
- 假设完整字典相等与稳定 JSON 文本足以支持本任务的本地可重复性检查；跨环境可重复性尚未验证。
- 假设额外保留未知 `metadata` 字段符合当前实验输入语义；长期 Schema 是否允许或保留未知字段尚未决定。
- 公开实验辅助函数的形状不是已批准的 Specry API，未来可随本 Spike 整体替换或删除。
