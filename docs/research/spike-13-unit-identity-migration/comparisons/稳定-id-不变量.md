# 稳定 ID 不变量：两种诊断处理策略比较

> 范围：Specry Phase-0、可替换的 Spike-13 探索证据，不是已批准的 Specry 架构、诊断规范或生产 API。本文只比较同一组合成验证输入的错误处理方式，不比较 ID、路径或 alias 身份模型，也不决定真实迁移策略。

## 比较契约与固定输入

共同验证规则来自 `spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py`：`id_length` 必须位于 1–64，`before_id` 和 `after_id` 必须非空且相等。比较实现位于 `spikes/spike-13-unit-identity-migration/src/稳定_id_比较.py:17-67`，两个策略共享同一个诊断检测生成器及完全相同的错误码、位置和消息。

| 策略 | 本实验中的确定性行为 | 有意控制的差异 |
| --- | --- | --- |
| `fail_fast`：遇错即停 | 按 `id_length` → `before_id` 空值 → `after_id` 空值 → ID 不一致的检测顺序，取得第一个诊断即停止；无诊断才接受。 | 只暴露首个诊断，结果受上述检测优先级影响。 |
| `collect_all`：收集全部后稳定排序 | 检测全部已知规则，再按 `(location, code, message)` 字典序排序；无诊断才接受。 | 暴露全部已检测诊断，展示顺序不依赖检测顺序。 |

固定输入位于 `spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json`。五例被同一个 `compare` 调用分别传给两个策略；没有为任一策略替换、补全或过滤输入。下表的观察来自实际命令输出，不是预设架构结论。

## 输入、观察、取舍和结论限制

| 固定输入 `(id_length, before_id, after_id)` | 观察：两个策略的实际结果 | 取舍 | 结论限制 |
| --- | --- | --- | --- |
| `valid`：`(12, "search", "search")` | 两者均 `accepted=true`，诊断均为空。 | 有效输入上输出无差别，聚合没有额外诊断收益，遇错即停也没有可观察优势。 | 仅证明三条局部规则均未触发；不证明完整 schema、真实 unit 或身份迁移有效。 |
| `single-mismatch`：`(12, "search", "lookup")` | 两者均拒绝，且都只返回 `STABLE_ID_MISMATCH@snapshots.after.id`。 | 单错误时两者结果相同，不能据此主张一种策略更完整或更快。 | 只覆盖 `search` → `lookup` 一个合成不一致例，不定义真实 ID 改变时应拒绝还是迁移。 |
| `empty-before-and-mismatch`：`(12, "", "lookup")` | 遇错即停只返回 `STABLE_ID_EMPTY@snapshots.before.id`；聚合返回两个诊断，排序为 `STABLE_ID_MISMATCH@snapshots.after.id` → `STABLE_ID_EMPTY@snapshots.before.id`。 | 前者输出和控制流较短，但隐藏第二处问题；后者便于一次审阅多个字段，却也会报告可能由空值引发的派生不一致。 | 两个诊断不等于两个已证实的独立根因；本实验没有根因归因或修复流程。 |
| `empty-both`：`(12, "", "")` | 遇错即停只返回 `STABLE_ID_EMPTY@snapshots.before.id`；聚合返回两个空值诊断，排序为 `snapshots.after.id` → `snapshots.before.id`，且不产生 ID 不一致诊断。 | 前者只指出首个位置；后者同时指出两个输入位置，但输出更多。稳定排序使聚合结果可精确断言。 | 仅覆盖空字符串，不覆盖 JSON `null`、缺失字段、非字符串或其他空白字符。 |
| `length-and-id-defects`：`(65, "", "lookup")` | 遇错即停只返回 `STABLE_ID_LENGTH_OUT_OF_RANGE@id_length`；聚合返回三个诊断，排序为长度越界 → `STABLE_ID_MISMATCH@snapshots.after.id` → `STABLE_ID_EMPTY@snapshots.before.id`。 | 前者在长度失败后不继续检查 ID；后者保留更多上下文，但必须执行全部局部检查并携带更多输出。 | 没有测量耗时、内存或诊断量分布，不能把“遇错即停”解释为已验证的性能优势。 |

## 观察结果

- 2026-12-03 在仓库根目录运行比较命令，实际输出与上表一致：有效例两者均接受；单错误例两者输出相同；三个多错误例分别呈现“1 对 2”“1 对 2”“1 对 3”的诊断数量差异。
- `collect_all` 的五个结果均与既有 `run_stable_id_invariant` 在同一输入投影下的公开异常诊断逐项一致，包括精确消息及稳定排序。
- 测试在同一进程中两次启动本地比较命令，实际标准输出逐字节一致，退出码均为 `0`，标准错误均为空。
- 最终运行 `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际结果为 `Ran 10 tests in 0.048s`、`OK`，无跳过或预期失败；其中新增比较测试 3 项，原有稳定 ID 测试 7 项保持通过。该单次耗时只是测试运行记录，不是性能结论。
- 比较夹具通过 `python -m json.tool` 解析。所有输入均为本地合成值，实验未调用外部模型、付费 API 或公网服务。

## 取舍与探索性结论

在这五个固定合成例中，聚合策略对多错误输入提供了更完整的字段级观察，并通过稳定排序获得可重放输出；代价是需要完成全部局部检查、返回更多诊断，且可能同时呈现主问题和派生问题。遇错即停提供较小的首个失败结果，但诊断内容依赖检测优先级，并会隐藏后续已定义检查。

若唯一目标是提高本 Spike 多错误案例的可诊断性，本组证据更支持继续使用聚合策略；若目标只是尽快返回一个失败，遇错即停也已表现出确定性行为。这只是限定场景下的探索性比较，不构成 Specry 应采用任一策略的架构决策。

## 结论限制

- 样本只有五个手工构造的小型输入，不能代表真实项目错误分布、调用方偏好或诊断规模。
- 比较只覆盖三条既有局部验证规则；未覆盖完整 schema、Unicode 归一化、碰撞、合并、导入、引用修复、持久化或恢复。
- 两种策略共享检测器，因此本实验验证的是“首个报告”与“全部报告”的差异，不是两个独立验证器正确性的相互证明。
- 聚合结果包含所有已检测条件，不保证所有条件都是独立根因，也不保证修复一个后其余仍成立。
- 未做规模阶梯或性能测量，不能从控制流长短推导实际耗时、内存或吞吐优势。
- 字节级可重放性只针对当前固定夹具、实现和本地 Python 环境，不是跨版本消息永久稳定承诺。

## 未验证假设

- 真实调用方更需要首个错误还是全部错误，以及能否正确处理派生诊断，尚未验证。
- 当前检测优先级及 `(location, code, message)` 排序是否适合真实 UI、日志或自动化客户端，尚未验证。
- 在更大或更复杂输入上，两种策略的资源使用和可用性取舍尚未验证。
- 是否应把任何策略、错误码或消息格式纳入长期 Specry 契约，仍需独立产品与技术评审。

## 本地重放

在仓库根目录使用 Python 标准库运行，无需凭据或网络：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/稳定_id_比较.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

第一条验证固定夹具可解析；第二条输出五个案例的完整双策略 JSON；第三条验证精确结果、与既有诊断契约的一致性以及连续两次命令输出一致。
