# topic-03：并发、截止时间与重复幂等键边界

本文只记录 Spike-09 任务 3.13 的可替换 Phase-0 本地合成实验，不批准 Specry 的生产 runner、并发模型、截止时间规则、幂等存储、重试策略或 API。“执行”仅表示调用测试提供的本地 operation 并生成合成响应，不代表真实 runner 已运行任务。

## 来源与合成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:60` 要求加入并发请求、截止时间竞态和重复 `idempotency_key` 边界，并验证请求上下文隔离和终态唯一。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,27-52` 要求合成结果可复现、证据边界可见、测试可本地运行且没有外部副作用。
- 既有主题入口：`spikes/spike-09-runner-reliability/src/幂等请求键.py` 的 `process_requests` 提供顺序批次内的完全请求重放与同键冲突诊断；`src/topic_03_adapter.py` 提供既有响应包装。本任务没有改变这两个文件的输入或输出契约。
- 新增实验入口：`src/topic_03_concurrency.py` 的 `ConcurrentTopic03Runner`；专项测试为 `tests/test_topic_03_concurrency.py`。

每个合成请求包含 `request_id`、`run_id`、`idempotency_key`、`attempt`、`planned_outcome` 和整数 `deadline`。`execute(request, operation)` 深拷贝请求后以幂等键定位上下文；operation 只返回 `succeeded`、`cancelled`、`timed_out` 或 `failed` 中的一个合成终态。提交时复用主题 3 的单请求 adapter，并将 operation 的终态写入该次合成响应。

完全相同的同键调用共享一次执行：执行中到达的调用等待，终态后到达的调用取得已保存响应的副本。键相同但完整请求不同的调用返回 `IDEMPOTENCY_KEY_CONFLICT`，不得执行新 operation 或覆盖原上下文；同键新 attempt 在本实验中也走该候选冲突分支。`expire(key, now)` 由测试显式推进逻辑时间，只在尚未终止且 `now >= deadline` 时提交 `timed_out`。所有提交由同一个条件锁保护；已提交终态不可替换，快照、请求和响应在边界上复制。

测试用 `Barrier` 和 `Event` 固定线程交错，不使用 sleep、真实计时器、随机数、外部模型、付费 API 或公网服务。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地动态观察，不是对真实 Specry runner 的观察。

1. 四个不同幂等键的请求同时进入 operation，分别提交 `succeeded`、`cancelled`、`timed_out` 和 `failed`。各响应只包含自己的 `request_id`、`run_id`、`attempt` 和终态；四个保存的请求上下文互不相同，各自终态历史恰好一项。修改原始请求或一个调用方收到的响应后，内部快照仍保留原标识。
2. 六个并发调用使用完全相同的请求和幂等键，operation 实际执行一次，六个响应值相等但不是同一个可变响应对象。终态后的再次调用没有执行新 operation。这里重用的是首次执行保存的完整响应包，没有为每个等待调用另建 `replayed` disposition。
3. 同键但 `run_id`、`attempt` 和 `planned_outcome` 不同的新 attempt 返回 `IDEMPOTENCY_KEY_CONFLICT`，诊断位置为 `input.idempotency_key`；原请求、原 `timed_out` 响应及唯一终态历史均未变化，新 operation 没有执行。
4. 对 `deadline = 5` 的阻塞请求，`expire(now = 4)` 不提交终态，`expire(now = 5)` 提交 `timed_out`。随后释放的 `succeeded` 完成不能覆盖超时，完成调用与过期调用得到相同响应；再次过期仍只有一条 `timed_out` 历史。
5. 另一请求先提交 `succeeded` 后，再在截止时刻调用 `expire`，只取得原成功响应，终态历史保持仅一条 `succeeded`。该案例固定锁内提交顺序，不声称测量真实完成时间。
6. operation 抛出本地合成异常或返回非终态值时，未提交上下文被清理；随后使用同一请求的合法 operation 可以提交且只提交一次 `succeeded`。已经过期后发生的 late operation 异常不会清除或改写已提交的 `timed_out`。
7. 专项命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_concurrency.py' -v` 实际运行 **7 项测试，0.004 秒，OK**。
8. 指定完整命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 实际运行 **115 项测试，1.108 秒，OK**，没有失败、错误或跳过；其中本任务新增 7 项，其余 108 项为当前 Spike 的既有回归测试。耗时只是该次共享环境记录，不是性能指标。

所有输入均为本地合成数据。本任务新增测试只进行进程内受控线程实验；完整套件中的既有 adapter 测试会启动本地 CLI 子进程和绑定 loopback 的临时 HTTP server，没有访问公网。

## 限制

- 实验只覆盖单进程、内存状态和受控线程交错；没有经过 CLI 子进程或 HTTP server 发送并发请求，因此不证明跨进程去重、adapter 端到端并发 parity、HTTP 并发服务、传输断开或网络故障下的终态唯一性。
- 截止时间由测试显式调用 `expire` 推进，没有后台计时器或自动到期调度。若无人调用 `expire`，原型不会仅因真实时间经过而超时；本实验只固定锁内先提交者优先，不比较真实事件时间戳。
- 样本固定为四个独立并发请求和六个同键调用，只覆盖测试显式构造的交错，不是性能、规模或所有线程调度均安全的证明。
- 每个上下文只组合一个主题 3 请求；没有验证多请求批次的部分失败、原子性、容量上限、排队、公平性或跨请求取消传播。
- `planned_outcome` 与 operation 返回值都是合成数据，没有真实取消、实际超时、子进程清理或外部副作用。原型也不覆盖持久化、进程重启、崩溃恢复、多实例仲裁或超时后的资源回收。
- 重复调用取得首次执行保存的响应包，响应内的 `disposition` 不会因等待或终态后重取而改写；本实验没有定义逐调用 disposition、批次执行计数与跨调用执行计数之间的长期关系。
- 同键不同请求一律作为本实验的候选冲突处理；固定序列中“新 attempt 使用新 `run_id` 但沿用幂等键”的重试策略未在本任务裁决。

## 未验证假设

- “完整请求相等”是否适合作为未来幂等指纹，以及 `deadline`、`attempt`、`planned_outcome` 等字段是否应参与比较，尚未验证或批准。
- “先提交终态者优先”和“逻辑时刻等于截止时间时允许超时提交”是否满足产品语义，仍需独立契约决策。
- 同键重试应重放旧终态、允许新 attempt、返回冲突，还是采用其他规则，仍是未决问题；本任务的冲突分支不构成重试策略结论。
- 重复调用是否应复用首次响应包，或应返回带独立 `replayed` disposition 的响应，尚未验证或批准。
- 锁、等待和复制快照能否扩展到真实 CLI/HTTP、持久存储或多实例 runner，尚未验证。

## 复现

仅运行本任务测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_03_concurrency.py' -v
```

运行该 Spike 全套测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
