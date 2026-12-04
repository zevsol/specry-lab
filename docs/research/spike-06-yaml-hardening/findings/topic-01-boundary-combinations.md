# Topic 01 边界组合：任务 1.13 观察记录

本文件只记录可替换的 Spike 06 Phase-0 原型在本地合成输入上的任务 1.13 实验。它不批准 Specry 生产 API、YAML 解析器选型、诊断 Schema、校验顺序或长期架构。

## 实验对象与复现材料

- 生成器：`spikes/spike-06-yaml-hardening/src/topic_01_boundary_combinations.py`。
- 被测入口：`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py` 中的 `load_and_project()`。
- 固定夹具：`spikes/spike-06-yaml-hardening/fixtures/topic-01-boundary-combinations.json`。
- 回归测试：`spikes/spike-06-yaml-hardening/tests/test_topic_01_boundary_combinations.py`。

夹具的 `defect_order` 固定为 `duplicate-key`、`alias-depth`、`missing-reference`、`wrong-type`。生成器遍历四个维度的全部 15 个非空二值组合，并附加一个含 9 个悬空引用的 `diagnostic-overflow` 变体，共 16 个无效变体。每项包含稳定 `id`、缺陷集合、逻辑 `source`、内嵌合成 YAML，以及精确的期望诊断字段。实验常量为 alias 深度上限 2、返回诊断上限 8。

组合入口按以下顺序短路：alias 深度、重复 mapping key、文档字段类型、数据节点引用。此顺序意味着组合中的后续缺陷可能被前序诊断掩盖；本任务没有要求一次返回每个注入缺陷。诊断按 `(path, code, message, line, column)` 排序，`None` 坐标排在数值坐标之前，随后最多保留 8 条。

从仓库根目录可复现：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/topic_01_boundary_combinations.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-01-boundary-combinations.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

第一条命令重建同名本地夹具；第二条只验证外层 JSON 语法；第三条执行任务要求的完整 Spike 单元测试。所有输入均为仓库内合成数据，不访问网络、外部模型或付费 API。

## 观察结果（2026-12-03 实测）

- 修改前实际运行指定测试命令，结果为 `Ran 14 tests in 0.187s`、`OK`。
- 加入本任务原型、夹具和三项测试后，实际运行同一命令，结果为 `Ran 17 tests in 0.205s`、`OK`。耗时仅为本次环境输出，不是性能指标。
- 15 个非空缺陷组合及 `diagnostic-overflow` 均返回 `valid == False`、`projection is None`，且至少有一项诊断；每项连续执行两次所得 `ProjectionResult` 完全相等，并与夹具中的精确期望一致。
- 四个单缺陷变体分别产生 `duplicate-mapping-key`、`alias-depth-exceeded`、`missing-reference`、`invalid-type`，因此四类拒绝路径均有直接实测，而不只是由组合变体间接覆盖。
- alias 链在深度 3 处产生一项 `alias-depth-exceeded`，位置为别名事件 `7:8`。一个不属于无效变体矩阵的深度 2 对照输入被接受且无诊断。
- `diagnostic-overflow` 注入 9 个悬空引用，返回 8 项诊断，路径为 `operations[0].input_ids[0]` 至 `operations[0].input_ids[7]`；第 9 项被上限截断。其他变体均只有一项诊断。
- 既有重复 key、投影和引用测试仍通过，未观察到这些固定用例的回归。

## 限制

- 证据仅来自小型、单文档、本地合成 YAML 和当前运行环境，不能外推到真实项目分布、其他 PyYAML 版本、其他解析器、吞吐量、峰值内存或超大输入。
- 无效矩阵中的重复 key 只有普通字符串 `operations[0].id`；错误类型只有 `operations[0].output_ids` 由 sequence 变为 string；悬空引用只有 operation 输入中的合成数据节点 ID。其他 key 形式、字段形状和 YAML 类型未在该矩阵中逐项验证。
- alias 实验只覆盖一条三级链、一个二级对照以及实现中的循环防护，没有系统验证分叉 DAG、重复 anchor 名、未定义 YAML alias、跨文档行为或复杂 alias 图的资源消耗。
- 诊断上限只在 `load_and_project()` 的组合结果处执行；直接调用既有 `load_document()` 仍可能返回其检测到的全部重复 key 诊断。上限也不代表扫描、构造或校验工作量具有同等上限。
- 超限结果没有额外的“已截断”诊断，因此调用方不能仅由本结果判断是否还有未返回错误；本任务只验证返回数量有限且稳定。
- 短路顺序使多数多缺陷组合只暴露一个前序缺陷。本实验不证明后续缺陷已消失，也不证明一次性完整诊断、错误恢复或部分投影可行。
- 稳定性断言是同一输入在当前进程内重复执行及固定夹具比较，不是跨进程哈希随机化、跨平台、跨版本或长期兼容性保证。

## 未验证假设

- alias 深度上限 2、诊断上限 8，以及“沿 anchor 内嵌 alias 链计深”的定义都是本任务的可替换实验参数，不是已批准的 Specry 架构或 YAML 产品语义。
- alias → 重复 key → 类型 → 引用的短路优先级、诊断排序键、路径文本和消息措辞是否适合长期产品仍待独立决策。
- 本任务假设“每个组合被拒绝并返回有限稳定诊断”不要求同时报告全部注入缺陷；这一解释尚未形成生产级多错误报告契约。
- 截断而不附加摘要诊断是否足以支持真实修复流程尚未验证。
- 深度 2 对照被接受只说明当前合成投影未触发诊断，不代表该 alias 结构在其他系统语义下必然安全或有效。

## 未决项

1. 若未来需要完整诊断，应另行定义跨阶段收集、去重、排序、截断标记和工作量上限。
2. alias 深度的长期语义、循环与分叉图策略、资源预算及解析器兼容性需要独立实验。
3. 错误类型矩阵是否需要覆盖每个文档字段、显式 YAML 标签、非字符串 ID 和缺失字段，尚未由本任务决定。
4. 是否保留当前诊断字段、坐标缺失表示和短路行为，需要后续产品契约与兼容性证据。
