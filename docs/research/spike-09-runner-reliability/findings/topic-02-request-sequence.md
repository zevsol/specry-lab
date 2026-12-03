# topic-02：固定种子请求序列

本文记录 Spike-09 任务 2.11 的可替换 Phase-0 本地合成证据。序列、标识、计划终态和重试链均为实验输入，**不是已批准的 Specry 架构、生产 API、自动重试策略或调度决策**。

## 来源与生成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:37` 要求固定种子的 request sequence 混合成功、取消、超时和重试，并可重复生成 `fixtures/mutations/topic-02.json`。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,36-52` 要求结果确定、可由本地测试重放且无外部服务副作用。
- 主题边界：`docs/research/spike-09-runner-reliability/topics/并发启动的串行与并行语义.md:27-50` 将串并行时间线列为候选契约；本任务没有扩展或验证该时间线。
- 生成器：`spikes/spike-09-runner-reliability/src/generate_topic_02_mutations.py` 使用固定种子 `90211` 和独立的 `random.Random` 实例，不读取全局随机状态、真实时钟、网络或外部模型。

生成器先建立四条逻辑请求链，再仅打乱链的顺序：

| 逻辑请求 | 计划终态链 |
| --- | --- |
| `SYNTH-T02-REQUEST-01` | `succeeded` |
| `SYNTH-T02-REQUEST-02` | `cancelled` |
| `SYNTH-T02-REQUEST-03` | `timed_out` |
| `SYNTH-T02-REQUEST-04` | `timed_out` → `succeeded` |

因此夹具固定包含 4 个逻辑请求和 5 次尝试。同一链中的尝试保持相邻且 `attempt` 从 1 递增；重试沿用 `request_id` 与 `idempotency_key`，并分配新的 `run_id`。`planned_outcome` 只是后续故障注入的计划值。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地观察，不是从其他任务转述的结果。

1. 默认生成器已创建 `spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json`。固定种子下的顺序为：请求 03 超时、请求 02 取消、请求 04 首次超时并重试成功、请求 01 成功。
2. 连续两次原地重建，重建前及每次重建后的 SHA-256 均为 `6f2e02a1f658d62defb2d908b01f8d45a5c3219af3dbc106203e4837507dcf48`，三次摘要逐字相同。
3. `python -m json.tool spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json >/dev/null` 退出码为 `0`。
4. 专项命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_02_mutations.py' -v` 实际运行 **4 项测试，0.095 秒，OK**。测试覆盖同种子重放、签入夹具逐字节匹配、四类计划行为与重试字段关系，以及两个独立生成进程的逐字节一致性。
5. 完整命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 实际运行 **59 项测试，0.722 秒，OK**，没有失败、错误或跳过。其余 55 项是当前 Spike 的既有测试，只用于回归检查，不算作本任务新增行为证据。耗时仅是该次共享环境运行记录，不是性能指标。

所有命令只使用本地合成文件和 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 限制

- 可重复性只在当前代码、固定种子和当前本地 Python 环境中验证；不声明 `random.shuffle` 在不同 Python 版本间保持相同排列。
- 本任务没有执行请求或调用 `run_batch`，没有产生串行/并行逻辑时间线，也没有观察真实取消、超时、重试、幂等或终态仲裁。
- “超时后成功”是两条预置计划记录，不证明首次尝试已停止、系统自动发起第二次尝试，或重试能够提高可靠性。
- 固定样本只有四条链，不能代表真实请求分布、失败率、并发容量或性能。

## 未验证假设

- 重试沿用逻辑请求标识和幂等键、同时使用新 `run_id`，只是候选输入约定；其与后续幂等裁决和终态唯一性的兼容性尚未验证。
- 将完整请求链作为打乱单元是否足以支持后续串行/并行故障注入尚未验证；本任务没有决定批次、模式、容量或启动顺序契约。
- 该通用请求序列能否直接用于后续 CLI/HTTP adapter parity 尚未验证，需要在对应任务中单独测试，不能由生成测试通过外推。

## 复现命令

```sh
python spikes/spike-09-runner-reliability/src/generate_topic_02_mutations.py
python -m json.tool spikes/spike-09-runner-reliability/fixtures/mutations/topic-02.json >/dev/null
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_02_mutations.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
