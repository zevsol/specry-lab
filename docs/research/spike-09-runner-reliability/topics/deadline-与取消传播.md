# deadline 与取消传播：证据基线

本文只建立 Spike-09 任务 4.1 的可替换 Phase-0 证据基线，不代表已批准的 Specry 架构、生产 API、调度器或进程监管模型。下文的 `deadline`、`cancel_at` 和 `child` 都是本地合成输入中的逻辑概念，不代表真实时钟、操作系统计时器或既有生产组件。

## Evidence

### 仓库观察与证据边界

以下均为当前检出中的静态代码、测试或研究文档观察。本任务没有重新运行前序测试，因此既有研究文档中的通过计数不是本次任务的动态观察。

| ID | 仓库来源路径 | 可定位证据 | 对本主题的支持边界 |
| --- | --- | --- | --- |
| E01 | `openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-52` | 本 change 要求合成证据可复现、失败可诊断、证据边界可见、测试可本地运行且无外部副作用。 | 这是探索契约，不是既有 runner 已具备 deadline 或取消传播能力的证据。 |
| E02 | `spikes/spike-09-runner-reliability/src/topic_03_concurrency.py:25-64,80-99`；`spikes/spike-09-runner-reliability/tests/test_topic_03_concurrency.py:167-213` | 探索性 `ConcurrentTopic03Runner.expire(key, now)` 在终态未提交且 `now >= request["deadline"]` 时提交 `timed_out`，在 `now < deadline` 时返回 `None`；`_commit_locked` 不覆盖已有终态。测试源码固定了截止前不超时、截止时刻超时、迟到完成不覆盖超时以及先完成则后到期的预期。 | `now` 由调用方显式传入，代码没有后台计时器；`expire` 只提交逻辑终态，没有向 operation 或子进程发送取消。测试源码是候选行为的定位证据，不是本任务重新取得的运行结果。 |
| E03 | `spikes/spike-09-runner-reliability/src/topic_03_e2e_failures.py:69-108,124-168` | `SyntheticSubprocessRunner.cancel()` 对仍在运行的直接子进程先调用 `terminate`，宽限后仍未退出则 `kill`，随后 `wait` 回收并提交一次 `cancelled`；若子进程已退出，则先走 `wait_for_exit` 的退出码映射。快照包含 `runner_state`、两种历史、`process_state`、`returncode`、`cleanup`、`response` 和 `diagnostics`。 | 这是显式调用驱动的本地直接子进程原型。`cancel` 不读取请求的 `deadline`，E02 的 `expire` 也不调用该取消路径，二者没有形成自动传播链。 |
| E04 | `spikes/spike-09-runner-reliability/fixtures/topic-03-e2e-failures.json:4-48`；`docs/research/spike-09-runner-reliability/findings/topic-03-dispatch-cancellation.md:52-71` | 合成端到端夹具同时携带 `deadline`、取消宽限时间和预期清理结果；前序研究明确把证据限制于 Linux/POSIX 直接子进程，并列出真实退出/取消竞态、进程组、跨实例传播及总截止时间的缺口。 | 夹具中的 `deadline` 没有驱动自动到期；历史限制说明不能从显式取消案例外推真实超时清理、孙进程回收或跨进程语义。 |

### 现有输入输出契约

- E02 的合成请求包含 `request_id`、`run_id`、`idempotency_key`、`attempt`、`planned_outcome` 和整数 `deadline`；`execute(request, operation)` 由调用方提供返回合成终态的 operation，`expire(idempotency_key, now)` 由调用方提供逻辑时刻。到期前且未终止时，`expire` 返回 `None`；提交终态后返回保存的响应。
- E03 的 `cancel()` 不接收逻辑时刻或取消原因，返回包含 runner 终态、直接子进程状态和清理方式的快照。该快照与 E02 的响应对象属于不同原型边界，不能直接合并成既有统一 API。
- 当前证据没有定义“到期事件 → 取消执行体 → 等待清理 → 提交终态”的跨层输入输出，也没有定义 CLI/HTTP 传输断开是否等同于取消。

### 本主题首轮候选输入输出契约

以下仅是后续本地**顺序纯数据处理器**的探索契约，不描述现有产品行为。首轮有效输入代表一个已经处于 `running`、且唯一合成 `child` 尚未退出的请求；只覆盖截止前的一次显式取消，不覆盖到期自动传播或同时完成竞态。

