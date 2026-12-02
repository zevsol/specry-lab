# Composable Skills 拓扑与三拓扑可比性（toy 实验笔记）

> 本文是 `spikes/topology-lab/` toy prototype 的一条实验笔记，只记录可复核的本地
> 观察，**不构成** Specry 的架构决定。动作名称、选择规则与组合方式均为**可替换
> 假设**。可复核方式：`python -m unittest discover -s spikes/topology-lab/tests -p "test_skills.py" -v`。

## 问题 / 假设

Pipeline 用固定连接顺序驱动动作，Blackboard 用共享状态 + 事件订阅驱动消费。我们
想验证第三种拓扑——Composable Skills——是否能用「按需求显式选择 + 按依赖组合」达成
与前两种拓扑**可比**的最终语义状态，同时保留「选择」这一独立机制的可观察性。

具体要回答三个问题：

1. **选择**：能否依据合成需求（验收标准）与输入分支，显式挑出该跑的动作并跳过不
   需要的动作，而不是像 Pipeline 那样固定全跑？
2. **组合**：选中的动作能否仅凭输入/输出键依赖排成确定顺序，而不是硬编码连接顺序？
3. **可比性**：最终语义状态能否与 Pipeline / Blackboard 逐项对照（成功分支逐键相等，
   失败分支按语义核心对齐）？

## 实验输入

- 共用基线来自 `spikes/topology-lab/fixtures.py`（版本 `fixture-2026.12.02`）。
- 需求 `REQ-001` 的验收标准被归纳为两类需要：函数/类分支需要摘要与测试建议；
  空输入/未知片段分支需要可读失败结果、且**不产出建议**。
- 成功样本 `function` / `class`，失败样本 `empty` / `unknown` 与 `fixtures` 一致。

## 机制要点（实现层面）

`skills.py` 把 Pipeline 的「连接」与 Blackboard 的「订阅」替换为两个显式步骤：

- `Composer.select(raw)` 先按分支归类（`function`/`class`/`unknown`），再映射到
  理想动作集：成功分支选 `parse_code, classify_fragment, summarize_fragment,
  suggest_tests` 并跳过 `validate_input`；失败分支选 `parse_code, classify_fragment,
  validate_input` 并跳过 `summarize_fragment, suggest_tests`。理想集与可用目录求交，
  保证「选择」只发生在真实存在的能力上，并把选中/跳过/逐条理由记入 `Selection`。
- `Composer.order(selected)` 以 `raw` 为唯一初始就绪键，反复挑选「输入已全部就绪」
  的动作并把其产出键标记为就绪，得到依赖推导的确定顺序。
- `Composer.run` 串联选择与组合并在全新状态上执行；`run_selected` 允许显式指定动作集，
  用于自定义组合与失败注入。

## 每种观察

### 选择（成功分支跳过失败校验）

- `function`/`class` 输入：`selected == (parse_code, classify_fragment, summarize_fragment,
  suggest_tests)`，`skipped == (validate_input,)`。成功分支不需要失败校验，故显式跳过。
- 理由 `rationale` 覆盖目录内每个动作且确定，如 `validate_input → 成功分支无需失败校验`。

### 选择（失败分支跳过摘要与建议）

- `empty`/`unknown` 输入：`selected` 含 `validate_input`，`skipped` 含 `summarize_fragment`
  与 `suggest_tests`。这贴合验收标准「未知片段按失败分支处理且不产出建议」。
- 后果：失败分支的 `final_state` **不含** `summary` 与 `tests` 键，而 Pipeline/Blackboard
  因固定全跑，会产出 `summary="unknown 片段，共 N 字符"` 与 `tests=[]`。这是三拓扑在失败
  分支上唯一可见的最终状态形状差异（见下面对照表）。

### 组合（依赖推导顺序）

- 成功分支执行顺序 `parse_code → classify_fragment → summarize_fragment → suggest_tests`
  完全由输入/输出依赖推导；`validate_input` 的依赖被显式化为 `(raw, fragment_kind)`，
  与 Blackboard 的额外订阅对齐。
- 对「输入无法全部就绪」的选中集合，`order` 抛 `ValueError`，保证不会静默产出残缺轨迹。

### 失败注入

- 动作抛异常被 `_execute` 捕获并记入 `failures`，写入 `error`，不让异常穿透。
- 依赖失败者产出的下游动作被跳过（缺失输入不执行），同级独立动作继续运行——与
  Blackboard 的「缺失输入不触发 + 同级隔离」语义一致，而与 Pipeline 的「顺序短路」不同。

## 与 Pipeline / Blackboard 的对照

| 维度 | Pipeline | Blackboard | Composable Skills |
| --- | --- | --- | --- |
| 组合机制 | 固定连接顺序 | 事件订阅触发 | 显式选择 + 依赖排序 |
| 失败分支最终状态 | `{…, summary, tests=[]}` | `{…, summary, tests=[]}` | `{…}`（无 `summary`/`tests`） |
| 失败传播 | 顺序短路，下游绝不运行 | 失败者隔离，同级继续 | 失败者隔离，依赖其产出者跳过，同级继续 |
| 「谁没跑」的解释成本 | 轨迹即前缀，直接可读 | 需结合订阅图推断 | 需结合 `selected`/`skipped`/`rationale` 解释 |
| 状态形状一致性 | 全分支固定 | 全分支固定 | 成功分支逐键相等，失败分支按语义核心对齐 |

可复核用例 `CrossTopologyComparisonTests` 固化如下结论：

- 成功分支：三拓扑 `final_state` **逐键相等**（`{raw, normalized, fragment_kind,
  summary, tests}`），`ok` 均为真。
- 失败分支：三拓扑在共享语义核心 `{raw, normalized, fragment_kind}` 逐键相等，
  `ok` 均为假、`error` 字符串完全一致；Skills 因显式选择不产出 `tests` 键，而
  Pipeline/Blackboard 以 `tests=[]` 表达同一「不产出建议」语义。

## 盲区

- 选择规则是 toy 级硬编码：需求到动作集的映射写死在 `select` 里，未实现从自然语言
  验收标准到能力需求的真实推导；「按需求选择」在此只演示了分支驱动的开关，而非通用规划器。
- 失败分支的最终状态形状与另两拓扑不同，跨拓扑对比必须按语义核心对齐，无法直接对
  `final_state` 做字节级三向相等；这是显式选择的代价，也提醒最终报告不能只比字典。
- 未实现选择冲突消解、成本最小化或并行；`order` 是贪心拓扑排序，遇到多可行顺序时
  固定取目录顺序，未验证替代顺序的优劣。
- 与 Pipeline/Blackboard 一样，未验证同名动作去重、真实并发与重试。

## 暂定结论

在 toy 级别，Composable Skills 用「分支驱动的显式选择 + 依赖排序」达成了与另两种
拓扑**可比**的最终语义状态：成功分支逐键相等，失败分支按语义核心对齐、错误信息一致。
其相对代价是失败分支不再产出空的 `summary`/`tests`，因此三拓扑无法对失败输入做
字节级 `final_state` 相等——这是「选择」机制刻意保留的独立行为，需要在最终报告里
作为一条观察而非缺陷记录。选择规则本身仍是硬编码假设，不构成对生产能力目录或规划
架构的取舍建议。
