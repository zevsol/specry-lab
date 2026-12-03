# runner 状态转换表：证据基线

本文仅建立 Spike-09 任务 1.1 的可替换 Phase-0 证据基线，不代表已批准的 Specry 架构、生产 API 或长期状态模型。当前检出中的 Spike-04 是同步、短生命周期原型；下文候选状态不是对既有实现的描述。

## Evidence

### 仓库观察

以下均为当前检出中的静态代码或测试观察；本任务未重新运行 Spike-04 测试，因此不把历史研究文档中的通过记录写成本次运行结果。

| ID | 仓库来源路径 | 可直接定位的观察 | 对本主题的支持边界 |
| --- | --- | --- | --- |
| E01 | `openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-52` | 本 change 要求合成证据可复现、失败可诊断、结论边界可见、测试可本地运行且无外部副作用。 | 这是探索契约，不是既有 runner 生命周期实现证据。 |
| E02 | `spikes/spike-04-capability-runners/core.py:4-31` | `normalize_text(request)` 接收包含字符串 `text` 的对象；成功返回 `ok: true` 与 `result`，输入校验失败返回 `ok: false`、`error.code: invalid_input` 和带 `path`/`code` 的 issues。函数本身没有运行 ID 或状态参数。 | 可复用成功/失败结果信封；不能据此声称已有 queued/running 等状态。 |
| E03 | `spikes/spike-04-capability-runners/cli.py:11-37`；`spikes/spike-04-capability-runners/tests/test_cli.py:21-79` | CLI 从 stdin 读取一个 JSON 值，向 stdout 写一个 JSON 响应和换行；核心成功/失败分别映射到退出码 `0`/`1`，JSON 语法错误映射为 `invalid_json`。测试固定了有效、字段类型错误和 malformed JSON 三类结果。 | 这是一次同步调用的传输结果，不是可轮询任务状态，也不包含取消或重试语义。 |
| E04 | `spikes/spike-04-capability-runners/http_adapter.py:10-52`；`spikes/spike-04-capability-runners/tests/test_http_adapter.py:14-118` | 本地 HTTP `POST /` 将 JSON 请求交给同一核心；核心成功返回 `200`，核心校验或 JSON 解析失败返回 `400`，响应类型为 `application/json; charset=utf-8`。测试清理会关闭 server、等待线程结束并检查原端口拒绝连接。 | 可复用核心结果与 HTTP 状态的分层；不能外推出异步任务、超时后的 runner 终态或异常崩溃恢复。 |
| E05 | `spikes/spike-04-capability-runners/tests/test_consistency.py:16-87,143-175` | 五组合成能力输入和一组 malformed JSON 输入比较 CLI/HTTP 的规范化结果；等价字段是 `result` 或 `error.code` 与 issue 的 `path`/`code`，传输状态和消息原文不作为相同字段比较。 | 支持后续分别比较逻辑状态与 adapter 传输元数据；不提供事件顺序或并发状态证据。 |
| E06 | `docs/research/spike-04-capability-runners/findings.md:84-101` | 前序研究明确把证据限制在小型、同步、内存原型及已列出的合成夹具，并列出长任务、流式、并发、取消和真实外部依赖等缺口。 | 这是历史研究的范围声明；当前任务只将它作为限制索引，不将其历史测试记录当作本次观察。 |

### 候选状态转换基线

下表是后续本地合成原型待验证的最小候选，不是从 E02-E05 反推出的既有状态机。首轮只覆盖单请求顺序事件；重试分类、并发竞态和 adapter 端到端故障注入属于后续任务。

| 当前状态 | 输入事件 | 候选下一状态 | 下一状态是否终态 | 当前证据状态 |
| --- | --- | --- | --- | --- |
| `queued` | `dispatch` | `running` | 否 | 候选，未实现 |
| `running` | `succeed` | `succeeded` | 是 | 只有 E02-E05 的同步成功结果可作旁证，状态与事件未实现 |
| `running` | `fail` | `failed` | 是 | 只有 E02-E05 的同步错误结果可作旁证，状态与事件未实现 |
| `running` | `cancel` | `cancelled` | 是 | 候选，未实现 |
| `running` | `timeout` | `timed_out` | 是 | 候选，未实现 |

