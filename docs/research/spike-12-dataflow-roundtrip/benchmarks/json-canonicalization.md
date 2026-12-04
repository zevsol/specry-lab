# JSON canonicalization：固定规模阶梯基准

本文仅对应任务 2.9，记录可替换的 Phase-0 合成实验，不是已批准的 Specry 架构、生产 API 或性能承诺。

## 可重复方法

`spikes/spike-12-dataflow-roundtrip/benchmarks/bench_json_canonicalization.py` 用本地代码生成同一结构的合成 JSON 节点列表，固定规模为 10、100、1000 个节点。每个节点含 `z`、`id`、`label`、`enabled` 四个字段，其中 `label` 含可读 Unicode；节点及 array 顺序固定。每个规模调用现有 `canonicalize()` 3 次，测量范围包含 JSON 解析、重复 key 扫描和 canonical 文本输出。脚本以 `time.perf_counter_ns()` 测量这 3 次调用的总耗时，并将节点数、调用计数、总耗时及输入/输出字节数和行数作为 JSON 写到 stdout。输入生成在计时区间之外，没有网络、外部模型或付费 API 调用。

从仓库根目录重放：

```bash
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-12-dataflow-roundtrip/benchmarks/bench_json_canonicalization.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

## 本次合成观察

2026-12-03 在本地 Python 3.14.4 环境实际运行基准，退出码为 0，stdout 如下。`elapsed_nanoseconds` 是对应规模 3 次 canonicalization 的总耗时，不是单次均值。

```json
{
  "benchmark": "json-canonicalization",
  "synthetic_input": "reversed-key-node-list",
  "scale_unit": "nodes",
  "timer": "time.perf_counter_ns",
  "results": [
    {
      "node_count": 10,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 368045,
      "input_bytes": 1060,
      "input_lines": 64,
      "output_bytes": 632,
      "output_lines": 1
    },
    {
      "node_count": 100,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 2554892,
      "input_bytes": 10510,
      "input_lines": 604,
      "output_bytes": 6302,
      "output_lines": 1
    },
    {
      "node_count": 1000,
      "canonicalization_count": 3,
      "elapsed_nanoseconds": 25351141,
      "input_bytes": 105910,
      "input_lines": 6004,
      "output_bytes": 63902,
      "output_lines": 1
    }
  ]
}
```

同次验证中，完整 `unittest` discovery 实际运行 52 项测试，耗时 0.071 秒，结果为 `OK`。其中新增基准测试覆盖固定递增阶梯、JSON 可序列化、计数与耗时字段、非计时字段的重复运行一致性、合成 JSON 的节点顺序、空规模及负规模拒绝。本实验没有设定或通过任何性能阈值。

## 限制

- 上述纳秒数值只是一次本地运行的观测，不是确定性输出；可重复的是输入生成、规模阶梯、调用计数和测量方法，不是逐次相同的耗时。
- 每个规模只有一组 3 次调用，没有预热、独立重复批次、统计离散度或对照实现，不能据此建立性能目标、回归门槛或复杂度结论。
- 输入是单一形状的平坦合成节点列表，不代表真实数据流文档的嵌套、标量、数值或错误分布；结果不能外推到其他硬件、Python 版本或生产负载。
- 基准只覆盖成功 canonicalization，不测量无效输入诊断、跨格式往返或内存使用；计时也包含重复 key 扫描，不能单独解释为 `json.dumps()` 的耗时。

## 未验证假设

- 假设节点数可作为后续数据流实验的一个规模维度；它与真实项目复杂度或用户可感知成本的关系尚未验证。
- 假设每档 3 次调用足以提供初步观察；是否足以支持未来的性能比较尚未验证，本任务不作此声明。
- 假设当前合成节点形状适合后续复用；其代表性仍需独立研究，本实验不批准任何长期 Specry 设计。
