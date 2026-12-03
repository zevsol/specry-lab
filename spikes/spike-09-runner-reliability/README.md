# Spike 09：Runner Reliability

本目录仅包含可替换的 Phase-0 本地合成材料，不代表已批准的 Specry 架构、生产 API 或长期状态模型。

## runner 状态转换表：有效夹具

夹具：`fixtures/runner-状态转换表-valid.json`。它固定了证据基线中的单请求成功路径，处理时不需要时钟、随机数、网络或外部模型。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture_id` | 本地合成夹具的稳定标识；属于夹具元数据，不是转换器输入。 |
| `input.run_id` | 关联一次合成运行的非空字符串。 |
| `input.from_state` | 转换前状态；本例为 `running`。 |
| `input.event` | 触发转换的事件；本例为 `succeed`。 |
| `expected.accepted` | 候选处理器是否接受转换；本例为 `true`。 |
| `expected.run_id` | 与 `input.run_id` 相同的运行标识。 |
| `expected.from_state` | 与 `input.from_state` 相同的原状态。 |
| `expected.event` | 与 `input.event` 相同的事件。 |
| `expected.to_state` | 候选下一状态；本例为 `succeeded`。 |
| `expected.is_terminal` | 下一状态是否为终态；本例为 `true`。 |

### 字段关系

- 输入二元组 `(from_state, event)` 为 `(running, succeed)` 时，候选转换为 `to_state = succeeded` 且 `is_terminal = true`。
- `expected.run_id`、`expected.from_state`、`expected.event` 分别原样对应三个同名字段，不引入新的运行标识或事件。
- 后续处理器的完整逻辑输出应与 `expected` 对象精确相等；该纯数据结果不等同于 CLI 退出码或 HTTP 状态码。
- `fixture_id` 只用于定位夹具，不参与上述相等性比较。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-valid.json
```

### 限制

本夹具只覆盖一个顺序成功转换，不覆盖非法转换、重试、并发竞态、取消传播、崩溃恢复或 CLI/HTTP 端到端行为。字段和关系来自 `docs/research/spike-09-runner-reliability/topics/runner-状态转换表.md` 的候选基线，不是对既有异步 runner 的观察。

### 未验证假设

单一纯数据转换器能否同时满足 CLI 与 HTTP adapter，以及五个候选事件是否足以表达后续失败和重试路径，均尚未验证。

## runner 状态转换表：无效夹具

夹具：`fixtures/runner-状态转换表-invalid.json`。它使用本地合成数据固定一个未知事件反例，处理时不需要时钟、随机数、网络或外部模型。

### 无效字段与预期拒绝原因

| 无效字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `input.event` | `restart` | 该值不在候选事件集合 `dispatch`、`succeed`、`fail`、`cancel`、`timeout` 中；处理器必须拒绝该输入，且不得将其视为合法状态转换。 |

夹具的 `expected_rejection.field`、`expected_rejection.invalid_value` 和 `expected_rejection.reason` 分别记录上述字段、值和原因。这些字段是夹具元数据，不是转换器输入。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-invalid.json
```

### 观察范围

该反例来自候选事件集合的静态对照，不是对既有或生产 runner 拒绝行为的观察。

### 限制

本任务仅新增无效夹具与说明，不改变处理器行为，也不预定后续任务的稳定诊断码、错误位置格式或诊断排序。JSON 可解析不代表处理器已经实现预期拒绝行为。

### 未验证假设

后续处理器能否以结构化诊断拒绝未知事件，以及该拒绝如何映射到 CLI 与 HTTP adapter，均尚未验证。

## topic-01：固定种子请求序列

夹具：`fixtures/mutations/topic-01.json`；生成器：`src/generate_topic_01_mutations.py`。生成器只使用 Python 标准库和本地合成数据，默认种子固定为 `90111`。

### 合成契约

根对象的 `seed` 记录种子，`requests` 的顺序就是请求序列。每个请求尝试包含以下字段：

| 字段 | 含义 |
| --- | --- |
| `request_id` | 逻辑请求标识；重试尝试沿用该值。 |
| `run_id` | 单次尝试的运行标识；重试使用新值。 |
| `idempotency_key` | 合成幂等键；同一逻辑请求的重试沿用该值。 |
| `attempt` | 从 1 开始的尝试编号。 |
| `planned_outcome` | 计划注入的合成终态：`succeeded`、`cancelled` 或 `timed_out`。 |

固定序列包含直接成功、取消、超时，以及一次“首次超时、第二次成功”的重试。随机数只用于打乱逻辑请求的顺序；同一逻辑请求的各尝试保持相邻且按 `attempt` 递增排列。

### 本地复现

从仓库根目录执行以下命令会原地重建夹具；相同代码和种子产生相同 UTF-8 字节内容：

```sh
python spikes/spike-09-runner-reliability/src/generate_topic_01_mutations.py
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

