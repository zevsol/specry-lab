# Topic 03 边界组合：任务 3.13 观察记录

本文件只记录可替换的 Spike 06 Phase-0 原型在本地合成输入上的任务 3.13 实验。它不批准 Specry 生产 API、YAML 解析器选型、诊断 Schema、校验顺序、资源预算或长期架构。

## 实验对象与复现材料

- 生成器与组合入口：`spikes/spike-06-yaml-hardening/src/topic_03_boundary_combinations.py`。
- 固定夹具：`spikes/spike-06-yaml-hardening/fixtures/topic-03-boundary-combinations.json`。
- 回归测试：`spikes/spike-06-yaml-hardening/tests/test_topic_03_boundary_combinations.py`。
- 相邻行为来源：同 Spike 下 `src/多文档分隔符语义.py` 的文档边界检查、`src/alias_深度与展开上限.py` 的 alias 预算遍历、`src/重复_mapping_key_的拒绝与定位.py` 的重复 key 检查，以及 `src/topic_01_projection_references.py` 的类型、数据引用和投影实验函数。

夹具的 `defect_order` 固定为 `duplicate-key`、`alias-depth`、`missing-reference`、`wrong-type`。生成器遍历四个维度的全部 15 个非空二值组合，并附加一个含 9 个悬空数据节点引用的 `diagnostic-overflow` 变体，共 16 个无效变体。每项包含稳定 `id`、缺陷集合、逻辑 `source`、内嵌合成 YAML，以及精确的期望诊断字段。

组合入口使用显式实验常量：alias 深度上限 2、alias 展开上限 6、返回诊断上限 8。它按多文档边界、alias 预算、重复 mapping key、文档字段类型、数据节点引用的顺序短路；只有无诊断时才投影。诊断统一转换为当前实验的 `ComposedDiagnostic`，按 `(path, code, message, line, column)` 排序，`None` 坐标排在数值坐标之前，随后最多保留 8 条。后续缺陷可能被前序诊断掩盖，本任务不要求一次返回每个注入缺陷。

从仓库根目录可复现：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/topic_03_boundary_combinations.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-03-boundary-combinations.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

第一条命令重建同名本地夹具；第二条只验证外层 JSON 语法；第三条执行任务要求的完整 Spike 单元测试。所有输入均为仓库内合成数据，不访问网络、外部模型或付费 API。

## 观察结果（2026-12-03 实测）

- 修改前实际运行指定测试命令，结果为 `Ran 66 tests in 2.087s`、`OK`。加入本任务生成器、组合入口、夹具和三项测试后，实际运行同一生成命令及指定测试命令，结果为 `Ran 69 tests in 2.187s`、`OK`。耗时仅为本次环境输出，不是性能指标。
- 生成命令实际输出 `wrote spikes/spike-06-yaml-hardening/fixtures/topic-03-boundary-combinations.json: 16 invalid synthetic variants`；`python -m json.tool` 成功解析落盘夹具。专项 discovery 实际运行 3 项测试并通过，结果为 `Ran 3 tests in 0.080s`、`OK`。
- 测试比较了两次独立生成的稳定 JSON 与落盘夹具，并确认 15 个非空缺陷组合全部存在，另有一个诊断超限变体。
- 16 个无效变体均返回 `valid == False`、`projection is None`，且至少一项、至多八项诊断；每项连续执行两次所得 `ProjectionResult` 完全相等，并与夹具中的精确诊断码、路径、消息、来源和坐标一致。
- 四个单缺陷变体分别产生 `duplicate-mapping-key`、`alias-depth-exceeded`、`missing-reference`、`invalid-type`，因此四类拒绝路径均有直接实测，而不只是由组合变体间接覆盖。
- alias 链在深度 3 处产生一项 `alias-depth-exceeded`，路径为 `aliases.use`，位置为 `7:8`，消息为 `alias depth 3 exceeds limit 2`。
- `diagnostic-overflow` 注入 9 个悬空引用，返回 8 项诊断，路径为 `operations[0].input_ids[0]` 至 `operations[0].input_ids[7]`；第 9 项未返回。其他无效变体均只有一项诊断。
- 不属于无效矩阵的对照输入同时包含深度 2 alias 链、显式文档起始符和字面块标量内的 `---`/`...`；它被接受、产生投影且无诊断，连续两次结果相等。
- 既有多文档、alias、重复 key、投影和引用测试仍通过，未观察到这些固定用例的回归。

## 限制

- 证据仅来自小型、本地合成 YAML 和当前运行环境，不能外推到真实项目分布、其他 Python/PyYAML 版本、其他解析器、吞吐量、峰值内存或超大输入。
- 本任务中的“悬空引用”专指 operation 输入中的合成数据节点 ID 不存在于 `data_nodes`，不是未定义 YAML alias。未定义 anchor/alias、循环、分叉 DAG、重复 anchor 和复杂 alias 图未在本矩阵中验证。
- 重复 key 只有普通字符串 `operations[0].id`；错误类型只有 `operations[0].output_ids` 由 sequence 变为 string。其他 key 形式、字段形状和 YAML 类型未逐项验证。
- alias 实验只覆盖一条三级链和一个二级对照。深度上限 2 与展开上限 6 是本组合的显式输入，不构成生产阈值或资源消耗证明。
- 无效矩阵本身均为单文档；块标量分隔符只出现在一个有效对照中。本任务没有组合额外文档与四类缺陷，不能据此推断多文档错误与其他错误的完整交互或诊断优先级。
- 八条上限只限制组合入口返回的诊断数量，不限制多文档事件遍历、alias 遍历、重复 key 检查、文档构造或校验工作量；直接调用相邻入口也不必然具有相同上限。本任务不构成恶意或超限输入的资源安全证明。
- 超限结果没有额外的“已截断”诊断，因此调用方不能仅由本结果判断是否还有未返回错误。本任务只验证返回数量有限且稳定。
- 短路顺序使多数多缺陷组合只暴露一个前序缺陷。本实验不证明后续缺陷已消失，也不证明一次性完整诊断、错误恢复或部分投影可行。
- 稳定性断言是固定夹具比较和同一输入在当前进程内重复执行，不是跨进程哈希随机化、跨平台、跨版本或长期兼容性保证。

## 未验证假设

- alias 深度上限 2、展开上限 6、诊断上限 8，以及当前深度和展开计数定义都是可替换实验参数，不是已批准的 Specry 架构或 YAML 产品语义。
- 多文档边界 → alias → 重复 key → 类型 → 引用的短路优先级、诊断排序键、路径文本和消息措辞是否适合长期产品仍待独立决策。
- 本任务假设“每个组合被拒绝并返回有限稳定诊断”不要求同时报告全部注入缺陷；这一解释尚未形成生产级多错误报告契约。
- 截断而不附加摘要诊断是否足以支持真实修复流程尚未验证。
- 深度 2 与块标量标记对照被接受只说明当前合成投影未触发诊断，不代表该结构在其他系统语义下必然安全或有效。

## 未决项

1. 若未来需要完整诊断，应另行定义跨阶段收集、去重、排序、截断标记和工作量上限。
2. 额外文档与四类缺陷的混合矩阵、未定义 YAML alias、alias 图拓扑、资源预算及解析器兼容性需要独立实验。
3. 是否扩展重复 key 和错误类型矩阵，以及是否保留当前诊断字段、坐标缺失表示和短路行为，需要后续产品契约与兼容性证据。
