# topic-01：10、100、1000 本地请求规模模拟

本文只记录 Spike-09 任务 1.15 的可替换 Phase-0 合成实验，不是已批准的 Specry 架构、生产 runner、队列设计、失败分类或容量结论。

## 实验入口与口径

- 基准：`spikes/spike-09-runner-reliability/benchmarks/topic-01-scale.py`。
- 输入：`spikes/spike-09-runner-reliability/fixtures/mutations/topic-01.json`，默认按其中五个固定请求尝试的顺序循环复制并截断到目标规模。
- 执行：每个尝试独立调用现有 `topic_01_adapter.handle_request`，从 `running` 状态注入 `succeed`、`cancel` 或 `timeout`；没有网络、外部模型、付费 API、子进程或真实计时器。
- 排队：每档先把全部请求放入本地 `deque`，再由单消费者按 FIFO 逐个取出。JSON 中的 `enqueued`、`dequeued`、`max_depth` 和 `remaining` 分别是入队数、出队数、构造出的最大深度和结束时的剩余数。
- 计数：`request_count` 是本地请求尝试调用数，不是去重后的逻辑请求数；`counts.terminal` 是成功、取消、通用失败和超时终态之和。夹具中的第二次 attempt 只作为独立记录重放，不触发自动重试或幂等裁决。
- 失败：本实验只把 `timed_out`、`failed` 和 `rejected` 纳入 `failures`；`cancelled` 单独计数，不解释为失败。每条 `failures.results` 记录 `sequence`、`request_id`、`run_id`、`attempt`、`outcome` 和 `error_code`。

## 观察结果

实际运行默认命令后，stdout 输出 JSON，并将同一内容保存到 `spikes/spike-09-runner-reliability/benchmarks/results/topic-01-scale.json`。`python -m json.tool` 校验该文件退出码为 `0`。三档结果如下；均为当前本地合成运行观察，不是真实 runner 的可靠性或性能测量。

| 请求尝试数 | 成功 | 取消 | 超时 | 通用失败 / 拒绝 | 终态 | 入队 / 出队 / 最大深度 / 剩余 | 失败数（失败明细数） |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 4 | 2 | 4 | 0 / 0 | 10 | 10 / 10 / 10 / 0 | 4（4） |
| 100 | 40 | 20 | 40 | 0 / 0 | 100 | 100 / 100 / 100 / 0 | 40（40） |
| 1000 | 400 | 200 | 400 | 0 / 0 | 1000 | 1000 / 1000 / 1000 / 0 | 400（400） |

三档失败均且仅为 `timed_out`，所以 `failures.by_outcome` 分别为 `{"timed_out": 4}`、`{"timed_out": 40}` 和 `{"timed_out": 400}`。失败明细保留固定夹具中的请求标识和 attempt；第二个 attempt 的计划成功没有被计为第一次超时的自动恢复。

本地实际验证结果：

- 仅运行新增测试：`Ran 6 tests`，`OK`。
- 运行该 Spike 全套测试：`Ran 36 tests`，`OK`，无失败、错误或跳过。
- 新增测试覆盖默认规模、精确计数、队列守恒、失败身份与明细、部分夹具周期、重复运行确定性、非法规模，以及命令行 stdout 的 JSON 可解析性。

## 本地复现

从仓库根目录执行：

```sh
python spikes/spike-09-runner-reliability/benchmarks/topic-01-scale.py \
  --output spikes/spike-09-runner-reliability/benchmarks/results/topic-01-scale.json
python -m json.tool spikes/spike-09-runner-reliability/benchmarks/results/topic-01-scale.json >/dev/null
python -m unittest discover -s spikes/spike-09-runner-reliability/tests \
  -p 'test_topic_01_scale.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

不需要保存结果时可省略 `--output`；stdout 始终是完整 JSON。可用 `--scales` 指定其他非空、严格递增的正整数阶梯。

## 限制

- 本实验是同步、单进程、纯数据转换，不经过 CLI stdin/stdout、HTTP server、并发 runner 或真实本地命令；规模只表示调用次数。
- 所有请求预先入队且只有一个消费者，因此最大深度等于请求数是实验构造结果，不是观察到的生产排队、等待时间、吞吐、并发度或资源上限。
- 固定五请求模式循环重复，ID 和幂等键也会重复，但每次调用相互独立；本实验不测试持久化、跨请求状态、幂等去重、自动重试或终态竞态。
- 失败分布完全来自合成夹具；10、100、1000 都是五个请求的完整周期，不能据此估计真实失败率、恢复概率或扩展规律。
- 输出没有耗时或性能阈值；计数一致只证明当前确定性输入和实现产生一致分类，不证明真实 runner 的可靠性。

## 未验证假设

- 把夹具中的每次 attempt 作为独立本地请求，是否适合未来 runner 的规模实验，尚未验证。
- 将超时和通用失败纳入失败、但将显式取消排除，只是本实验的报告口径，不是已批准的 Specry 失败分类。
- 当前 FIFO 指标能否映射到未来有界队列、多消费者或 CLI/HTTP 端到端排队语义，尚未验证。
- 固定请求混合比例是否具有代表性，以及新增规模是否应覆盖非完整夹具周期，仍需后续独立实验决定。