测试还在隔离的临时输出路径上跨进程重复生成并逐字节比较，不需要网络或外部模型。

### 限制

`planned_outcome` 是待后续故障注入使用的计划值，不是真实 runner 的观察结果。本任务不执行请求、不推进状态机，也不验证取消传播、实际超时、幂等裁决或重试策略。重复生成只在当前本地 Python 环境中验证，不声明跨 Python 版本的 `random.shuffle` 顺序兼容性。

### 未验证假设

“重试沿用逻辑请求标识和幂等键、但使用新 `run_id`”仅是后续合成实验的输入约定，能否满足 CLI/HTTP parity、并发终态唯一性及真实 runner 语义尚未验证。

## topic-02：固定种子请求序列

夹具：`fixtures/mutations/topic-02.json`；生成器：`src/generate_topic_02_mutations.py`。生成器只使用 Python 标准库和本地合成数据，默认种子固定为 `90211`。

### 合成契约

根对象的 `seed` 记录种子，`requests` 的顺序就是请求序列。每个请求尝试包含 `request_id`、`run_id`、`idempotency_key`、`attempt` 和 `planned_outcome`。`planned_outcome` 是计划注入的 `succeeded`、`cancelled` 或 `timed_out`，不是真实 runner 的观察结果。

固定序列包含直接成功、取消、超时，以及一次“首次超时、第二次成功”的重试。随机数只用于打乱四个逻辑请求的顺序；同一逻辑请求的各尝试保持相邻且按 `attempt` 递增排列。重试沿用 `request_id` 和 `idempotency_key`，但使用新的 `run_id`。

### 本地复现

从仓库根目录执行以下命令会原地重建夹具；相同代码和种子产生相同 UTF-8 字节内容：

```sh
python spikes/spike-09-runner-reliability/src/generate_topic_02_mutations.py
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_02_mutations.py' -v
```

测试还在隔离的临时输出路径上跨进程重复生成并逐字节比较，不需要网络或外部模型。实测记录见 `docs/research/spike-09-runner-reliability/findings/topic-02-request-sequence.md`。

### 限制

本任务只生成故障计划，不执行请求、不推进状态机，也不验证串行或并行时间线、取消传播、实际超时、自动重试或幂等裁决。重复生成只在当前本地 Python 环境中验证，不声明跨 Python 版本的 `random.shuffle` 顺序兼容性。

### 未验证假设

“重试沿用逻辑请求标识和幂等键、但使用新 `run_id`”仅是后续合成实验的输入约定；它能否与串并行启动、CLI/HTTP parity 和终态唯一性组合，尚未验证。

## topic-03：固定种子请求序列

夹具：`fixtures/mutations/topic-03.json`；生成器：`src/generate_topic_03_mutations.py`。生成器只使用 Python 标准库和本地合成数据，默认种子固定为 `90311`。

### 合成契约

根对象的 `fixture_id` 固定为 `topic-03-request-sequence-v1`，`seed` 记录种子，`requests` 的顺序就是请求序列。每个请求尝试包含 `request_id`、`run_id`、`idempotency_key`、`attempt` 和 `planned_outcome`。`planned_outcome` 是计划注入的 `succeeded`、`cancelled` 或 `timed_out`，不是真实 runner 的观察结果。

