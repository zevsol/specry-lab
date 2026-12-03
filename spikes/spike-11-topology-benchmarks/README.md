# Spike 11：Topology Benchmarks

本目录用于可替换的 Phase-0 本地合成实验，不定义 Specry 的生产 API 或已批准架构。

## 线性 pipeline 有效夹具

`fixtures/线性-pipeline-valid.json` 表示证据基线中的 `A → B → C` 成功路径。所有数据均为本地合成字符串，不调用外部模型、付费 API 或公网服务。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture` | 夹具的本地名称。 |
| `raw` | 初始输入字符串；运行契约把它放入共享状态的 `raw` 键。 |
| `stages` | 有序阶段数组；数组位置定义本例的连接与执行顺序。 |
| `stages[].name` | 阶段名称，本例依次为 `A`、`B`、`C`。 |
| `stages[].inputs` | 阶段执行前从共享状态读取的键；本例每阶段只有一个输入键。 |
| `stages[].outputs` | 阶段执行后写入共享状态的键；本例每阶段只有一个输出键。 |
| `stages[].operation.type` | 本地合成操作类型；`append` 表示把后缀拼到该阶段唯一的输入字符串后。 |
| `stages[].operation.suffix` | `append` 操作使用的确定性字符串后缀。 |
| `expected` | 后续原型应与之一致的成功结果，不代表本任务已经执行了 pipeline。 |
| `expected.ok` / `expected.error` | 成功标志与错误文本；成功时分别为 `true` 和空字符串。 |
| `expected.final_state` | 全部阶段完成后的共享状态。 |
| `expected.connection_order` | 按 `stages` 顺序排列的阶段名称。 |
| `expected.trajectory` | 按完成顺序记录的阶段轨迹；`index` 从 0 开始，`name`、`inputs`、`outputs` 分别记录阶段名称及其实际输入输出。 |

### 字段间关系

- A 读取 `raw = "x"`，写入 `a = "xA"`；B 读取 A 写入的 `a`，写入 `b = "xAB"`；C 读取 B 写入的 `b`，写入 `c = "xABC"`。
- 前一阶段 `outputs` 中的键与后一阶段 `inputs` 中的键相同，构成唯一的一条线性数据依赖链。
- `expected.connection_order` 必须等于 `["A", "B", "C"]`；`expected.trajectory` 的名称顺序与之相同，索引依次为 0、1、2。
- `expected.final_state` 保留初始 `raw` 和各阶段输出，最终为 `{"raw": "x", "a": "xA", "b": "xAB", "c": "xABC"}`。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-valid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 夹具字段和期望值来自 `docs/research/spike-11-topology-benchmarks/topics/线性-pipeline.md` 中已记录的 toy 契约与 A → B → C 验收预言。
- **限制：** 本任务只新增 JSON 夹具和说明，没有实现执行器或行为单元测试；JSON 解析成功不证明 pipeline 的执行顺序、值传递或失败处理正确。
- **未验证假设：** 用 `operation` 描述阶段函数、用数组位置描述顺序，仅是供后续 Spike 验证的合成约定；本例不决定缺键、失败、并发、重试、资源控制或真实工作负载语义。

## 线性 pipeline 无效夹具

`fixtures/线性-pipeline-invalid.json` 使用与有效夹具相同的三阶段合成结构，但故意断开 A → B 的数据依赖。所有数据均为本地合成字符串，不调用外部模型、付费 API 或公网服务。

### 无效字段与预期拒绝原因

| 字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `stages[1].inputs[0]` | `"missing"` | 初始状态只提供 `raw`，前序阶段 A 只输出 `a`；`missing` 没有输入来源，因此 B 的声明输入无法满足，不能构成有效的线性数据依赖链。 |

夹具的 `expected.ok` 为 `false`，`expected.error` 记录上述字段路径和拒绝原因。本例只要求识别并拒绝无来源输入，不定义稳定诊断码、完整失败结果或后续阶段处理策略。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 该 JSON 与有效夹具的唯一阶段差异是 B 的输入键由 `a` 改为 `missing`；A 的 `outputs` 仍为 `["a"]`，所以缺陷可定位到 `stages[1].inputs[0]`。
- **限制：** 当前 `src/线性_pipeline.py` 尚未实现这种预期的拒绝行为；本任务只新增无效输入及说明，未新增行为测试，JSON 解析成功也不证明运行时会按预期拒绝。
- **未验证假设：** 将无来源输入视为无效只是本合成案例的实验契约，不代表已批准的 Specry 架构；真实系统采用拒绝、阻塞、跳过或其他语义仍未决定。
