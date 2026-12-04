# runner 状态转换表：可重复规模阶梯

本文只记录 Spike-09 任务 1.9 的可替换 Phase-0 本地合成基准，不是已批准的 Specry 架构、生产 API、性能预算或容量规划。

## 实验设置

- 被测对象：`spikes/spike-09-runner-reliability/src/runner_状态转换表.py` 中的进程内纯数据函数 `transition`。
- 输入来源：`spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-comparison.json` 的六个固定合成案例；结果 JSON 同时记录夹具路径、标识和 SHA-256。
- 请求生成：按夹具顺序循环复制输入字典，截断到目标规模。每次转换相互独立，不把前一次输出作为下一次输入，因此本实验不是请求生命周期序列或并发测试。
- 默认规模：每次迭代分别调用 `100`、`1000`、`10000` 次；每档重复三次。可通过 `--scales` 和 `--repetitions` 重放其他严格递增的正整数阶梯。
- 计时范围：使用 `time.perf_counter_ns()` 包住每档每轮的转换调用列表；不含夹具读取、请求生成和 JSON 序列化。
- 计数范围：每轮记录接受数、拒绝数、接受且进入终态的数量、诊断总数，以及 `to_state` 分布。计数用于核对不同规模和重复轮次是否处理同一固定输入模式。
- 未设置耗时、吞吐量、内存或扩展性通过阈值；测试只断言结构和确定性计数，不断言性能目标。

## 观察结果

实际执行默认命令后，得到机器可读文件 `spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json`，其中包含三个规模和每档三个迭代。下表数值均直接摘自该文件；耗时保留原始纳秒，未换算为性能评分。

| 每轮转换调用数 | 每轮接受 / 拒绝 | 每轮接受且终态 | 每轮诊断数 | 三轮 `elapsed_ns` |
| ---: | ---: | ---: | ---: | --- |
| 100 | 33 / 67 | 17 | 99 | 183006、184989、105820 |
| 1000 | 333 / 667 | 167 | 999 | 1266421、1434675、1002052 |
| 10000 | 3333 / 6667 | 1667 | 9999 | 14040436、18754579、13319689 |

三轮内的对应计数完全相同。各档 `to_state` 分布也保存在 JSON 中：100 次档为 `paused=16`、`queued=17`、`running=33`、`succeeded=34`；1000 次档为 `166/167/333/334`；10000 次档为 `1666/1667/3333/3334`，顺序同前。这里只报告观测值，不根据三档样本推断复杂度、线性扩展或稳定吞吐量。

本次运行与验证的实际结果：

- 默认基准脚本退出码为 `0`，同时向 stdout 输出 JSON，并通过 `--output` 保存同一内容。
- `python -m json.tool spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json >/dev/null` 退出码为 `0`。
- `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 实际执行 **17 个测试**，结果为 **OK**。新增测试覆盖默认三档配置、完整与部分夹具周期的精确计数、重复轮次计数一致性、非法阶梯与重复次数，以及 CLI 的三档 JSON 输出。
- 全部输入和实现均为本地合成材料；没有调用外部模型、付费 API 或公网服务。

## 本地重放

从仓库根目录执行：

```sh
python spikes/spike-09-runner-reliability/benchmarks/bench_runner_状态转换表.py \
  --output spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json
python -m json.tool spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json >/dev/null
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

重放会重新测量并覆盖结果文件，因此耗时值可以变化；确定性验收依据是规模、输入模式及计数，而不是要求纳秒耗时逐值相同。若只需查看机器可读结果而不保存，可省略 `--output`。

## 限制

- 样本仅为六个固定案例的循环重复，100、1000、10000 表示函数调用数，不表示真实项目数、并发 runner 数或持续时间。
- 三轮观测没有预热、CPU 隔离、垃圾回收控制或统计显著性分析；单次共享环境中的耗时不可用于跨机器比较，也不足以证明随规模变化的规律。
- 计时只覆盖当前 Python 进程内转换，不覆盖 CLI/HTTP 传输、序列化、队列、持久化、子进程、取消传播、崩溃恢复或资源回收。
- 固定案例含重复 `run_id`，但每轮都只是独立纯函数调用；该设计没有测试重复标识、幂等、事件顺序、状态持久化或终态竞态。
- 计数一致只说明当前实现对这些确定性输入给出相同分类，不证明真实 runner 的正确性或可靠性。

## 未验证假设

- 六个案例的混合比例是否有代表性，以及它能否作为未来真实负载的替代分布，尚未验证。
- 增加独立转换调用数是否是未来 runner 容量研究的有效规模维度，尚未验证；本任务只用它建立可重复实验阶梯。
- `perf_counter_ns` 的当前读数能否与未来受控环境中的测量直接比较，尚未验证。
- 当前纯数据原型与未来 CLI/HTTP adapter 共用逻辑时，计数和耗时特征是否仍成立，需要后续 parity 或端到端实验验证。