固定序列包含直接成功、取消、超时，以及一次“首次超时、第二次成功”的重试，共 4 个逻辑请求和 5 次尝试。随机数只用于打乱四条逻辑请求链的顺序；同一链中的尝试保持相邻且按 `attempt` 递增。作为后续实验的候选输入约定，重试沿用 `request_id` 和 `idempotency_key`，但使用新的 `run_id`；这不裁决现有完全相等处理器应重放、拒绝还是重新执行该尝试。

### 本地复现

从仓库根目录执行以下命令会原地重建夹具；相同代码和种子产生相同 UTF-8 字节内容：

```sh
python spikes/spike-09-runner-reliability/src/generate_topic_03_mutations.py
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_03_mutations.py' -v
```

测试覆盖固定种子重放、签入夹具匹配、四类计划行为与重试字段关系，并在隔离的临时输出路径上跨进程重复生成和逐字节比较。实测记录见 `docs/research/spike-09-runner-reliability/findings/topic-03-request-sequence.md`。

### 限制

本任务只生成故障计划，不执行请求、不调用幂等处理器，也不验证重放、冲突裁决、取消传播、实际超时、自动重试或 CLI/HTTP parity。重复生成只在当前本地 Python 环境中验证，不声明跨 Python 版本的 `random.shuffle` 顺序兼容性。

### 未验证假设

“重试沿用逻辑请求标识和幂等键、但使用新 `run_id`”仅是候选输入约定。它能否与完全请求相等或逻辑字段投影策略组合，以及新 attempt 应重放首次终态、重新执行还是被拒绝，均尚未验证或批准为 Specry 架构。

## 并发启动的串行与并行语义：有效夹具

夹具：`fixtures/并发启动的串行与并行语义-valid.json`。它以本地纯数据固定任务 2.1 证据基线中的串行与并行两个候选验收例，不需要真实时钟、随机数、线程、网络或外部模型。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture_id` | 本地合成夹具的稳定标识；属于夹具元数据，不是处理器输入。 |
| `cases` | 固定包含 `serial` 与 `parallel` 两个案例的数组；数组顺序只用于稳定展示，不表示调度顺序。 |
| `cases[].case_id` | 案例标识；属于夹具元数据，不是处理器输入。 |
| `cases[].input.batch_id` | 关联一次合成批次的非空字符串。 |
| `cases[].input.mode` | 候选启动模式：`serial` 或 `parallel`。 |
| `cases[].input.requests` | 按输入顺序排列的非空请求数组；本夹具每例包含 `A`、`B` 两项。 |
| `cases[].input.requests[].run_id` | 批内唯一的非空运行标识。 |
| `cases[].input.requests[].duration_ticks` | 正整数形式的离散合成工作量，不是毫秒、真实超时或性能测量。 |
| `cases[].expected.batch_id`、`cases[].expected.mode` | 分别与对应输入字段原样相同。 |
| `cases[].expected.runs` | 按输入请求顺序排列的候选逻辑结果，每项包含 `run_id`、`started_at`、`finished_at` 和 `outcome`。 |
| `cases[].expected.runs[].outcome` | 本夹具所有请求均固定为 `succeeded`。 |
| `cases[].expected.max_in_flight` | 由逻辑区间 `[started_at, finished_at)` 计算出的最大同时运行数。 |

### 字段关系

- 两例的 `batch_id` 与 `requests` 完全相同，仅 `input.mode` 不同；`expected` 中的 `batch_id`、`mode` 与各 `run_id` 均来自对应输入。
- 每项均满足 `finished_at = started_at + duration_ticks`，且 `runs` 始终按输入顺序排列，不按完成时刻排序。
- `serial` 例中，`A` 的区间为 `[0, 2)`，`B` 的区间为 `[2, 3)`；后一项在前一项完成后启动，因此 `max_in_flight = 1`。
- `parallel` 例中，`A`、`B` 的区间分别为 `[0, 2)`、`[0, 1)`；两项都在时刻 `0` 启动，因此 `max_in_flight = 2`。虽然 `B` 先完成，输出仍先列出 `A`。
- 后续处理器的完整逻辑输出应与各案例的 `expected` 对象精确相等；`fixture_id` 与 `case_id` 只用于定位夹具和案例，不参与该比较。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-valid.json
```

