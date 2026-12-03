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
