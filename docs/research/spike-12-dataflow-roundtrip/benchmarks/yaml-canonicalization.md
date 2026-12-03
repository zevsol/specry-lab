# YAML canonicalization：固定规模阶梯基准

本文仅对应任务 1.9，记录可替换的 Phase-0 合成实验，不是已批准的 Specry 架构、生产 API 或性能承诺。

## 可重复方法

`spikes/spike-12-dataflow-roundtrip/benchmarks/bench_yaml_canonicalization.py` 用本地代码生成同一结构的合成节点列表，固定规模为 10、100、1000 个节点。每个规模调用 `canonicalize()` 3 次，以 `time.perf_counter_ns()` 测量这 3 次调用的总耗时，并将节点数、调用计数、总耗时及输入/输出字节数和行数作为 JSON 写到 stdout。输入生成在计时区间之外，没有网络、外部模型或付费 API 调用。

从仓库根目录重放：

```bash
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/benchmarks/bench_yaml_canonicalization.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

## 本次合成观察

2026-12-03 在本地 Python 3.14.4、PyYAML 6.0.3 环境实际运行基准，退出码为 0，stdout 如下。`elapsed_nanoseconds` 是对应规模 3 次 canonicalization 的总耗时，不是单次均值。

```json
{
  "benchmark": "yaml-canonicalization",
  "synthetic_input": "reversed-key-node-list",
  "scale_unit": "nodes",
  "timer": "time.perf_counter_ns",
  "results": [
    {
      "node_count": 10,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 6878200,
      "input_bytes": 687,
      "input_lines": 41,
      "output_bytes": 607,
      "output_lines": 41
    },
    {
      "node_count": 100,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 58110850,
      "input_bytes": 6897,
      "input_lines": 401,
      "output_bytes": 6097,
      "output_lines": 401
    },
    {
      "node_count": 1000,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 577266858,
      "input_bytes": 69897,
      "input_lines": 4001,
      "output_bytes": 61897,
      "output_lines": 4001
    }
  ]
}
```

同次验证中，完整 `unittest` discovery 实际运行 14 项测试，结果为 `OK`。其中基准测试覆盖固定递增阶梯、JSON 可序列化、计数与耗时字段、非计时字段的重复运行一致性、空规模及负规模拒绝。本实验没有设定或通过任何性能阈值。

## 限制

- 上述纳秒数值只是一次本地运行的观测，不是确定性输出；可重复的是输入生成、规模阶梯、调用计数和测量方法，不是逐次相同的耗时。
- 每个规模只有一组 3 次调用，没有预热、独立重复批次、统计离散度或对照实现，不能据此建立性能目标、回归门槛或复杂度结论。
- 输入是单一形状的平坦合成节点列表，不代表真实数据流文档的嵌套、标量、别名或错误分布；结果不能外推到其他硬件、Python/PyYAML 版本或生产负载。
- 基准只覆盖成功 canonicalization，不测量无效输入诊断、跨格式往返或内存使用。

## 未验证假设

- 假设节点数可作为后续数据流实验的一个规模维度；它与真实项目复杂度或用户可感知成本的关系尚未验证。
- 假设每档 3 次调用足以提供初步观察；是否足以支持未来的性能比较尚未验证，本任务不作此声明。
- 假设当前合成节点形状适合后续复用；其代表性仍需独立研究，本实验不批准任何长期 Specry 设计。