输入为单个对象：

- `run_id`：非空字符串，仅用于关联一次本地合成运行。
- `deadline`：JSON 整数，表示逻辑截止时刻，不是毫秒或真实时间。
- `cancel_at`：JSON 整数，表示显式取消的逻辑时刻；首轮有效域为 `0 <= cancel_at < deadline`。
- `cleanup`：首轮固定为 `"terminated"`，表示注入的合成清理结果，不是对真实进程状态的观察。

输出为单个逻辑结果对象：

- 原样返回 `run_id`，并包含 `outcome: "cancelled"` 和恰好一项的 `terminal_history: ["cancelled"]`。
- `cancellation` 包含 `requested_at`、`target`、`action` 和 `cleanup`。其中 `requested_at` 等于输入 `cancel_at`，`target` 固定为 `"child"`，`action` 固定为 `"terminate"`，`cleanup` 原样返回输入值。
- 候选处理顺序是先记录向合成 child 传播取消，再记录清理结果，最后提交唯一 `cancelled` 终态。因为本例 `cancel_at < deadline`，不得同时生成 `timed_out` 终态。
- 错误 schema、到期时取消、重复取消、迟到完成及传播失败不在首轮有效输入契约内，由后续任务分别定义；不得把这里的候选字段解释为生产 API。

## Unknown

- **U01——deadline 到期后的取消传播与终态提交顺序未知。** E02 能在逻辑截止时刻提交 `timed_out`，但不会取消仍在执行的 operation；E03 能清理直接子进程后提交 `cancelled`，但不会由 `deadline` 自动触发。当前证据因此不能判定真实或后续合成 runner 到期时是否必须传播取消，也不能判定应在清理前还是清理后提交 `timed_out`、清理失败应如何诊断，以及最终应保留 `timed_out` 还是改记 `cancelled`。下文验收例只固定截止前显式取消，不预裁决这些问题。

## 限制

- 本任务只新增文档基线，未创建本主题夹具、实现或单元测试，也未运行前序 Spike 的测试；`Acceptance` 是待后续实现验证的合成预言，不是已通过的观察结果。
- 静态证据来自单进程内存原型和 Linux/POSIX 直接子进程原型，不证明真实定时器、传输断开、跨进程传播、进程组或孙进程清理、持久化及崩溃恢复。
- 首轮候选契约只覆盖 `cancel_at < deadline` 的一次显式取消；没有验证截止时刻与完成/取消同时发生、到期不调用 `expire`、重复或迟到事件、取消失败及清理超时。
- 合成 `cleanup` 和 `propagation` 字段只表达预期结果，不是操作系统信号、退出码或资源已经回收的证据。

## 未验证假设

- 用整数逻辑时刻和显式输入顺序表达首轮 deadline/cancel 关系是否足够，仍需后续原型与单元测试验证；它不代表真实时钟精度或调度保证。
- 把传播目标命名为 `child`、把动作命名为 `terminate`，只是便于与 E03 对照的候选建模，不批准直接子进程、SIGTERM 或固定宽限作为长期方案。
- 截止前显式取消应得到 `cancelled` 且终态历史只有一项，是首轮可测试假设；它是否适用于未来重试、幂等重放和跨 adapter 契约尚未验证。

## Acceptance

以下是可用普通字典相等性判定的合成验收例，不是已运行结果。给定候选输入：

```json
{
  "run_id": "SYNTH-DEADLINE-CANCEL-001",
  "deadline": 5,
  "cancel_at": 4,
  "cleanup": "terminated"
}
```

后续本地处理器必须得到且只得到以下逻辑输出：

```json
{
  "run_id": "SYNTH-DEADLINE-CANCEL-001",
  "outcome": "cancelled",
  "terminal_history": ["cancelled"],
  "cancellation": {
    "requested_at": 4,
    "target": "child",
    "action": "terminate",
    "cleanup": "terminated"
  }
}
```

通过条件是完整输出对象的字段、值及数组顺序精确相等，`terminal_history` 恰好包含一个 `cancelled`，且输出不得附加 `timed_out` 终态。若未记录 `child`/`terminate` 传播结果、`requested_at` 不等于 `4`、清理结果不等于 `terminated`，或出现第二个终态，均直接判定失败。处理过程只能变换显式合成输入，不读取真实时钟、不生成随机数、不向真实进程发送信号，也不访问外部模型、付费 API 或公网服务。
