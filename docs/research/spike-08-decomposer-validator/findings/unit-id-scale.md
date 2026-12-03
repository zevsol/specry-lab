# unit ID 全局唯一性：固定规模阶梯计数记录

## 范围与结论状态

本文只对应任务 3.9，记录可替换 Phase-0 Spike 的本地合成规模实验；不完成任务 3.10 的阶段性总结，也不批准 Specry 生产 API、Schema、诊断协议、ID 命名规则、性能目标或架构。实验仅使用 Python 标准库和本地确定性合成数据，没有调用外部模型、付费 API 或公网服务。

## 仓库观察与实验方法

- `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:4-31` 按 `ideas`、`architecture`、`flows`、`tasks` 和数组索引遍历，把非空字符串 ID 放入同一命名空间；首次之后的同值 ID 得到 `duplicate_unit_id`，返回前按 `path` 字符串字典序排序。本基准直接复用该入口，没有修改校验语义。
- `spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py` 固定 `SCALE_LADDER = (1, 10, 100, 1000)`。每个 `N` 表示四个集合各有 `N` 条只含 `id` 的合成 unit 定义，因此每个案例共有 `4N` 条定义；这个计数口径仅属于本实验。
- `unique` 场景让所有 `4N` 个原始 ID 两两不同。`cross_collection_duplicate_per_unit` 场景只把每个索引位置的 Task ID 改成同索引 Flow ID，因此保留 `4N` 个非空字符串 ID，但只有 `3N` 个不同 ID，并预期每项变化产生一个跨集合重复诊断。
- 每行记录四个集合的 `record_counts`、`unit_definition_count`、`nonempty_string_id_count`、`unique_id_count`、诊断总数与分类、首个诊断路径、诊断排序和输入不变性。没有测量或断言耗时、吞吐量、内存、复杂度或 SLA。

从仓库根目录复现：

```bash
python -B spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_bench_unit_id_global_uniqueness.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令输出八行 JSONL。`spikes/spike-08-decomposer-validator/tests/test_bench_unit_id_global_uniqueness.py` 覆盖规模与计数、空规模和重复构造边界，并连续两次以真实子进程运行脚本，断言 JSONL 可解析、至少三个规模、输出逐字一致且与直接函数调用一致；测试不包含性能阈值。

## 观察结果

2026-12-03 实际运行基准脚本，得到四个规模乘两种场景的八行机器可读 JSONL。计数归纳如下：

| N | 场景 | unit 定义数 | 非空字符串 ID 数 | 不同 ID 数 | 诊断数与分类 |
| ---: | --- | ---: | ---: | ---: | --- |
| 1 | `unique` | 4 | 4 | 4 | 0；`{}` |
| 1 | `cross_collection_duplicate_per_unit` | 4 | 4 | 3 | 1；`duplicate_unit_id: 1` |
| 10 | `unique` | 40 | 40 | 40 | 0；`{}` |
| 10 | `cross_collection_duplicate_per_unit` | 40 | 40 | 30 | 10；`duplicate_unit_id: 10` |
| 100 | `unique` | 400 | 400 | 400 | 0；`{}` |
| 100 | `cross_collection_duplicate_per_unit` | 400 | 400 | 300 | 100；`duplicate_unit_id: 100` |
| 1000 | `unique` | 4000 | 4000 | 4000 | 0；`{}` |
| 1000 | `cross_collection_duplicate_per_unit` | 4000 | 4000 | 3000 | 1000；`duplicate_unit_id: 1000` |

- 四个规模的四个根数组均分别包含 `N` 条记录；重复场景的 `first_diagnostic_path` 均为 `/tasks/0/id`，唯一场景均为 `null`。
- 八行均报告 `diagnostics_sorted_by_path: true` 和 `input_unchanged: true`。后者只表示调用前后 Python 值相等。
- 新增三项基准回归实际结果为 **`Ran 3 tests in 0.079s`、`OK`**；完整 Spike 08 测试实际结果为 **`Ran 91 tests in 1.692s`、`OK`**，无失败或跳过，其中既有 88 项和新增 3 项均通过。
- 上述测试耗时只是对应 unittest 命令的本次运行报告，不是基准案例耗时或性能目标。本任务没有虚构性能门槛。

这些结果只支持“当前隔离查重入口能在固定合成规模上重放，并报告与生成规则一致的唯一 ID 和重复诊断计数”，不支持真实负载分布、生产容量或长期架构结论。

## 限制

1. 输入是已解析的、只含 `id` 的本地合成记录；没有执行 JSON 解析、完整 Schema、引用目标、依赖图或其他主题校验。`unique` 场景零诊断不表示记录符合完整文档契约。
2. 重复场景只注入 Flow/Task 的同索引跨集合精确重复，每组 ID 恰好出现两次；未覆盖同集合重复、三重及以上重复、多重复组、无效 ID、Unicode 规范化、大小写、空白或真实项目分布。
3. 计数相等只说明结果与本次确定性生成规则一致，不能推出其他实现的正确性、诊断上限、截断策略或任意输入下的普遍关系。
4. `path` 排序是字符串字典序，不是数组索引自然数排序；本实验没有定义跨主题或同路径次级排序协议。
5. 没有测量校验耗时、内存、吞吐量、并发、冷启动或更大规模，也不从四个观察点拟合时间复杂度或推断容量上限。
6. `input_unchanged` 不证明对象别名、序列化 round-trip、并发共享或内存性质；测试通过只代表本次本地回归结果。

## 未验证假设

- 暂定“四类集合各 `N` 条记录”适合作为本实验规模口径；真实工作负载应按 Task、Flow、文件、token 还是其他单位计量尚未验证。
- `1、10、100、1000` 只是可重复观察点，不是已批准的最小规模、最大规模、容量、延迟或吞吐目标。
- 暂定全文档原始字符串共享命名空间和当前 `duplicate_unit_id` 诊断适合后续隔离实验；长期唯一性作用域、规范化规则、诊断协议及跨版本兼容性仍未决定。
- 暂定确定性计数足以满足本轮规模记录；未来是否需要耗时、预热、重复采样、资源测量或统计区间，应由独立性能研究和真实负载证据决定。
- 本实验不构成对 Specry 生产 API、Schema、存储格式、诊断协议或架构的批准。
