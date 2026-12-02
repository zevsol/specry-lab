# Blackboard 边界情形与 Pipeline 失败对照（toy 实验笔记）

> 本文是 `spikes/topology-lab/` toy prototype 的一条实验笔记，只记录可复核的本地
> 观察，**不构成** Specry 的架构决定。动作名称、订阅关系与失败注入均为**可替换
> 假设**。可复核方式：`python -m unittest discover -s spikes/topology-lab/tests -p "test_blackboard_edges.py" -v`。

## 问题 / 假设

Blackboard 拓扑用「共享状态 + 事件订阅」驱动消费，缺少 Pipeline 那样的固定连接
顺序。我们想验证三类边界情形下它是否终止、确定且可观察，并与 Pipeline 的失败
表现作对照：

1. **重复事件**：同一键被多次写入，或同一事件名被重复触发。
2. **无人订阅**：发射的事件没有任何订阅者，或某个状态项没有下游消费者。
3. **循环触发**：订阅者之间（或自身）形成事件环。

同时把「动作失败」这一情形放进两种拓扑，观察失败如何传播。

## 实验输入

- 共用基线来自 `spikes/topology-lab/fixtures.py`（版本 `fixture-2026.12.02`）。
- 边界测试用 `blackboard.Blackboard()` 构造最小订阅图，注入 Mock 订阅者函数；
  失败注入用 `_raising_fn()` 抛出 `RuntimeError`。
- 对照测试用 `pipeline.Pipeline()` 构造 3 个顺序阶段，中间阶段抛异常，第 3 阶段
  用 `unittest.mock.Mock` 探测是否被调用。

## 机制要点（实现层面）

`blackboard.py` 用 `_fired` 集合实现「一次性守卫」：每个订阅者在一次 `run` 中
至多消费一次。事件日志 `event_log` 仍保留每次 `emit`，因此重复触发可观察；而
消费轨迹 `trajectory` 只含真正执行过的订阅者。订阅者抛异常被 `_fire` 捕获，写入
共享状态 `error` 并记入新增的 `failures` 片段，不再让异常穿透整个运行。

## 每种边界观察

### 重复事件

- 同一键连续 `write` 两次：订阅者只执行一次（`calls == [1]`），`event_log` 中该
  事件名出现两次。即「重复事件只重复记录、不重复消费」。
- 订阅者产出键被再次外部写入，也不会回头重新触发该订阅者（`_re_emitted_event_...`
  用例）。这暴露了 fire-once 语义的一个代价：若真实业务期望「值一变就重算」，
  当前 toy 实现不会重算。

### 无人订阅

- `emit("ghost")`：事件进入 `event_log`，`trajectory` 为空，运行 `ok`，不崩溃。
- `write("orphan", 42)`：状态项保留在 `final_state`，但没有任何订阅者消费它，
  属于「滞留状态项」，与 spec 中「产生无人消费的状态项」场景对应。当前实现
  不告警，只是静默滞留。

### 循环触发

- 双向环 `ping ↔ pong`：双方各消费一次后终止，`event_log == ("x", "y", "x")`，
  轨迹长度为 2，无死循环。
- 自环 `inc`（订阅并产出同一个 `n`）：只自增一次，`event_log` 中 `n` 出现两次
  （初始 + 自触发一次）。
- 相同订阅图重复构造、重复运行，`as_dict()` 完全一致——循环由守卫确定终止。

## 与 Pipeline 失败表现的对照

| 维度 | Pipeline（顺序短路） | Blackboard（事件隔离） |
| --- | --- | --- |
| 失败传播 | 抛异常的阶段写 `error` 并 `break`，其后阶段**绝不运行** | 失败订阅者写 `error` 并记入 `failures`，其余订阅者**仍可运行** |
| 轨迹形状 | 失败轨迹是 happy path 的**前缀**（`("s1",)`） | 失败者不进入 `trajectory`，独立同级订阅者照常进入 |
| 下游抑制机制 | 显式短路：连接顺序决定谁被跳过 | 隐式依赖：下游依赖的键未产出，`_inputs_ready` 恒为假而不触发 |
| 可观察性 | `error` + 前缀轨迹即可定位失败点 | `error` + `failures` + 轨迹共同定位，但需结合订阅图才能解释「谁没跑」 |

可复核用例 `PipelineBlackboardFailureComparisonTests` 直接固化了这组差异：

- 同一注入失败下，Pipeline 的 `s3`（`unittest.mock.Mock`）`assert_not_called`；
  Blackboard 的独立订阅者 `sibling` 却照常产出 `d == 1`。
- 两种拓扑都把 `error` 写进 `final_state`，都给出可读失败信息（含注入消息）。

## 盲区

- fire-once 守卫是 toy 级简化：它把「重复事件不重复消费」和「循环必须终止」绑
  在同一机制上，无法表达「同一事件因值变化而需要重算」的真实反应式语义。
- 未实现事件队列、优先级、并发或回退；`_fired` 以订阅者**名称**为键，同名订阅者
  会被去重，这一限制尚未测。
- 失败后的「继续运行」是当前实现选择，未验证它在更大订阅图中的可预期性；也没有
  与真实事件总线（如 Pub/Sub 的至少一次/至多一次投递）比较。

## 暂定结论

在 toy 级别，Blackboard 的 `_fired` 一次性守卫足以让重复事件、无人订阅和循环触发
**确定终止且可观察**，代价是把「重复即重算」排除在语义之外。与 Pipeline 的失败
对照显示：Pipeline 用显式顺序短路抑制下游，Blackboard 用「缺失输入不触发」的隐式
依赖抑制下游，同时允许同级独立订阅者继续——后者隔离性更强，但定位「谁没跑」需要
回到订阅图推断，可观察性成本更高。这些结论仅描述 toy 样例的相对手感，不构成对
生产事件架构的取舍建议。