### 观察范围

这些字段和值是对任务 2.1 候选契约的静态转写，不是对既有或生产 runner 串行/并行行为的动态观察。JSON 可解析也不代表后续处理器已经产生预期结果。

### 限制

本夹具只覆盖两个均成功的请求及无容量上限的逻辑时间线，不覆盖排队、公平性、资源上限、取消、超时、重试、失败分类、真实线程或进程调度，以及 CLI/HTTP 端到端行为。离散时刻不能用于推断真实并发、吞吐、延迟或性能。

### 未验证假设

纯数据时间线是否足以表达后续串行/并行实验、`runs` 保持输入顺序是否适合未来调用方，以及该候选模型能否适用于真实批量请求和跨 adapter 一致性，均尚未验证。

## 并发启动的串行与并行语义：无效夹具

夹具：`fixtures/并发启动的串行与并行语义-invalid.json`。它使用本地合成数据固定一个未知启动模式反例，不需要真实时钟、随机数、线程、网络或外部模型。

### 无效字段与预期拒绝原因

| 无效字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `input.mode` | `concurrent` | 该值不在候选启动模式集合 `serial`、`parallel` 中；处理器必须拒绝该输入，且不得将其默认为任何一种合法启动模式。 |

夹具的 `expected_rejection.field`、`expected_rejection.invalid_value` 和 `expected_rejection.reason` 分别记录上述字段、值和原因。这些字段是夹具元数据，不是处理器输入。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/并发启动的串行与并行语义-invalid.json
```

### 观察范围

该反例来自候选启动模式集合的静态对照，不是对既有或生产 runner 拒绝行为的动态观察。

### 限制

本任务仅新增无效夹具与说明，不改变处理器行为，也不预定后续任务的稳定诊断码、错误位置格式或诊断排序。JSON 可解析不代表处理器已经实现预期拒绝行为。

### 未验证假设

后续处理器能否以结构化诊断拒绝未知启动模式，以及该拒绝如何映射到 CLI 与 HTTP adapter，均尚未验证。

## 幂等请求键：有效夹具

夹具：`fixtures/幂等请求键-valid.json`。它以本地纯数据固定任务 3.1 证据基线中的首次执行与完全相等请求重放案例，不需要时钟、随机数、网络或外部模型。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture_id` | 本地合成夹具的稳定标识；属于夹具元数据，不是处理器输入。 |
| `input.fixture_id` | 合成请求序列标识；处理时应原样复制到 `expected.fixture_id`。 |
| `input.requests` | 按裁决顺序排列的非空请求数组；本夹具包含两个字段和值完全相同的请求。 |
| `input.requests[].request_id` | 逻辑请求标识；两项均为 `SYNTH-IDEMPOTENCY-REQUEST-01`。 |
| `input.requests[].run_id` | 单次尝试的运行标识；两项均为 `SYNTH-IDEMPOTENCY-RUN-01`。 |
| `input.requests[].idempotency_key` | 用于定位已保存合成响应的幂等键；两项均为 `synth-idempotency-01`。 |
| `input.requests[].attempt` | 从 1 开始的正整数尝试编号；本例两项均为 `1`。 |
| `input.requests[].planned_outcome` | 计划注入的合成终态；本例固定为 `succeeded`，不是真实执行观察。 |
| `expected.fixture_id` | 与 `input.fixture_id` 相同的序列标识。 |
| `expected.results` | 与输入请求一一对应且保持输入顺序的候选裁决结果。 |
| `expected.results[].disposition` | 首次出现的键为 `executed`，完全相等的后续请求为 `replayed`。 |
| `expected.results[].response` | 合成成功响应；`result` 保留请求标识与尝试编号，并包含映射后的 `outcome`。 |
| `expected.execution_count` | `disposition` 为 `executed` 的结果数；本例为 `1`。 |

### 字段关系

