# topic-01：并发、截止时间与重复幂等键边界

本文只记录 Spike-09 任务 1.13 的可替换 Phase-0 合成实验，不批准 Specry 的生产 runner、并发模型、截止时间规则、幂等存储或重试架构。

## 实验入口与候选契约

- 实现：`spikes/spike-09-runner-reliability/src/topic_01_concurrency.py`；测试：`spikes/spike-09-runner-reliability/tests/test_topic_01_concurrency.py`。
- `ConcurrentTopic01Runner` 在单进程内按 `idempotency_key` 保存独立请求上下文。每个上下文保留完整合成请求、响应、当前终态和终态提交历史；快照及响应在边界上复制，避免调用方修改已保存结果。
- 完全相同的同键调用共享一个执行及响应；在终态前到达的重复调用等待，终态后到达的重复调用直接重放。键相同但完整请求不同的候选冲突响应为 `IDEMPOTENCY_KEY_CONFLICT`，不得执行第二个 operation 或覆盖原上下文。
- `execute` 的 operation 只产生合成终态事件。`expire(key, now)` 使用显式整数时刻：仅在未终止且 `now >= deadline` 时提交 `timeout`。终态提交由条件变量的同一把锁保护，先提交者固定终态，后续完成或过期只重放已有响应。
- 测试使用 `Barrier` 和 `Event` 控制线程交错，不使用 sleep、真实计时器、网络服务、外部模型或付费 API。

## 观察结果

以下均为当前检出的本地动态观察，不是对真实 Specry runner 的观察。

1. 四个不同键的请求同时进入 operation，分别提交 `succeed`、`cancel`、`timeout`、`fail`。响应中的 `run_id`、事件和终态均与各自输入一致；四个快照各自只有一条对应终态历史。修改一个调用方收到的响应后，内部快照仍保留原 `run_id`。
2. 六个并发调用使用完全相同的请求和幂等键，operation 实际执行一次，六个响应值相等。终态后的再次调用没有执行新 operation；同键但不同 `run_id` 的调用返回冲突，原请求、响应及唯一终态均未变化。
3. 对 `deadline = 5` 的阻塞请求，`expire(now = 4)` 不提交终态，`expire(now = 5)` 提交 `timed_out`。随后释放的 `succeed` 完成不能覆盖超时，完成调用与过期调用得到相同响应，重复过期仍只有一条 `timed_out` 历史。
4. 另一请求先提交 `succeeded` 后，再调用截止时刻的 `expire` 只重放成功响应，终态历史保持仅一条 `succeeded`。该案例固定的是“完成先提交、过期后提交”的顺序，不声称测量了真实完成时间。
5. 开发中首次运行新增测试时，重复键案例因测试把首个响应与自身作对象身份比较而失败；修正该测试循环后，新增 5 个测试全部通过。这个失败没有暴露原型行为回归。
6. 最终在仓库根目录运行指定命令：

   ```sh
   python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
   ```

   实际结果为 **Ran 30 tests，OK**，无失败、错误或跳过；其中本任务新增 5 个测试，既有 25 个测试继续通过。

## 限制

- 实验只覆盖单进程、内存状态和受控线程交错；没有经过 CLI 子进程或 HTTP server 发送并发请求，因此不证明跨进程去重、HTTP 并发服务、传输断开或 adapter 端到端终态唯一性。
- 截止时间由测试显式调用 `expire` 推进，没有后台计时器或自动到期调度。若无人调用 `expire`，原型不会仅因真实时间经过而超时；本实验也不比较事件时间戳，只固定锁内先提交者优先。
- 样本固定为四个独立并发请求和六个同键调用，不是性能或规模证据，也不能排除所有线程调度交错下的事故。
- 原型不覆盖持久化、进程重启、崩溃恢复、多实例仲裁、真实子进程取消、超时后的资源回收或操作异常分类。
- 同键不同请求一律作为本实验的候选冲突处理；固定序列中“新 attempt 使用新 `run_id` 但沿用幂等键”的真实重试策略未在本任务裁决。

## 未验证假设

- “完整请求相等”是否适合作为未来幂等指纹，以及应包含哪些字段，尚未验证或批准。
- “先提交终态者优先”和“合成时刻等于截止时间时允许超时提交”是否满足产品语义，仍需独立契约决策；它们不是从现有仓库实现推出的事实。
- 同键重试应重放旧终态、允许新 attempt，还是采用其他规则，仍是未决问题；本任务的冲突分支不构成重试策略结论。
- 锁、等待和复制快照能否扩展到真实 CLI/HTTP、持久存储或多实例 runner，尚未验证。

## 复现

仅运行本任务测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_topic_01_concurrency.py' -v
```

运行该 Spike 全套测试：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
