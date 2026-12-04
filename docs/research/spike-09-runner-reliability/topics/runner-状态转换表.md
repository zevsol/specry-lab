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

## 任务 1.7：边界合成案例

以下两个案例只扩展本 Spike 的可替换纯数据原型，不构成生产 runner 的标识策略或已批准的 Specry 架构。除表中字段外，输入均为 `from_state: "queued"` 和 `event: "dispatch"`。

| 案例 | 合成边界输入 | 预期处理 |
| --- | --- | --- |
| 空运行标识 | `run_id: ""` | 拒绝转换，`accepted: false`、`to_state: "queued"`；唯一诊断精确为 `code: "RUNNER_INVALID_RUN_ID"`、`path: "input.run_id"`、`message: "run_id must be a non-empty string"`。 |
| Unicode 运行标识 | `run_id: "合成运行-α"` | 接受转换，`to_state: "running"`、`is_terminal: false`；输出 `run_id` 必须逐字符保留为 `"合成运行-α"`，不做规范化或截断。 |

测试位于 `spikes/spike-09-runner-reliability/tests/test_runner_状态转换表.py`，处理逻辑位于 `spikes/spike-09-runner-reliability/src/runner_状态转换表.py`。两个测试都用完整输出对象相等性断言固定预期，而不是只检查是否抛出异常。

### 观察结果

- 先加入预期测试、尚未加入空标识校验时，运行 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v`：空 `run_id` 案例失败，实际结果被误接受；Unicode 案例通过。该失败用于定位缺失行为，不作为最终通过结果。
- 增加非空字符串校验后，再次运行同一命令：实际执行 6 个测试，结果为 `OK`。空标识返回上表精确诊断，Unicode 标识在成功输出中原样保留。
- 两次执行均只使用本地字典输入和 Python 标准库；未调用外部模型、付费 API 或公网服务。

### 限制

- 动态实验只覆盖空字符串和一个含中文、希腊字母的 Unicode 标识；没有覆盖空白字符串、长度上限、Unicode 规范化等价形式或非法代理项，因此不对这些输入作结论。
- 结果仅适用于当前纯 Python 单次状态转换，不证明 CLI/HTTP 传输、持久化、日志展示、并发竞态或跨进程一致性。

### 未验证假设

- `run_id` 只需满足非空字符串条件、无需另行规定长度或字符集，仍是候选假设；生产标识约束尚未验证或获批。
- CLI、HTTP 和后续存储层能否无损保留同一 Unicode 标识，需要后续 adapter parity 或端到端实验验证，本任务没有验证该假设。

## 任务 1.12：CLI/HTTP adapter parity

本节只记录任务 1.12 的可替换 Phase-0 合成实验，不批准 Specry 的生产 adapter、结果信封或 runner 架构。

### 合成组合与候选契约

- 共用逻辑为 `spikes/spike-09-runner-reliability/src/runner_状态转换表.py` 的 `transition`；`src/topic_01_adapter.py` 将其包装为候选响应信封，`src/topic_01_cli.py` 和 `src/topic_01_http.py` 分别提供 stdin/stdout JSON 与本地回环 HTTP adapter。
- 接受转换时响应为 `ok: true` 和完整 `result`。拒绝转换时保留完整 `result`，并以排序后的首条诊断作为 `error.code`，同时把诊断列表放入 `error.issues`。JSON 解析失败使用候选错误码 `invalid_json`。
- CLI 成功/失败退出码分别为 `0`/`1`，HTTP 成功/已处理失败状态分别为 `200`/`400`。测试分别检查这些传输值，不要求退出码与 HTTP 状态相等。
- parity 测试为 `tests/test_topic_01_adapter_parity.py`。它从 `fixtures/mutations/topic-01.json` 读取同一组五个请求尝试，测试内把 `planned_outcome` 的 `succeeded`、`cancelled`、`timed_out` 分别映射为 `succeed`、`cancel`、`timeout`，并固定 `from_state: running`。该映射只是本实验的合成输入构造，不是真实 runner 的执行策略。
- 同一 JSON 请求分别经由独立 CLI 子进程和 `127.0.0.1` 临时端口 HTTP 服务发送。比较字段显式包含完整 `result` 与 `error.code`，并额外比较完整响应对象。

### 观察结果

从仓库根目录实际运行：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

结果为 **Ran 25 tests，OK**，无失败或跳过。其中新增 4 个 parity 测试方法，观察到：

1. 固定序列的五个尝试在两个 adapter 中均得到相同且符合预期的完整结果，覆盖成功、取消、超时及同一逻辑请求的第二次成功尝试。
2. 既有无效夹具中的未知事件在两个 adapter 中均保留 `accepted: false`、`to_state: running`，并返回相同错误码 `RUNNER_UNKNOWN_EVENT`。
3. 同一个截断 JSON 输入在两个 adapter 中均返回 `invalid_json`；对应 CLI 退出码为 `1`，HTTP 状态为 `400`。
4. `run_id: "合成运行-α"` 经 CLI 与 HTTP JSON 序列化后均逐字符保留。
5. 测试只使用本地合成文件、Python 标准库、子进程和回环 HTTP；未调用外部模型、付费 API 或公网服务。

### 限制

- 每个请求尝试都是独立的纯函数调用；第二次成功尝试没有复用第一次超时的状态，也没有验证重试决策、幂等去重或终态唯一性。
- 本实验没有并发请求、真实截止时间、取消传播、子进程回收、持久化或崩溃恢复，不能据此推断真实 runner 的可靠性。
- 固定序列不包含合法 `fail` 事件；adapter 层的合法失败转换、缺字段、非对象 JSON、请求体上限及更多 malformed JSON 变体仍未覆盖。
- HTTP 仅绑定临时回环端口；没有验证认证、TLS、反向代理、跨主机传输或不受信网络环境。
- 完整响应一致只适用于这两个共用候选信封的本地 adapter，不代表 CLI 与 HTTP 的传输状态、部署语义或未来独立实现必然一致。

### 未验证假设

- 把首条排序诊断提升为单一 `error.code` 是否适合多错误和未来产品调用方，仍未验证。
- `planned_outcome` 到事件的测试映射能否代表真实执行、取消与超时路径，仍未验证。
- 共用纯函数是否足以支撑后续并发、截止时间和幂等语义，需要任务 1.13 等独立实验验证。
- Unicode 标识在日志、存储和其他传输实现中是否无损，不由本次两个 JSON adapter 的结果证明。

### 复现入口

实现与测试均位于 `spikes/spike-09-runner-reliability/`；运行上述 unittest discovery 命令即可重放本任务及该 Spike 当前全套测试，无需网络凭据或外部服务。
