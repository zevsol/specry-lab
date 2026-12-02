# Composable Skills 边界情形与配置/选择成本（toy 实验笔记）

> 本文是 `spikes/topology-lab/` toy prototype 的一条实验笔记，只记录可复核的本地
> 观察，**不构成** Specry 的架构决定。动作名称、选择规则与组合方式均为**可替换
> 假设**。可复核方式：`python -m unittest discover -s spikes/topology-lab/tests -p "test_skills_edges.py" -v`。

## 问题 / 假设

Pipeline 的失败边界是「顺序短路」，Blackboard 的失败边界是「缺失输入不触发 +
同级隔离」。Composable Skills 把「选择」与「组合」显式化为两步，因此它的边界
失败出现得更早、也更结构化。本笔记验证三类边界情形，并量化每种情形的配置/选择
成本：

1. **动作缺失**：引用一个不在目录中的动作，会怎样失败？
2. **组合顺序不兼容**：选中动作的输入/输出依赖无法被满足（含环），会怎样失败？
3. **可替换动作**：按名替换一个动作的实现或契约，其余部分是否不受影响？

同时用 `CompositionCost` 把「目录规模 + 依赖边」（配置成本）与「选中数 + 跳过数」
（选择成本）分开记录，使无法产生结果的缺失/不兼容场景也能被对照。

## 实验输入

- 共用基线来自 `spikes/topology-lab/fixtures.py`（版本 `fixture-2026.12.02`）。
- 默认目录含 5 个动作：`parse_code, classify_fragment, summarize_fragment,
  suggest_tests, validate_input`；成功分支选前 4 个、跳过 `validate_input`，失败
  分支选 `parse_code, classify_fragment, validate_input`、跳过摘要与建议。
- 边界测试用 `skills.Composer(...)` 构造最小目录，注入 Mock 动作函数；可替换
  动作用 `Composer.replace_skill` 交换同名实现或契约。

## 机制要点（实现层面）

- 新增 `skills.UnknownSkillError`（`KeyError` 子类），把「引用不存在动作」的
  **配置缺失**与「依赖无法满足」的 **顺序不兼容**（`ValueError`）区分开。
- 新增 `Composer.composition_cost(selected)`：不执行、不排序，只按选中集与目录
  计算 `catalog_size / selected_count / skipped_count / dependency_edges`。它与
  `order`/`run` 解耦，因此缺失或成环的场景也能量化成本；`_execute` 会把它写入
  结果 `SkillsResult.cost`，供正常运行对照。

## 每种边界观察

### 动作缺失

- `order(("parse_code", "ghost"))` 抛 `UnknownSkillError`，消息含缺失名与「未在
  目录中」，且是 `KeyError` 子类（可被既有 `KeyError` 捕获）。
- `run_selected(raw, ("parse_code", "ghost"))` 同样抛 `UnknownSkillError`：显式
  指定动作集绕过了需求推导，缺失动作不会被静默吞掉。
- `select` 则相反：目录缺动作时「理想集 ∩ 目录」静默求交，缺失的理想动作被跳过
  而不报错。这是**选择阶段**的既有语义（需求驱动的子集），与**组合阶段**的显式
  缺失报错形成对照——同一类缺失在两步里表现不同。

### 组合顺序不兼容

- `order(("suggest_tests",))` 抛 `ValueError("无法满足依赖，无法排序：suggest_tests")`：
  `suggest_tests` 需要 `summary` 与 `fragment_kind`，但没有任何选中动作产出它们。
- 两个互相依赖的动作（`a` 需 `b`、`b` 需 `a`）构成环，同样抛 `ValueError`，贪心
  拓扑排序在环上必然卡死并终止，不会死循环。
- `run_selected(raw, ("suggest_tests",))` 会向上传播该 `ValueError`，不产生残缺结果。

### 可替换动作

- `replace_skill("summarize_fragment", ...)` 只换实现、保留同名与输入/输出契约：
  运行后 `summary` 变为替换值，而 `tests`、`fragment_kind`、轨迹顺序与 `cost`
  全部不变——替换是**局部**的，结构（目录/顺序/成本）不受影响。
- 替换保留目录位置（`catalog` 顺序不变）；替换不存在的名字抛 `KeyError`。
- 若替换改坏契约（例如把 `suggest_tests` 的输入改成无人产出的 `missing_key`），
  原本可排序的组合会变成 `ValueError`——可替换性是「契约兼容」前提下才成立的。

## 配置/选择成本对照

`CompositionCost(catalog_size, selected_count, skipped_count, dependency_edges)`，
其中 `catalog_size + dependency_edges` 代表配置成本，`selected_count + skipped_count`
代表选择成本。以下数字均被 `CompositionCostTests` 固化：

| 场景 | catalog_size | selected | skipped | dependency_edges |
| --- | ---: | ---: | ---: | ---: |
| 默认目录 · 成功分支 | 5 | 4 | 1 | 6 |
| 默认目录 · 失败分支 | 5 | 3 | 2 | 4 |
| 缩减目录（仅 2 个动作）· 成功分支 | 2 | 2 | 0 | 2 |
| 动作缺失 `("parse_code", "ghost")` | 5 | 2 | 4 | 1 |
| 顺序不兼容 `("suggest_tests",)` | 5 | 1 | 4 | 2 |

观察到的成本语义：

- 成功分支比失败分支多 2 条依赖边（`summarize_fragment` 的 `normalized+fragment_kind`
  与 `suggest_tests` 的 `summary+fragment_kind`），这是「摘要与建议」链路额外的配置成本。
- 缩减目录把 `catalog_size` 从 5 降到 2、`dependency_edges` 从 6 降到 2：配置成本随
  动作数量线性下降，但**功能也随之收缩**（不再产出摘要与建议）。
- 缺失动作时 `dependency_edges` 只累计真实存在动作的输入（`ghost` 的依赖无法声明，
  不计入），`selected_count` 仍按请求计数——因此 `selected_count` 可大于「真实可用
  动作数」，是过度选择的一个可观察信号。
- 顺序不兼容时成本仍可测量：`selected_count=1, skipped=4` 说明选择极窄，但依赖边
  无法闭合，组合失败。

## 盲区

- `selected_count` 按调用方请求计数而非按「真实存在动作」计数，缺失动作会让
  `selected_count` 与 `catalog_size` 的关系失真；这只用于观测，未定义纠正语义。
- 未验证同名动作去重：`order` 对重复名字会重复处理同一动作，`_execute` 的 `by_name`
  也会被后写覆盖，这一限制尚未测。
- 成本模型是 toy 级计数，只算「声明了多少动作与依赖边」，不算执行次数、失败重试
  或选择冲突消解的真实代价；不能外推为生产复杂度指标。
- 与 Pipeline/Blackboard 的失败对照在本文件之外（见 `test_skills.py` 的
  `CrossTopologyComparisonTests`），本文件只聚焦 Composable Skills 自身边界。

## 暂定结论

在 toy 级别，Composable Skills 把边界失败显式化为两类：引用不存在动作的
**配置缺失**（`UnknownSkillError`）与依赖无法满足的**顺序不兼容**（`ValueError`），
二者可分别定位、且都确定终止。可替换动作在「契约兼容」前提下是局部的——只换实现
不改变目录、顺序与成本；一旦改坏契约，失败会转移到组合阶段。`CompositionCost`
让这三类情形的配置/选择成本都能被量化对照：缺失与不兼容虽不产生结果，但成本仍可
测量。这些结论仅描述 toy 样例的相对手感，不构成对生产能力目录或规划架构的取舍建议。