未列出的状态/事件组合在本基线中均为候选非法转换：处理器应明确拒绝且不得改变原状态；稳定诊断码、位置和排序由后续任务定义。此表暂不定义从终态重试、终态覆盖或终态互相转换。

## 输入输出契约（候选）

### 可复用的现有 adapter 契约

- 核心输入：`{"text": string}`；核心输出：`ok: true` 时携带 `result`，否则携带结构化 `error`（E02）。
- CLI 输入/输出：stdin 的一个 JSON 值 → stdout 的一个 JSON 响应及换行，并以退出码 `0`/`1` 表示核心成功/失败（E03）。
- HTTP 输入/输出：本地 `POST /` 的 JSON 请求体 → JSON 响应；核心成功为 HTTP `200`，已处理的输入失败为 HTTP `400`（E04）。

### 本主题新增的最小逻辑输入/输出

输入为单个合成转换请求，首轮必需字段为：

- `run_id`：非空字符串，仅用于关联一次本地合成运行；
- `from_state`：上表中的 `queued`、`running` 或四个候选终态之一；
- `event`：`dispatch`、`succeed`、`fail`、`cancel`、`timeout` 之一。

接受转换时，输出为 `accepted: true`，并原样返回 `run_id`、`from_state`、`event`，另含 `to_state` 和布尔字段 `is_terminal`。拒绝转换时，输出为 `accepted: false`，保留原 `from_state` 作为 `to_state` 并返回错误对象；错误的精确 schema 和诊断码留待后续任务验证。该纯数据转换结果与 CLI 退出码、HTTP 状态分开，不能将三者直接视为同一字段。

## Unknown

- **U01——终态竞态的裁决规则未知。** 当前检视的 Spike-04 实现与测试没有定义同一 `run_id` 在 `running` 时同时收到 `succeed`、`cancel` 或 `timeout` 的事件顺序、序列化责任或唯一终态裁决规则。因此本基线不能判定“先到达者优先”“完成优先”或其他策略，也不能承诺跨 CLI/HTTP 的竞态结果一致；需要后续确定性合成竞态用例单独验证。

## 限制

- 本任务只完成文档基线，未创建状态机原型、夹具或单元测试，也未执行 Spike-04 的历史测试命令。
- 仓库证据仅覆盖同步文本规范化、本地 CLI/HTTP 映射和正常测试清理，不证明长任务、子进程回收、持久化、并发、取消传播或崩溃恢复。
- 所有候选状态名、事件名及转换输出均是本 Spike 的探索输入，不是现有产品行为或已批准契约。

## 未验证假设

- 一个与传输无关的纯数据转换器足以表达首轮 CLI/HTTP 共用逻辑状态；该假设尚未由本 Spike 的 parity 测试验证。
- 五个非重试事件足以表达首轮单请求成功与失败路径；瞬时/永久失败及重试所需扩展尚未验证。

## Acceptance

以下是可用普通字典相等性判定的**合成预言**，不是已运行结果。给定候选输入：

```json
{
  "run_id": "SYNTH-RUN-001",
  "from_state": "running",
  "event": "succeed"
}
```

当后续本地处理器按上表执行一次转换时，必须得到且只得到以下逻辑结果：

```json
{
  "accepted": true,
  "run_id": "SYNTH-RUN-001",
  "from_state": "running",
  "event": "succeed",
  "to_state": "succeeded",
  "is_terminal": true
}
```

判定条件是完整对象字段及值精确相等，且处理过程不读取时钟、不生成随机数、不访问外部模型、付费 API 或公网服务。另一个可判定的拒绝例为 `{"run_id":"SYNTH-RUN-002","from_state":"succeeded","event":"cancel"}`：后续处理器必须返回 `accepted: false`、`to_state: "succeeded"` 和错误对象；其错误码及完整错误对象由后续诊断任务验收，本任务不预先宣告通过。
