# topic-02：并发、截止时间与重复幂等键边界

本文只记录 Spike-09 任务 2.13 的可替换 Phase-0 本地合成实验，不批准 Specry 的生产 runner、并发模型、截止时间规则、幂等存储、重试策略或 API。

## 来源与合成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:39` 要求加入并发请求、截止时间竞态和重复 `idempotency_key` 边界，并验证请求上下文隔离和终态唯一。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,27-52` 要求合成结果可复现、证据边界可见、测试可本地运行且没有外部副作用。
- 既有主题入口：`spikes/spike-09-runner-reliability/src/并发启动的串行与并行语义.py` 的 `run_batch` 只提供离散逻辑时间线；`src/topic_02_adapter.py` 提供既有响应包装。本任务没有改变这两个文件的输入或输出契约。
- 新增实验入口：`src/topic_02_concurrency.py` 的 `ConcurrentTopic02Runner`；专项测试为 `tests/test_topic_02_concurrency.py`。

每个合成请求包含 `request_id`、`run_id`、`idempotency_key`、整数 `deadline` 和 `duration_ticks`。`execute(request, operation)` 深拷贝请求后以幂等键定位上下文；operation 只返回 `succeeded`、`cancelled`、`timed_out` 或 `failed` 中的一个合成终态。响应复用主题 2 的单请求 `parallel` 批次结构，并由本实验设置该 run 的终态；超时的逻辑 `finished_at` 固定为请求 deadline，其余终态使用 `duration_ticks`。

完全相同的同键调用共享一次执行：执行中到达的调用等待，终态后到达的调用重放响应。键相同但完整请求不同的调用返回 `IDEMPOTENCY_KEY_CONFLICT`，不得执行新 operation 或覆盖原上下文。`expire(key, now)` 由测试显式推进逻辑时间，只在尚未终止且 `now >= deadline` 时提交 `timed_out`。所有提交由同一个条件锁保护；已提交终态不可替换，快照和响应在边界上复制。

测试用 `Barrier` 和 `Event` 固定线程交错，不使用 sleep、真实计时器、随机数、外部模型、付费 API 或公网服务。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地动态观察，不是对真实 Specry runner 的观察。

1. 四个不同幂等键的请求同时进入 operation，分别提交 `succeeded`、`cancelled`、`timed_out` 和 `failed`。各响应只包含自己的 `request_id`、`run_id`、逻辑完成时刻和终态；四个保存的请求上下文互不相同，各自终态历史恰好一项。修改一个调用方收到的响应后，内部快照仍保留原 `run_id`。
2. 六个并发调用使用完全相同的请求和幂等键，operation 实际执行一次，六个响应值相等但不是同一个可变响应对象。终态后的再次调用没有执行新 operation。同键但不同 `run_id` 的调用返回冲突，原请求、响应及唯一 `succeeded` 终态均未变化。
3. 对 `deadline = 5` 的阻塞请求，`expire(now = 4)` 不提交终态，`expire(now = 5)` 提交 `timed_out`，其逻辑完成时刻为 5。随后释放的 `succeeded` 完成不能覆盖超时，完成调用与过期调用得到相同响应；再次过期仍只有一条 `timed_out` 历史。
4. 另一请求先提交 `succeeded` 后，再在截止时刻调用 `expire`，只重放成功响应，终态历史保持仅一条 `succeeded`。该案例固定锁内提交顺序，不声称测量真实完成时间。
5. operation 抛出本地合成异常或返回非终态值时，未提交上下文被清理；随后使用同一请求的合法 operation 可以提交且只提交一次 `succeeded`。
6. 专项命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_02_concurrency.py' -v` 实际运行 **6 项测试，0.003 秒，OK**。
7. 指定完整命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 最终实际运行 **68 项测试，0.845 秒，OK**，没有失败、错误或跳过；其中本任务新增 6 项，其余 62 项为当前 Spike 的既有回归测试。耗时只是该次共享环境记录，不是性能指标。

所有输入均为本地合成数据。完整套件中的既有 adapter 测试会启动本地 CLI 子进程和绑定 loopback 的临时 HTTP server；本任务新增测试本身只进行进程内受控线程实验，没有访问公网。

## 限制

- 实验只覆盖单进程、内存状态和受控线程交错；没有经过 CLI 子进程或 HTTP server 发送并发请求，因此不证明跨进程去重、adapter 端到端并发 parity、HTTP 并发服务、传输断开或网络故障下的终态唯一性。
- 截止时间由测试显式调用 `expire` 推进，没有后台计时器或自动到期调度。若无人调用 `expire`，原型不会仅因真实时间经过而超时；本实验只固定锁内先提交者优先，不比较真实事件时间戳。
- 样本固定为四个独立并发请求和六个同键调用，不是性能、规模或所有线程交错均安全的证明。
- 每个上下文只组合一个主题 2 run；没有验证多 run 批次的部分失败、原子性、容量上限、排队、公平性或跨请求取消传播。
- 原型不覆盖持久化、进程重启、崩溃恢复、多实例仲裁、真实子进程清理、超时后的资源回收或操作异常分类。
- 同键不同请求一律作为本实验的候选冲突处理；固定序列中“新 attempt 使用新 `run_id` 但沿用幂等键”的重试策略未在本任务裁决。

## 未验证假设

- “完整请求相等”是否适合作为未来幂等指纹，以及应包含哪些字段，尚未验证或批准。
- “先提交终态者优先”和“逻辑时刻等于截止时间时允许超时提交”是否满足产品语义，仍需独立契约决策。
- 同键重试应重放旧终态、允许新 attempt，还是采用其他规则，仍是未决问题；本任务的冲突分支不构成重试策略结论。
- 将主题 2 的单 run 批次响应用于并发上下文是否适合未来调用方尚未验证；这不构成对现有 `run_batch` 或 adapter 契约的扩展批准。
- 锁、等待和复制快照能否扩展到真实 CLI/HTTP、持久存储或多实例 runner，尚未验证。

## 复现

仅运行本任务测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_02_concurrency.py' -v
```

运行该 Spike 全套测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
