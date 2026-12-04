# 嵌套 subflow：可重复规模阶梯

本记录仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API 或性能目标。实验使用本地合成整数图和 Python 标准库，不调用外部模型、付费 API 或公网服务。

## 实验契约

- 实现：`spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py` 生成嵌套单链，并复用 `spikes/spike-11-topology-benchmarks/src/嵌套_subflow.py` 的 `run_nested_subflow()`。
- 固定规模阶梯：1、10、100 层 subflow。外层固定为 `root(value=1) → child_0000 → after`；每层 subflow 都有两个节点和一条边，非最深层的出口节点是下一层 subflow，最深层出口是普通求和节点。
- 规模为 N 时，递归声明共 `2N+3` 个节点、`N+2` 条边和 N 个 subflow。每层的唯一输入值经入口注入、内部边和出口映射向上传递，因此全部完成的节点及外层 `after` 均输出 `1`。
- 节点、边和 subflow 按层号稳定生成，执行沿用原型的同步 FIFO。报告只记录确定性计数，不包含时间戳、随机数据或机器相关耗时。
- 机器可读结果：`docs/research/spike-11-topology-benchmarks/benchmarks/嵌套-subflow-scale.json`；`results` 数组包含三个规模，顺序与规模阶梯一致。

## 计数定义

| 字段 | 定义 |
| --- | --- |
| `subflow_depth` | 本次生成的 subflow 层数，也是规模标识 N。 |
| `declared_node_count` | 外层及全部内部图递归声明的节点总数，固定为 `2N+3`。 |
| `declared_edge_count` | 外层及全部内部图递归声明的边总数，固定为 `N+2`。 |
| `declared_subflow_count` | 生成图中递归声明的 subflow 节点数，固定为 N。 |
| `ok` | 执行是否成功；原型成功结果缺少显式 `ok` 字段时，基准规范化为 `true`。 |
| `executed_node_count` | 外层及全部嵌套结果轨迹中的节点条目总数。 |
| `executed_subflow_count` | 外层及全部嵌套结果轨迹中实际包含内部结果的 subflow 节点数。 |
| `input_read_count` | 各层实际轨迹中 `inputs` 的条目总数，不是外部 I/O 次数；注入入口本身的空 `inputs` 不计为读取。 |
| `final_output` | 外层 `after` 的最终整数值。 |

## 复现命令

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py
python spikes/spike-11-topology-benchmarks/benchmarks/bench_嵌套_subflow.py > docs/research/spike-11-topology-benchmarks/benchmarks/嵌套-subflow-scale.json
python -m json.tool docs/research/spike-11-topology-benchmarks/benchmarks/嵌套-subflow-scale.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令向标准输出打印 JSON；第二条命令保存同一机器可读报告；第三条命令解析该报告；第四条命令运行完整 Spike 测试套件。`tests/test_嵌套_subflow_benchmark.py` 断言至少三个规模、规模顺序、两次报告相等、JSON 往返、各规模递归计数以及单层 subflow 边界。

## 观察结果

**本次实际结果（2026-12-03）：** 基准脚本成功退出并输出三个规模的 JSON 结果，保存的报告通过 `python -m json.tool` 本地解析；基准专项测试共运行 **3 项**并全部通过，完整测试套件共运行 **90 项**，全部通过，结果为 **OK**。

| subflow 层数 | 声明节点数 | 声明边数 | 声明 subflow 数 | 成功 | 实际执行节点数 | 实际执行 subflow 数 | 轨迹输入条目数 | 外层最终输出 |
| ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: |
| 1 | 5 | 3 | 1 | 是 | 5 | 1 | 3 | 1 |
| 10 | 23 | 12 | 10 | 是 | 23 | 10 | 12 | 1 |
| 100 | 203 | 102 | 100 | 是 | 203 | 100 | 102 | 1 |

在这三个固定合成案例中，实际执行节点数、subflow 数和输入条目数分别等于对应的递归声明节点数、subflow 数和边数，外层最终输出均保持为根值 `1`。单层案例实际产生五个节点、三条边和一个内部出口映射，覆盖了该阶梯的最小边界。

## 限制

- 本实验只记录确定性计数，没有测量耗时、吞吐、内存或并行度，也没有设定或声称达到任何性能目标。
- 三个规模共享同一种单入口、单出口、无分支的嵌套链形状；不能外推到并列 subflow、分支汇合、真实项目分布、失败、重试、取消、背压或资源控制。
- 计数关系由生成器和当前原型共同决定，不是复杂度或扩展性测量；输入条目数也不是磁盘、网络或外部服务 I/O 次数。
- 100 层只是本次固定阶梯的最大样本，不是原型支持的最大深度；Python 递归限制、更深层图及不同运行环境均未验证。
- JSON 可重复只表示相同代码和输入下报告一致，不证明跨实现、跨 Python 版本或跨环境的性能一致。

## 未验证假设

- 以 subflow 深度作为规模维度只是本实验选择；并列 subflow 数、各层宽度、内部边密度和节点值大小是否应分别缩放仍未验证。
- 非最深层把下一层 subflow 节点作为当前内部出口，是本合成链使用的实验结构；这不决定未来产品是否允许或采用该映射方式。
- 1、10、100 的阶梯满足本次多规模计数观察，但其代表性以及更大规模的行为均未验证。
- 使用完整嵌套轨迹推导计数便于本原型复现；未来系统是否需要低开销指标、独立计数器、扁平化事件流或不同观测边界仍未决定。
