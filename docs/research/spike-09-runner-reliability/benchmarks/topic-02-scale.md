# topic-02：10、100、1000 本地请求规模模拟

本文只记录 Spike-09 任务 2.15 的可替换 Phase-0 合成实验，不是已批准的 Specry 架构、生产 runner、队列设计、失败分类、重试语义或容量结论。

## 实验入口与口径

- 基准：`spikes/spike-09-runner-reliability/benchmarks/topic-02-scale.py`。
- 输入：`spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json`，默认按其中五个固定请求尝试的顺序循环复制并截断到目标规模。
- 执行：每个 attempt 使用独立的 `ConcurrentTopic02Runner` 同步调用一次 `execute`，由本地 operation 返回该 attempt 的 `planned_outcome`。`deadline` 和 `duration_ticks` 都固定为一个离散合成 tick；没有真实计时器、网络、外部模型或付费 API。
- 隔离：每个 attempt 使用新的 runner，因此重复 ID、重试记录和重复幂等键不会跨 attempt 重放或冲突。第二个 attempt 只是夹具中的另一条独立输入，不是第一次超时触发的自动恢复。
- 排队：每档先把全部请求放入本地 `deque`，再由单消费者按 FIFO 逐个取出。JSON 中的 `enqueued`、`dequeued`、`max_depth` 和 `remaining` 分别是入队数、出队数、构造出的最大深度和结束时的剩余数。
- 计数：`request_count` 是本地请求 attempt 数，不是去重后的逻辑请求数；`counts.terminal` 是成功、取消、通用失败和超时终态之和。
- 失败：本实验只把 `timed_out`、`failed` 和 `rejected` 纳入 `failures`；`cancelled` 单独计数，不解释为失败。每条 `failures.results` 记录 `sequence`、`request_id`、`run_id`、`attempt`、`outcome` 和 `error_code`。

## 观察结果

2026-12-03 实际运行默认命令后，stdout 输出 JSON，并将同一内容保存到 `spikes/spike-09-runner-reliability/benchmarks/results/topic-02-scale.json`。`python -m json.tool` 校验该文件退出码为 `0`。三档结果均为当前本地合成运行观察，不是真实 runner 的可靠性或性能测量。

| 请求 attempt 数 | 成功 | 取消 | 超时 | 通用失败 / 拒绝 | 终态 | 入队 / 出队 / 最大深度 / 剩余 | 失败数（失败明细数） |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 4 | 2 | 4 | 0 / 0 | 10 | 10 / 10 / 10 / 0 | 4（4） |
| 100 | 40 | 20 | 40 | 0 / 0 | 100 | 100 / 100 / 100 / 0 | 40（40） |
| 1000 | 400 | 200 | 400 | 0 / 0 | 1000 | 1000 / 1000 / 1000 / 0 | 400（400） |

三档失败均且仅为 `timed_out`，所以 `failures.by_outcome` 分别为 `{"timed_out": 4}`、`{"timed_out": 40}` 和 `{"timed_out": 400}`。所有失败明细的 `error_code` 均为 `null`，因为这里的超时是已接受的计划终态，不是 adapter 拒绝。失败明细保留固定夹具中的请求标识和 attempt；计划成功的第二个 attempt 没有被计为第一次超时的自动恢复。

本地实际验证结果：

- 仅运行新增测试：`Ran 6 tests in 0.081s`，`OK`。
- 运行该 Spike 全套测试：`Ran 74 tests in 0.936s`，`OK`，无失败、错误或跳过。
- 新增测试覆盖默认规模、精确计数、队列守恒、失败身份与明细、非完整夹具周期、重复运行确定性、非法规模，以及命令行 stdout 的 JSON 可解析性。

上述耗时只是该次本地共享环境的测试报告，不是基准性能指标或门槛。

## 本地复现

从仓库根目录执行：

```sh
python spikes/spike-09-runner-reliability/benchmarks/topic-02-scale.py \
  --output spikes/spike-09-runner-reliability/benchmarks/results/topic-02-scale.json
python -m json.tool spikes/spike-09-runner-reliability/benchmarks/results/topic-02-scale.json >/dev/null
python -m unittest discover -s spikes/spike-09-runner-reliability/tests \
  -p 'test_topic_02_scale.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

不需要保存结果时可省略 `--output`；stdout 始终是完整 JSON。可用 `--scales` 指定其他非空、严格递增的正整数阶梯。基准及新增测试只使用本地合成数据和 Python 标准库，不调用外部模型、付费 API 或公网服务。

## 限制

- 本实验是同步、单进程、纯数据故障注入，不经过 CLI stdin/stdout、HTTP server 或真实本地命令；虽然复用了并发运行器，但没有并发调用它，规模只表示 attempt 调用次数。
- 每个 attempt 使用独立 runner，因此本实验不测试跨请求状态、幂等去重、同键冲突、终态竞态、自动重试或恢复，也没有验证任务 2.14 中尚未解决的跨 attempt 幂等约定。
- 所有请求预先入队且只有一个消费者，因此最大深度等于请求数是实验构造结果，不是生产排队、等待时间、吞吐、并发度或资源上限。
- 固定五请求模式循环重复，失败分布完全来自合成夹具；10、100、1000 都是完整周期，不能据此估计真实失败率、恢复概率或扩展规律。
- `timed_out` 由 operation 直接注入，一个合成 tick 不表示真实超时；输出没有耗时或性能阈值，计数一致不证明真实 runner 的可靠性。

## 未验证假设

- 把夹具中的每个 attempt 作为相互隔离的本地请求，是否适合未来 runner 的规模实验，尚未验证。
- 将超时和通用失败纳入失败、但将显式取消排除，只是本实验的报告口径，不是已批准的 Specry 失败分类。
- 当前 FIFO 指标能否映射到未来有界队列、多消费者或 CLI/HTTP 端到端排队语义，尚未验证。
- 固定请求混合比例是否具有代表性，以及新增规模是否应覆盖非完整夹具周期，仍需后续独立实验决定。
- 独立 runner 的实验隔离是否会掩盖真实重复幂等键、重试或共享资源问题，尚未由端到端场景验证。
