# 线性 pipeline：可重复规模阶梯

本记录仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API 或性能目标。实验使用本地合成字符串和 Python 标准库，不调用外部模型、付费 API 或公网服务。

## 实验契约

- 实现：`spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py` 生成线性阶段链，并复用 `spikes/spike-11-topology-benchmarks/src/线性_pipeline.py` 的 `run_pipeline()`。
- 固定规模阶梯：1、10、100 个阶段。第 0 阶段读取 `raw`，之后每阶段读取前一阶段的唯一输出，因此规模为 N 的链包含 N-1 条相邻依赖。
- 固定输入：`raw="x"`；每阶段追加一个字符 `.`。规模为 N 时，最终输出应包含 N+1 个字符。
- 记录确定性计数而非耗时：输出不包含时间戳、随机种子或机器相关测量，相同代码与输入可重复生成相同 JSON。
- 机器可读结果：`docs/research/spike-11-topology-benchmarks/benchmarks/线性-pipeline-scale.json`；`results` 数组包含三个规模，顺序与规模阶梯一致。

## 计数定义

| 字段 | 定义 |
| --- | --- |
| `stage_count` | 本次生成并声明的阶段数，也是规模标识。 |
| `dependency_count` | 生成链中的相邻依赖数，固定为 `stage_count - 1`。 |
| `ok` | `run_pipeline()` 返回的成功标志。 |
| `executed_stage_count` | 实际返回轨迹中的阶段条目数。 |
| `input_read_count` | 实际返回轨迹中各阶段 `inputs` 的条目总数，不是外部 I/O 次数。 |
| `output_write_count` | 实际返回轨迹中各阶段 `outputs` 的条目总数，不是外部 I/O 次数。 |
| `final_output_character_count` | 最终状态中本链最末输出值的 Python 字符串字符数。 |

## 复现命令

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py
python spikes/spike-11-topology-benchmarks/benchmarks/bench_线性_pipeline.py > docs/research/spike-11-topology-benchmarks/benchmarks/线性-pipeline-scale.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令直接向标准输出打印 JSON；第二条命令保存同一机器可读报告；第三条命令运行完整 Spike 测试套件。`tests/test_线性_pipeline_benchmark.py` 断言规模顺序、两次报告相等、JSON 往返、各规模计数以及单阶段零依赖边界。

## 观察结果

**本次实际结果（2026-12-03）：** 基准脚本成功退出并输出三个规模的 JSON 结果；完整测试套件共运行 **11 项**，全部通过，结果为 **OK**。

| 阶段数 | 相邻依赖数 | 成功 | 实际执行阶段数 | 轨迹输入条目数 | 轨迹输出条目数 | 最终输出字符数 |
| ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 是 | 1 | 1 | 1 | 2 |
| 10 | 9 | 是 | 10 | 10 | 10 | 11 |
| 100 | 99 | 是 | 100 | 100 | 100 | 101 |

在这三个固定合成案例中，实际执行阶段数、轨迹输入条目数和轨迹输出条目数均等于声明阶段数，最终输出字符数均等于阶段数加一。单阶段案例实际产生零条相邻依赖，覆盖了该规模阶梯的最小边界。

## 限制

- 本实验只记录确定性计数，没有测量耗时、吞吐、内存或复杂度，也没有设定或声称达到任何性能目标。
- 计数只描述当前字符串拼接原型及其轨迹；输入和输出条目数不是磁盘、网络或外部服务 I/O 次数。
- 样本只有 1、10、100 三个规模，操作固定为单字符追加；不能外推到真实项目分布、大型图、分支、并行、失败、重试或资源控制。
- JSON 可重复表示相同代码和输入下报告一致，不证明跨实现、跨 Python 版本或跨环境的性能一致。

## 未验证假设

- 以阶段数作为线性 pipeline 的规模维度只是本实验选择；字符串长度、阶段操作成本和状态大小是否应作为独立规模维度仍未验证。
- 1、10、100 的阶梯足以满足本次多规模计数观察，但其代表性以及更大规模的行为均未验证。
- 使用完整轨迹推导计数便于本原型复现；未来系统是否需要低开销指标、独立计数器或不同观测边界仍未决定。