- 两项输入请求的完整 JSON 字段和值相同，因此第一项产生并保存合成成功响应，第二项重放等值响应而不增加执行计数。
- 每个 `response.result` 原样保留对应请求的 `request_id`、`run_id`、`idempotency_key` 和 `attempt`，并将 `planned_outcome = succeeded` 映射为 `outcome = succeeded`。
- 两个 `response` 对象的字段和值完全相等；`results` 仍按输入顺序包含 `executed`、`replayed` 两项。
- 后续处理器的完整逻辑输出应与 `expected` 对象精确相等；根级 `fixture_id` 只用于定位夹具，不参与该比较。对象键的书写顺序不影响请求相等性，数组顺序属于输入语义。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/幂等请求键-valid.json
```

### 观察范围

这些字段和值是对 `docs/research/spike-09-runner-reliability/topics/幂等请求键.md` 中候选验收例的静态转写，不是对既有或生产 runner 幂等行为的动态观察。JSON 可解析不代表后续处理器已经实现或通过上述裁决。

### 限制

本夹具只覆盖成功响应和完全相等请求的顺序重放，不覆盖同键新 `attempt`、字段冲突、并发等待、失败或取消响应重放、持久化、崩溃恢复、多实例仲裁、过期回收以及 CLI/HTTP 端到端行为。本任务不新增处理器或单元测试，也不裁决合法重试策略。

### 未验证假设

以完整 JSON 请求相等识别重放、保存并重放完整响应，以及顺序纯数据处理器能否复用于 CLI/HTTP，均只是后续合成实验的候选约定，尚未验证或批准为 Specry 架构。

## 幂等请求键：无效夹具

夹具：`fixtures/幂等请求键-invalid.json`。它以本地纯数据固定一个同键冲突反例，不需要时钟、随机数、网络或外部模型。

### 无效字段与预期拒绝原因

| 无效字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `input.requests[1].request_id` | `SYNTH-IDEMPOTENCY-REQUEST-02` | 第二项复用第一项的 `idempotency_key = synth-idempotency-conflict-01`，但 `request_id` 与第一项不同；按本 Spike 的同键冲突候选约定，处理器必须拒绝该输入，且不得将其作为完全相等请求重放或覆盖首次响应。 |

夹具的 `expected_rejection.field`、`expected_rejection.invalid_value` 和 `expected_rejection.reason` 分别记录上述字段、值和原因。这些字段是夹具元数据，不是处理器输入。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/幂等请求键-invalid.json
```

### 观察范围

该反例由本地合成字段关系构造，只记录任务 3.5 的预期拒绝契约；本任务未运行动态拒绝实验，因此不将其描述为对现有或生产 runner 拒绝行为的观察。

### 限制

本任务仅新增无效夹具与说明，不改变处理器行为，也不预定后续任务的稳定诊断码、错误位置格式或诊断排序。JSON 可解析不代表处理器已经实现结构化拒绝行为。本例不裁决同键新 `attempt`、合法重试、并发等待、持久化或跨实例仲裁语义。

### 未验证假设

后续处理器能否以结构化诊断定位该同键冲突、该拒绝如何映射到 CLI 与 HTTP adapter，以及完整请求相等是否适合作为长期幂等指纹，均尚未验证或批准为 Specry 架构。

## deadline 与取消传播：有效夹具

