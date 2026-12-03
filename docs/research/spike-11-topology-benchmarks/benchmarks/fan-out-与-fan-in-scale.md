# fan-out 与 fan-in：可重复规模阶梯

本记录仅属于 Spike-11 的可替换 Phase-0 研究，不构成已批准的 Specry 架构、生产 API 或性能目标。实验使用本地合成整数图和 Python 标准库，不调用外部模型、付费 API 或公网服务。

## 实验契约

- 实现：`spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py` 生成 `root → {branch_0000, ...} → join` 图，并复用 `spikes/spike-11-topology-benchmarks/src/fan_out_与_fan_in.py` 的 `run_fan_out_fan_in()`。
- 固定规模阶梯：1、10、100 个分支。规模为 N 时，图包含一个静态值根节点、N 个分支节点和一个汇合节点，共 N+2 个节点；root 到各分支有 N 条边，各分支到 join 有 N 条边，共 2N 条边。
- 固定输入：`root.value=1`。每个分支对唯一前驱求和，因此输出 1；join 对 N 个直接前驱求和，因此输出 N。
- 节点和边按分支编号稳定生成，执行沿用原型的 FIFO 顺序。报告只记录确定性计数，不包含时间戳、随机数据或机器相关耗时。
- 机器可读结果：`docs/research/spike-11-topology-benchmarks/benchmarks/fan-out-与-fan-in-scale.json`；`results` 数组包含三个规模，顺序与规模阶梯一致。

## 计数定义

| 字段 | 定义 |
| --- | --- |
| `branch_count` | 本次生成的分支数，也是规模标识 N。 |
| `node_count` | 图中声明的节点总数，固定为 N+2。 |
| `edge_count` | 图中声明的边总数，固定为 2N。 |
| `root_fan_out_count` | 声明边中 source 为 root 的边数。 |
| `join_fan_in_count` | 声明边中 target 为 join 的边数。 |
| `ok` | 执行是否成功；原型成功结果缺少显式 `ok` 字段时，基准规范化为 `true`。 |
| `executed_node_count` | 实际返回轨迹中的节点条目数。 |
| `input_read_count` | 实际返回轨迹中各节点 `inputs` 的条目总数，不是外部 I/O 次数。 |
| `join_output` | join 的最终整数值。 |

## 复现命令

从仓库根目录运行：

```bash
python spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py
python spikes/spike-11-topology-benchmarks/benchmarks/bench_fan_out_与_fan_in.py > docs/research/spike-11-topology-benchmarks/benchmarks/fan-out-与-fan-in-scale.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

第一条命令向标准输出打印 JSON；第二条命令保存同一机器可读报告；第三条命令运行完整 Spike 测试套件。`tests/test_fan_out_与_fan_in_benchmark.py` 断言规模顺序、两次报告相等、JSON 往返、各规模计数以及单分支边界。

## 观察结果

**本次实际结果（2026-12-03）：** 基准脚本成功退出并输出三个规模的 JSON 结果；完整测试套件共运行 **51 项**，全部通过，结果为 **OK**。

| 分支数 | 节点数 | 边数 | root 扇出数 | join 扇入数 | 成功 | 实际执行节点数 | 轨迹输入条目数 | join 输出 |
| ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |
| 1 | 3 | 2 | 1 | 1 | 是 | 3 | 2 | 1 |
| 10 | 12 | 20 | 10 | 10 | 是 | 12 | 20 | 10 |
| 100 | 102 | 200 | 100 | 100 | 是 | 102 | 200 | 100 |

在这三个固定合成案例中，实际执行节点数等于声明节点数，root 扇出数和 join 扇入数均等于分支数，join 输出也等于分支数。单分支案例实际产生三个节点、两条边和一次汇合输入，覆盖了该阶梯的最小边界。

## 限制

- 本实验只记录确定性计数，没有测量耗时、吞吐、内存或并行度，也没有设定或声称达到任何性能目标。
- 三个规模共享同一种 root—branches—join 形状、静态整数和求和语义；不能外推到真实项目分布、其他拓扑、失败、重试、取消、背压或资源控制。
- 计数关系由生成器和当前原型共同决定，不是复杂度或扩展性测量；输入条目数也不是磁盘、网络或外部服务 I/O 次数。
- JSON 可重复只表示相同代码和输入下报告一致，不证明跨实现、跨 Python 版本或跨环境的性能一致。

## 未验证假设

- 以分支数同时作为 fan-out 和 fan-in 的规模维度只是本实验选择；独立扇出、独立扇入、图深度和节点值大小是否应分别缩放仍未验证。
- 1、10、100 的阶梯满足本次多规模计数观察，但其代表性以及更大规模的行为均未验证。
- 使用完整轨迹推导计数便于本原型复现；未来系统是否需要低开销指标、独立计数器或不同观测边界仍未决定。
