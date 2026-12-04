# 引用目标存在性：固定规模阶梯计数记录

## 范围与结论状态

本文只对应任务 4.9，记录可替换 Phase-0 Spike 的本地合成规模实验；不完成任务 4.10 的阶段性总结，也不批准 Specry 生产 API、Schema、诊断协议、ID 命名规则、性能目标或架构。实验仅使用 Python 标准库和本地确定性合成数据，没有调用外部模型、付费 API 或公网服务。

## 仓库观察与实验方法

- `spikes/spike-08-decomposer-validator/src/引用目标存在性.py:15-58` 分别收集 Idea、Architecture 和 Flow 的非空字符串 ID，再检查 `architecture[].ideaRefs`、`flows[].architectureRefs` 和 `tasks[].flowRefs`，未知目标产生 `dangling_reference`，返回前按 `path` 字符串字典序排序。本基准直接复用该入口，没有修改校验语义。
- `spikes/spike-08-decomposer-validator/benchmarks/bench_引用目标存在性.py` 固定 `SCALE_LADDER = (1, 10, 100, 1000)`。每个 `N` 表示四类根集合各有 `N` 条记录；每个 Idea、Architecture、Flow、Task 和一项 Assertion 组成一个本实验的 unit，因此每个案例有 `4N` 条根记录、`3N` 个目标定义和 `3N` 条内部引用。这个计数口径仅属于本实验。
- `valid` 场景让每条引用指向同索引、预期阶段的现存目标。`missing_target_per_reference` 场景只把三条内部引用分别替换为确定性的缺失 ID；每 unit 注入三项目标缺失，其余结构不变。
- 每行 JSONL 记录场景、规模、四个集合的 `record_counts`、`target_definition_count`、按字段和总计的引用数、诊断总数与分类、首个诊断路径、诊断排序和输入不变性。没有测量或断言耗时、吞吐量、内存、复杂度或 SLA。

从仓库根目录复现：

```bash
python -B spikes/spike-08-decomposer-validator/benchmarks/bench_引用目标存在性.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_bench_reference_target_existence.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令输出八行 JSONL。`spikes/spike-08-decomposer-validator/tests/test_bench_reference_target_existence.py` 覆盖规模与计数、空规模、有效和缺失目标构造，并连续两次以真实子进程运行脚本，断言 JSONL 可解析、至少三个规模、输出逐字一致且与直接函数调用一致；测试不包含性能阈值。

## 观察结果

2026-12-03 实际运行基准脚本，得到四个规模乘两种场景的八行机器可读 JSONL。计数归纳如下：

| N | 场景 | 目标定义数 | 每类引用数 | 总引用数 | 诊断数与分类 |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | `valid` | 3 | 各 1 | 3 | 0；`{}` |
| 1 | `missing_target_per_reference` | 3 | 各 1 | 3 | 3；`dangling_reference: 3` |
| 10 | `valid` | 30 | 各 10 | 30 | 0；`{}` |
| 10 | `missing_target_per_reference` | 30 | 各 10 | 30 | 30；`dangling_reference: 30` |
| 100 | `valid` | 300 | 各 100 | 300 | 0；`{}` |
| 100 | `missing_target_per_reference` | 300 | 各 100 | 300 | 300；`dangling_reference: 300` |
| 1000 | `valid` | 3000 | 各 1000 | 3000 | 0；`{}` |
| 1000 | `missing_target_per_reference` | 3000 | 各 1000 | 3000 | 3000；`dangling_reference: 3000` |

- 八个案例的四个根数组均分别包含 `N` 条记录；缺失目标场景的诊断数严格等于 `3N`，有效场景均为零诊断。
- 缺失目标场景的 `first_diagnostic_path` 均为 `/architecture/0/ideaRefs/0`，有效场景均为 `null`。
- 八行均报告 `diagnostics_sorted_by_path: true` 和 `input_unchanged: true`。后者只表示调用前后 Python 值相等。
- 专项基准回归实际结果为 **`Ran 3 tests in 0.188s`、`OK`**；完整 Spike 08 测试实际结果为 **`Ran 131 tests in 4.224s`、`OK`**，无失败、错误或跳过，其中既有 128 项和新增 3 项均通过。
- 上述测试耗时只是对应 unittest 命令的本次运行报告，不是基准案例耗时或性能目标。本任务没有虚构性能门槛。

这些结果只支持“当前隔离引用校验入口能在固定合成规模上重放，并报告与生成规则一致的目标、引用和诊断计数”，不支持真实负载分布、生产容量、性能或长期架构结论。

## 限制

1. 输入是已解析的本地合成文档，没有执行 JSON 解析、完整 JSON Schema、unit ID 查重、依赖图、外部技能/平台注册表或其他主题校验。`valid` 场景零诊断只表示当前隔离引用入口没有返回诊断。
2. 每条记录固定只有一项对应内部引用；缺失目标场景同时替换全部 `3N` 条引用。未在规模实验覆盖部分缺失、单个字段缺失、多条引用、无效引用值、重复 ID、跨阶段同 ID、Unicode 规范化或真实项目分布。
3. 计数相等只说明结果与本次确定性生成规则一致，不能推出其他实现的正确性、诊断上限、截断策略或任意输入下的普遍关系。
4. `path` 排序是字符串字典序，不是数组索引自然数排序；本实验没有定义跨主题或同路径次级排序协议。
5. 没有测量校验耗时、内存、吞吐量、并发、冷启动或更大规模，也不从四个观察点拟合时间复杂度、比较场景速度或推断容量上限。
6. `input_unchanged` 不证明对象别名、序列化 round-trip、并发共享或内存性质；测试通过只代表本次本地回归结果。

## 未验证假设

- 暂定“四类根集合各 `N` 条记录、每 unit 三项内部引用”适合作为本实验规模口径；真实工作负载应按 Task、Flow、文件、token、引用密度还是其他单位计量尚未验证。
- `1、10、100、1000` 只是可重复观察点，不是已批准的最小规模、最大规模、容量、延迟或吞吐目标。
- 暂定当前按预期阶段分集合解析目标和 `dangling_reference` 诊断适合后续隔离实验；长期目标作用域、ID 规范化、诊断协议及跨版本兼容性仍未决定。
- 暂定确定性计数足以满足本轮规模记录；未来是否需要耗时、预热、重复采样、资源测量或统计区间，应由独立性能研究和真实负载证据决定。
- 本实验不构成对 Specry 生产 API、Schema、存储格式、诊断协议或校验器架构的批准。