夹具：`fixtures/deadline-与取消传播-valid.json`。它以本地纯数据固定任务 4.1 证据基线中的截止前显式取消案例，不需要真实时钟、随机数、进程、网络或外部模型。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture_id` | 本地合成夹具的稳定标识；属于夹具元数据，不是处理器输入。 |
| `input.run_id` | 关联一次合成运行的非空字符串；本例为 `SYNTH-DEADLINE-CANCEL-001`。 |
| `input.deadline` | JSON 整数形式的逻辑截止时刻；本例为 `5`，不是毫秒或真实时间。 |
| `input.cancel_at` | JSON 整数形式的显式取消逻辑时刻；本例为 `4`，首轮有效域为 `0 <= cancel_at < deadline`。 |
| `input.cleanup` | 注入的合成清理结果；本例固定为 `terminated`，不是真实进程状态。 |
| `expected.run_id` | 与 `input.run_id` 相同的运行标识。 |
| `expected.outcome` | 候选逻辑终态；本例为 `cancelled`。 |
| `expected.terminal_history` | 按提交顺序排列的候选终态历史；本例恰好为 `["cancelled"]`。 |
| `expected.cancellation.requested_at` | 与 `input.cancel_at` 相同的取消请求时刻。 |
| `expected.cancellation.target` | 候选传播目标；本例固定为合成 `child`。 |
| `expected.cancellation.action` | 候选传播动作；本例固定为 `terminate`，不表示已发送操作系统信号。 |
| `expected.cancellation.cleanup` | 与 `input.cleanup` 相同的合成清理结果。 |

### 字段关系

- 本例满足 `0 <= cancel_at = 4 < deadline = 5`，表示截止前的一次显式取消，因此候选输出只有 `cancelled`，不得附加 `timed_out` 终态。
- `expected.run_id`、`expected.cancellation.requested_at` 和 `expected.cancellation.cleanup` 分别原样对应 `input.run_id`、`input.cancel_at` 和 `input.cleanup`。
- 候选处理顺序是先记录向合成 `child` 传播 `terminate`，再记录 `terminated` 清理结果，最后提交唯一 `cancelled` 终态；`terminal_history` 的数组顺序属于预期输出语义。
- 后续处理器的完整逻辑输出应与 `expected` 对象精确相等；`fixture_id` 只用于定位夹具，不参与该比较。对象键的书写顺序不影响相等性。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-valid.json
```

### 观察范围

这些字段和值是对 `docs/research/spike-09-runner-reliability/topics/deadline-与取消传播.md` 中 `Acceptance` 候选验收例的静态转写，不是对既有或生产 runner 取消行为的动态观察。JSON 可解析不代表后续处理器已经实现或通过上述行为。

### 限制

本任务仅新增有效夹具与说明，不新增处理器或单元测试。本例只覆盖一个处于 `running`、合成 `child` 尚未退出的请求在截止前被取消的顺序路径，不覆盖到期自动传播、截止时刻竞态、到期后取消、重复或迟到事件、传播失败、清理超时、真实进程回收、跨进程传播、持久化、崩溃恢复或 CLI/HTTP 端到端行为。合成 `target`、`action` 和 `cleanup` 不证明操作系统信号、退出码或资源回收结果。

### 未验证假设

整数逻辑时刻与显式输入是否足以表达后续取消实验，以及“先传播、再清理、最后提交唯一 `cancelled`”能否适用于到期传播、重试、幂等重放和跨 adapter 契约，均尚未验证。`child`、`terminate` 与 `terminated` 只是候选建模值，不是已批准的 Specry 架构或生产 API。

## deadline 与取消传播：无效夹具

夹具：`fixtures/deadline-与取消传播-invalid.json`。它以本地纯数据固定一个取消时刻等于截止时刻的反例，不需要真实时钟、随机数、进程、网络或外部模型。

### 无效字段与预期拒绝原因

| 无效字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `input.cancel_at` | `5` | 首轮有效域要求 `0 <= cancel_at < deadline`；本例 `cancel_at = deadline = 5`，取消不早于截止时刻，处理器必须拒绝该输入，且不得将其作为截止前显式取消处理。 |

夹具的 `expected_rejection.field`、`expected_rejection.invalid_value` 和 `expected_rejection.reason` 分别记录上述字段、值和原因。这些字段是夹具元数据，不是处理器输入。

### 本地验收

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/deadline-与取消传播-invalid.json
```

### 观察范围

该反例来自首轮候选有效域 `0 <= cancel_at < deadline` 的静态对照，只记录任务 4.5 的预期拒绝契约，不是对现有或生产 runner 拒绝行为的动态观察。

### 限制

本任务仅新增无效夹具与说明，不改变处理器行为，也不预定后续任务的稳定诊断码、错误位置格式或诊断排序。JSON 可解析不代表处理器已经实现结构化拒绝行为。本例不裁决到期自动取消传播、到期与完成竞态、终态选择或清理顺序。

### 未验证假设

后续处理器能否以结构化诊断定位该字段关系错误，以及该拒绝如何映射到 CLI 与 HTTP adapter，均尚未验证或批准为 Specry 架构。
