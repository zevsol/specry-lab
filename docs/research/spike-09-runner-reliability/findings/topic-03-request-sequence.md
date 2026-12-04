# topic-03：固定种子请求序列

本文记录 Spike-09 任务 3.11 的可替换 Phase-0 本地合成证据。序列、标识、计划终态和重试链均为实验输入，**不是已批准的 Specry 架构、生产 API、幂等裁决或自动重试策略**。

## 来源与生成契约

- 任务来源：`openspec/changes/spike-09-runner-reliability/tasks.md:58` 要求固定种子的 request sequence 混合成功、取消、超时和重试，并可重复生成 `fixtures/mutations/topic-03.json`。
- 探索契约：`openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-16,36-52` 要求结果确定、可由本地测试重放且无外部服务副作用。
- 主题边界：`docs/research/spike-09-runner-reliability/topics/幂等请求键.md:43-57` 将同键新 attempt 的裁决列为未知项；本任务只生成后续实验输入，不解决该未知项。
- 生成器：`spikes/spike-09-runner-reliability/src/generate_topic_03_mutations.py` 使用固定种子 `90311` 和独立的 `random.Random` 实例，不读取全局随机状态、真实时钟、网络或外部模型。

生成器先建立四条逻辑请求链，再仅打乱链的顺序：

| 逻辑请求 | 计划终态链 |
| --- | --- |
| `SYNTH-T03-REQUEST-01` | `succeeded` |
| `SYNTH-T03-REQUEST-02` | `cancelled` |
| `SYNTH-T03-REQUEST-03` | `timed_out` |
| `SYNTH-T03-REQUEST-04` | `timed_out` → `succeeded` |

因此夹具固定包含 4 个逻辑请求和 5 次尝试。同一链中的尝试保持相邻且 `attempt` 从 1 递增；重试沿用 `request_id` 与 `idempotency_key`，并分配新的 `run_id`。`planned_outcome` 只是后续故障注入的计划值。

## 观察结果

以下均为 2026-12-03 从仓库根目录对当前检出实际执行的本地观察，不是从其他任务转述的结果。

1. 默认生成器已创建 `spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json`。固定种子下的顺序为：请求 01 成功、请求 02 取消、请求 04 首次超时并重试成功、请求 03 超时。
2. 连续两次原地重建，重建前及每次重建后的 SHA-256 均为 `eb66d4d131d9961b39e0d1186426d0b4b0b99e40dc61dcce2c0f3de0376dd0f3`，三次摘要逐字相同。
3. `python -m json.tool spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json >/dev/null` 退出码为 `0`。
4. 专项命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_03_mutations.py' -v` 实际运行 **4 项测试，0.068 秒，OK**。测试覆盖同种子重放、签入夹具逐字节匹配、四类计划行为与重试字段关系，以及两个独立生成进程的逐字节一致性。
5. 完整命令 `python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v` 实际运行 **104 项测试，0.934 秒，OK**，没有失败、错误或跳过。其余 100 项是当前 Spike 的既有测试，只用于回归检查，不算作本任务新增行为证据。耗时仅是该次共享环境运行记录，不是性能指标。

所有命令只使用本地合成文件和 Python 标准库，没有调用外部模型、付费 API 或公网服务。

## 限制

- 可重复性只在当前代码、固定种子和当前本地 Python 环境中验证；不声明 `random.shuffle` 在不同 Python 版本间保持相同排列。
- 本任务没有执行请求或调用 `process_requests`，没有观察完全重放、同键冲突、新 attempt 执行、真实取消、实际超时或终态仲裁。
- “超时后成功”是两条预置计划记录，不证明首次尝试已停止、系统自动发起第二次尝试，或重试能够提高可靠性。
- 固定样本只有四条链，不能代表真实请求分布、失败率、并发容量或性能。

## 未验证假设

- 重试沿用逻辑请求标识和幂等键、同时使用新 `run_id`，只是候选输入约定；它与完全请求相等或逻辑字段投影策略的兼容性尚未验证。
- 同键新 attempt 应重放首次终态、重新执行还是被拒绝仍未裁决；本任务没有修改既有处理器或定义合法重试策略。
- 将完整请求链作为打乱单元是否足以支持后续幂等、并发和 CLI/HTTP adapter 实验尚未验证，不能由生成测试通过外推。

## 复现命令

```sh
python spikes/spike-09-runner-reliability/src/generate_topic_03_mutations.py
python -m json.tool spikes/spike-09-runner-reliability/fixtures/mutations/topic-03.json >/dev/null
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -p 'test_generate_topic_03_mutations.py' -v
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```
