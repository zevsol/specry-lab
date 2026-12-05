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

夹具的 `expected.ok` 为 `false`，`expected.error` 是首条诊断消息，`expected.diagnostics` 记录完整诊断列表。本例的失败结果只包含 `ok`、`error` 和 `diagnostics`，不定义后续阶段处理策略。

### 稳定诊断契约

| 字段 | 本例的精确值或规则 |
| --- | --- |
| `diagnostics[].code` | 无来源输入固定为 `LINEAR_PIPELINE_MISSING_INPUT`。 |
| `diagnostics[].path` | 指向声明该输入的数组位置；本例为 `stages[1].inputs[0]`。 |
| `diagnostics[].message` | 以相同字段路径开头，并包含未提供的键名及原因。 |
| `error` | 等于 `diagnostics[0].message`，不另造摘要文本。 |

诊断在任何阶段执行前收集，按 `stages` 下标、`inputs` 下标、`code` 依次升序排列。测试使用两个键名字典序与位置顺序相反的缺陷，断言完整诊断列表及重复运行结果完全一致；成功结果的既有结构不变。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

### 观察结果、限制与未验证假设

- **观察结果：** 该 JSON 与有效夹具的唯一阶段差异是 B 的输入键由 `a` 改为 `missing`；A 的 `outputs` 仍为 `["a"]`，所以缺陷可定位到 `stages[1].inputs[0]`。`src/线性_pipeline.py` 和 `tests/test_线性_pipeline.py` 分别实现并断言上述诊断契约。
- **限制：** 当前只诊断无来源输入，不覆盖其他结构错误、运行时异常、性能或真实工作负载；稳定排序规则也仅属于这个线性合成原型。
- **未验证假设：** 将无来源输入视为无效、在执行前收集全部此类诊断，只是本合成案例的实验契约，不代表已批准的 Specry 架构；真实系统采用拒绝、阻塞、跳过或其他语义仍未决定。

## 线性 pipeline 边界夹具

- `fixtures/线性-pipeline-boundary-empty.json` 使用空字符串 `raw` 和后缀 `A`；空字符串是有效的字符串输入，轨迹必须保留 `raw = ""`，输出必须为 `A`。
- `fixtures/线性-pipeline-boundary-unicode.json` 使用 `raw = "你好🙂"`、Unicode 阶段名与输出键，以及后缀 `→世界`；完整结果必须精确保留这些 Unicode 字符，最终输出为 `你好🙂→世界`。
- 两个夹具都通过 `expected` 固定完整结果，并由 `tests/test_线性_pipeline.py` 分别断言边界值和拼接结果。本任务不定义 JSON `null`、长度上限、Unicode 规范化或编码转换语义。

## fan-out 与 fan-in 有效夹具

`fixtures/fan-out-与-fan-in-valid.json` 表示 `root → {left, right} → join` 的菱形 DAG 成功路径。所有输入和期望值均为本地合成整数，不调用外部模型、付费 API 或公网服务。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture` | 夹具的本地名称。 |
| `nodes` | 有序节点数组；本例依次声明 `root`、`left`、`right`、`join`，节点名唯一。 |
| `nodes[].name` | 节点名称，供边、轨迹和完成序列引用。 |
| `nodes[].value` | 可选静态整数值；声明时直接作为节点输出，本例仅 `root` 声明为 `1`。 |
| `edges` | 有序有向边数组；成功路径要求节点和边构成 DAG，且两端均引用已声明节点。 |
| `edges[].source` / `edges[].target` | 边的直接前驱与直接后继节点名。 |
| `expected` | 后续原型应与之一致的完整成功结果，不代表本任务已经执行了图。 |
| `expected.completion_sequence` | 采用 FIFO 时的确定性节点完成顺序。 |
| `expected.trajectory` | 按完成顺序记录节点轨迹；`index` 从 0 开始，`name`、`inputs`、`output` 分别记录节点名、全部直接前驱的值快照和唯一整数输出。 |
| `expected.final_values` | 每个节点的最终整数值；对象键序不参与比较。 |

### 字段间关系

- `root` 的静态值是 `1`；`root → left` 与 `root → right` 两条边把该值分别提供给两个分支，二者均输出 `1`。
- `left → join` 与 `right → join` 使 `join` 具有两个直接前驱；`join` 等待二者完成后恰好执行一次，其 `inputs` 为 `{"left": 1, "right": 1}`，输出为两者之和 `2`。
- 未声明 `value` 的节点对全部直接前驱的值求和；因此 `left`、`right` 各输出 `1`，`join` 输出 `2`。本有效案例不涉及分支失败或部分汇合。
- 初始 ready 节点和新就绪节点均按声明及边遍历顺序进入 FIFO；期望完成顺序为 `["root", "left", "right", "join"]`，`trajectory` 的名称顺序与之相同，索引连续为 0、1、2、3。
- `expected.final_values` 固定为 `{"root": 1, "left": 1, "right": 1, "join": 2}`；相同输入重复运行应得到完全相等的完整结果。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-valid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 夹具的 `nodes`、`edges` 和完整 `expected` 来自 `docs/research/spike-11-topology-benchmarks/topics/fan-out-与-fan-in.md` 中记录的未执行验收预言，显式固定了 fan-out 值传递、fan-in 求和及 FIFO 顺序。
- **限制：** 本任务只新增 JSON 夹具和说明，没有实现执行器或行为单元测试；JSON 解析成功不证明 DAG 校验、依赖等待、求和、确定性或失败处理正确，也不提供并发或性能结论。
- **未验证假设：** 菱形图、静态整数、直接前驱求和和 FIFO 均是供后续 Spike 验证的合成约定，不是已批准的 Specry 架构；fan-in 是否必须等待全部直接前驱成功，以及 partial、quorum 或 best-effort 汇合语义仍未决定。

## fan-out 与 fan-in 无效夹具

`fixtures/fan-out-与-fan-in-invalid.json` 保留有效夹具的菱形图结构，仅把第四条边的 `source` 从 `right` 改为未声明的 `missing`。所有数据均为本地合成数据，不调用外部模型、付费 API 或公网服务。

### 无效字段与预期拒绝原因

| 字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `edges[3].source` | `"missing"` | `nodes` 中没有名为 `missing` 的节点；每条边的 `source` 和 `target` 都必须引用已声明节点，因此该边无效，图应在执行前被拒绝。 |

夹具的 `expected.ok` 为 `false`，`expected.error` 是首条诊断消息，`expected.diagnostics` 记录完整诊断列表。本例的失败结果只包含 `ok`、`error` 和 `diagnostics`，不定义部分图执行或恢复策略。

### 稳定诊断契约

| 字段 | 本例的精确值或规则 |
| --- | --- |
| `diagnostics[].code` | 边端点引用未声明节点时固定为 `FAN_OUT_FAN_IN_MISSING_NODE`。 |
| `diagnostics[].path` | 指向无效边端点的数组位置；本例为 `edges[3].source`。 |
| `diagnostics[].message` | 以相同字段路径开头，并包含未声明的节点名及原因。 |
| `error` | 等于 `diagnostics[0].message`，不另造摘要文本。 |

诊断在任何节点执行前收集，按 `edges` 下标、端点顺序（`source` 后 `target`）、`code` 依次升序排列。测试使用两个节点名字典序与位置顺序相反的缺陷，断言完整诊断列表及重复运行结果完全一致；成功结果的既有结构不变。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-invalid.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

### 观察结果、限制与未验证假设

- **观察结果：** 与有效夹具相比，唯一输入差异是 `edges[3].source` 的值；`nodes` 仍只声明 `root`、`left`、`right` 和 `join`，所以缺陷可定位到该字段。`src/fan_out_与_fan_in.py` 和 `tests/test_fan_out_与_fan_in.py` 分别实现并断言上述诊断契约。
- **限制：** 当前只诊断边端点引用未声明节点，不覆盖其他结构错误、环路、运行时异常、性能或真实工作负载；稳定排序规则也仅属于这个 fan-out/fan-in 合成原型。
- **未验证假设：** 将未声明边端点视为无效、在执行前收集全部此类诊断，只是本合成案例的实验契约，不代表已批准的 Specry 架构；真实系统采用拒绝、阻塞、跳过或其他恢复语义仍未决定。

## fan-out 与 fan-in 边界夹具

- `fixtures/fan-out-与-fan-in-boundary-empty.json` 将 `nodes` 和 `edges` 都设为空数组。本原型把它视为零节点 DAG，预期 `completion_sequence`、`trajectory` 均为空数组，`final_values` 为空对象；这不等同于 JSON `null` 或缺失字段。
- `fixtures/fan-out-与-fan-in-boundary-unicode.json` 使用 `根🙂 → {左→枝, 右→枝} → 汇合∑` 菱形图，根值为 `2`。节点名和 `inputs` 键必须精确保留 Unicode，两个分支各输出 `2`，汇合输出 `4`，FIFO 完成序列保持声明及边遍历顺序。
- 两个夹具均以完整 `expected` 固定结果；`tests/test_fan_out_与_fan_in.py` 额外断言空数组/空对象、Unicode 完成序列与汇合输入，以及重复运行一致性。现有通用 FIFO 和求和实现已经满足这些预期，无需增加边界专用分支。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-empty.json
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/fan-out-与-fan-in-boundary-unicode.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

观察结果、限制和未验证假设见 `docs/research/spike-11-topology-benchmarks/topics/fan-out-与-fan-in.md` 的“边界值实验（任务 2.7）”。

## 嵌套 subflow 有效夹具

`fixtures/嵌套-subflow-valid.json` 表示 `root → child[inner_root → {left, right} → join] → after` 的单层嵌套成功路径。所有输入和期望值均为本地合成整数，不调用外部模型、付费 API 或公网服务。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture` | 夹具的本地名称。 |
| `nodes` / `edges` | 外层有序节点与有向边数组；内部图递归使用相同结构。每层节点名局部唯一，边引用同层已声明节点，本例各层均为 DAG。 |
| `nodes[].name` | 当前层的局部节点名称，供同层边、轨迹和完成序列引用。 |
| `nodes[].value` | 可选静态整数值；声明时直接作为节点输出，本例仅外层 `root` 声明为 `1`。 |
| `nodes[].subflow` | 可选内部图；本例仅外层 `child` 声明，subflow 节点不声明静态 `value`。 |
| `nodes[].subflow.entry` | 内部入口节点名；入口没有内部前驱，也不声明 `value` 或 `subflow`，接收 subflow 节点从外层前驱求和得到的注入值。 |
| `nodes[].subflow.output` | 内部出口节点名；其最终值映射为 subflow 节点对外层的唯一输出。 |
| `nodes[].subflow.nodes` / `nodes[].subflow.edges` | 内部有序节点与边数组，字段规则与外层相同。 |
| `edges[].source` / `edges[].target` | 当前层边的直接前驱与直接后继节点名。 |
| `expected` | 后续原型应与之一致的完整成功结果，不代表本任务已经执行了图。 |
| `expected.completion_sequence` | 外层采用 FIFO 时的确定性节点完成顺序；内部完成序列单独保存在嵌套结果中。 |
| `expected.trajectory` | 当前层按完成顺序记录的节点轨迹；`index` 从 0 开始，`name`、`inputs`、`output` 分别记录局部节点名、直接前驱值快照和整数输出。 |
| `expected.trajectory[].subflow` | 仅 subflow 节点具有的完整内部结果，包含内部 `completion_sequence`、`trajectory` 和 `final_values`；内部记录不混入外层数组。 |
| `expected.final_values` | 当前层每个节点的最终整数值；对象键序不参与比较。 |

### 字段间关系

- 外层 `root` 输出 `1`，经 `root → child` 成为 `child` 的唯一外层输入；该值注入内部入口 `inner_root`，所以 `child.inputs` 为 `{"root": 1}`，而 `inner_root.inputs` 为 `{}`、`inner_root.output` 为 `1`。
- 内部 `inner_root → left` 与 `inner_root → right` 使两个分支各输出 `1`；`left → join` 与 `right → join` 使 `join` 等待两个直接前驱并求和为 `2`。
- `child.subflow.output = "join"` 把内部 `join` 的最终值 `2` 映射为 `child.output`；外层 `child → after` 只传递这个映射值，因此 `after.inputs` 为 `{"child": 2}`，输出也为 `2`，不直接读取其他内部节点。
- 外层和内部均采用 FIFO。选中 `child` 后，内部图同步完整执行，随后 `child` 才在外层完成；外层完成序列为 `["root", "child", "after"]`，内部完成序列为 `["inner_root", "left", "right", "join"]`。
- 外层与内部轨迹的索引分别连续为 0 至 2、0 至 3；外层 `final_values` 为 `{"root": 1, "child": 2, "after": 2}`，内部 `final_values` 为 `{"inner_root": 1, "left": 1, "right": 1, "join": 2}`。同一输入重复运行应得到完全相等的完整结果。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-valid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 夹具的 `nodes`、`edges` 和完整 `expected` 来自 `docs/research/spike-11-topology-benchmarks/topics/嵌套-subflow.md` 中记录的未执行验收预言，显式固定了入口注入、出口映射、局部 FIFO 顺序和嵌套轨迹。
- **限制：** 本任务只新增 JSON 夹具和说明，没有实现执行器或行为单元测试；JSON 解析成功不证明 DAG 校验、递归执行、跨层值传递、确定性或失败处理正确，也不提供并发、性能或真实工作负载结论。
- **未验证假设：** 显式 `entry`/`output`、整数求和、同步 FIFO、局部命名和嵌套结果结构均是供后续 Spike 验证的合成约定，不是已批准的 Specry 架构；多层递归、跨层同名节点、内部失败映射、空 subflow、多入口、多出口、重试、取消和资源限制仍未验证或未决定。

## 嵌套 subflow 无效夹具

`fixtures/嵌套-subflow-invalid.json` 保留有效夹具的外层图和内部图，仅把 `child` 的出口引用从 `join` 改为未声明的 `missing`。所有数据均为本地合成数据，不调用外部模型、付费 API 或公网服务。

### 无效字段与预期拒绝原因

| 字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `nodes[1].subflow.output` | `"missing"` | `nodes[1].subflow.nodes` 只声明 `inner_root`、`left`、`right` 和 `join`，没有 `missing`；`subflow.output` 必须引用同层 `subflow.nodes` 中已声明的内部节点，否则无法把内部出口值映射为 `child` 的外层输出，因此图应在执行前被拒绝。 |

夹具的 `expected.ok` 为 `false`，`expected.error` 是首条诊断消息，`expected.diagnostics` 记录完整诊断列表。本例的失败结果只包含 `ok`、`error` 和 `diagnostics`，不定义部分内部图执行或恢复策略。

### 稳定诊断契约

| 字段 | 本例的精确值或规则 |
| --- | --- |
| `diagnostics[].code` | `subflow.entry` 或 `subflow.output` 引用未声明内部节点时固定为 `NESTED_SUBFLOW_MISSING_NODE`。 |
| `diagnostics[].path` | 指向无效引用的完整数组位置；本例为 `nodes[1].subflow.output`，更深层引用保留各层 `nodes[...].subflow` 路径。 |
| `diagnostics[].message` | 以相同字段路径开头，并包含未声明的节点名及对应入口或出口约束。 |
| `error` | 等于 `diagnostics[0].message`，不另造摘要文本。 |

诊断在任何节点执行前递归收集，按各层 `nodes` 下标升序排列；同一 subflow 节点依次处理 `entry`、`output`，再处理其内部 `nodes`，同位置再按 `code` 排序。测试令入口的缺失名 `z_missing` 在字典序上晚于出口的 `a_missing`，精确断言仍按字段位置输出入口后出口，并断言两次运行的完整结果一致；成功结果的既有结构不变。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-invalid.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

### 观察结果、限制与未验证假设

- **观察结果：** 与有效夹具相比，唯一输入差异是 `nodes[1].subflow.output` 的值由 `join` 改为 `missing`；内部节点声明和边均保持不变，因此缺陷可定位到该出口引用字段。`src/嵌套_subflow.py` 和 `tests/test_嵌套_subflow.py` 分别实现并断言上述诊断码、完整路径、消息和位置排序。
- **限制：** 当前只诊断 subflow 入口/出口引用未声明内部节点，不覆盖同层边端点、重复节点名、入口前驱、环路、其他 schema 错误、运行时异常或内部失败传播；稳定排序规则仅属于这个嵌套 subflow 合成原型。
- **未验证假设：** 将未声明的 subflow 入口/出口视为执行前拒绝条件，并递归收集全部此类诊断，仅是本合成案例的实验契约，不代表已批准的 Specry 架构；真实系统采用拒绝、阻塞、部分输出或其他恢复语义仍未决定。

## 嵌套 subflow 边界夹具

- `fixtures/嵌套-subflow-boundary-empty.json` 将 `child.subflow.nodes` 和 `child.subflow.edges` 都设为空数组，同时保留入口 `entry` 与出口 `output` 引用。本原型在任何节点执行前拒绝该图，依次返回 `nodes[0].subflow.entry` 和 `nodes[0].subflow.output` 两条 `NESTED_SUBFLOW_MISSING_NODE` 诊断，不返回部分执行轨迹。空数组不等于 JSON `null`、缺键或空节点名。
- `fixtures/嵌套-subflow-boundary-unicode.json` 使用 `根🙂 → 子流程🧩[入口→一 → 内层∑[入口→二 → 出口→二] → 出口→一]` 的两层嵌套图，根值为 `2`。各层节点名、完成序列和 `inputs` 键必须精确保留 Unicode；两层入口注入与出口映射后的全部节点值均为 `2`，内外层轨迹分别保存在各自的 `subflow` 结果中。
- 两个夹具均以完整 `expected` 固定结果；`tests/test_嵌套_subflow.py` 额外断言空内部图的两个空数组、精确诊断码与路径、无部分轨迹，以及 Unicode 各层完成序列、深层输入键、最终值和重复运行一致性。现有 `_diagnose_missing_subflow_nodes()` 与 `_run_flow()` 的通用递归已经覆盖这些预期，无需增加边界专用分支或诊断码。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-empty.json
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/嵌套-subflow-boundary-unicode.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

观察结果、限制和未验证假设见 `docs/research/spike-11-topology-benchmarks/topics/嵌套-subflow.md` 的“边界值实验（任务 3.7）”。

## 共享依赖节点有效夹具

`fixtures/共享依赖节点-valid.json` 表示 `root → shared → {left, right} → join` 的成功路径，其中 `shared` 自身由上游计算，并被两个直接消费者共享。所有输入和期望值均为本地合成整数，不调用外部模型、付费 API 或公网服务。

### 字段

| 字段 | 含义 |
| --- | --- |
| `fixture` | 夹具的本地名称。 |
| `nodes` | 有序节点数组；本例依次声明 `root`、`shared`、`left`、`right`、`join`，节点名唯一。 |
| `nodes[].name` | 节点名称，供边、执行计数、轨迹和完成序列引用。 |
| `nodes[].value` | 可选静态整数值；声明时直接作为节点输出，本例仅 `root` 声明为 `2`。 |
| `edges` | 有序有向边数组；成功路径要求节点和边构成无重复边的 DAG，且两端均引用已声明节点。 |
| `edges[].source` / `edges[].target` | 边的直接前驱与直接后继节点名。 |
| `expected` | 后续原型应与之一致的完整成功结果，不代表本任务已经执行了图。 |
| `expected.completion_sequence` | 采用 FIFO 时的确定性节点完成顺序。 |
| `expected.execution_counts` | 每个已声明节点在一次图调用中的执行次数；本成功路径中每项都为 `1`。 |
| `expected.trajectory` | 按完成顺序记录节点轨迹；`index` 从 0 开始，`name`、`inputs`、`output` 分别记录节点名、全部直接前驱的值快照和唯一整数输出。 |
| `expected.final_values` | 每个节点的最终整数值；对象键序不参与比较。 |

### 字段间关系

- `root` 的静态值是 `2`，经 `root → shared` 成为 `shared` 的唯一输入；未声明静态值的节点对全部直接前驱的值求和，因此 `shared` 输出 `2`。
- `shared → left` 与 `shared → right` 让两个消费者读取同一个 `shared` 最终值。`shared` 只执行一次，`left` 和 `right` 的 `inputs` 均为 `{"shared": 2}`，各自输出 `2`。
- `left → join` 与 `right → join` 使 `join` 等待两个直接前驱完成；其 `inputs` 为 `{"left": 2, "right": 2}`，输出为两者之和 `4`。
- 初始 ready 节点和新就绪节点均按声明及边遍历顺序进入 FIFO；期望完成顺序为 `["root", "shared", "left", "right", "join"]`，`trajectory` 的名称顺序与之相同，索引连续为 0 至 4。
- `expected.execution_counts` 中五个节点均为 `1`，尤其 `shared` 不得因有两个消费者而重复执行；`expected.final_values` 固定为 `{"root": 2, "shared": 2, "left": 2, "right": 2, "join": 4}`。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-valid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 夹具的 `nodes`、`edges` 和完整 `expected` 来自 `docs/research/spike-11-topology-benchmarks/topics/共享依赖节点.md` 中记录的未执行验收预言，显式固定了共享节点执行次数、消费者输入、FIFO 顺序和最终值。
- **限制：** 本任务只新增 JSON 夹具和说明，没有实现执行器或行为单元测试；JSON 解析成功不证明 DAG 校验、依赖等待、共享节点去重、求和、确定性或失败处理正确，也不提供跨调用缓存、并发或性能结论。
- **未验证假设：** 节点名作为单次调用内的依赖身份、每节点恰好执行一次、整数求和和 FIFO 均是供后续 Spike 验证的合成约定，不是已批准的 Specry 架构；下游单独重算或重试时共享依赖是否重新执行，以及持久缓存、并发去重和副作用语义仍未决定。

## 共享依赖节点无效夹具

`fixtures/共享依赖节点-invalid.json` 保留有效夹具的节点和其他边，仅把第三条边的 `source` 从 `shared` 改为未声明的 `missing`。所有数据均为本地合成数据，不调用外部模型、付费 API 或公网服务。

### 无效字段与预期拒绝原因

| 字段 | 无效值 | 预期拒绝原因 |
| --- | --- | --- |
| `edges[2].source` | `"missing"` | `nodes` 只声明 `root`、`shared`、`left`、`right` 和 `join`，没有 `missing`；每条边的 `source` 和 `target` 都必须引用已声明节点，因此该边无效，图应在任何节点执行前被拒绝。 |

夹具的 `expected.ok` 为 `false`，`expected.error` 是首条预期诊断消息，`expected.diagnostics` 记录完整预期诊断列表。其中诊断码为 `SHARED_DEPENDENCY_MISSING_NODE`，`path` 精确定位到 `edges[2].source`。这些 `expected` 字段是后续原型的验收预言，不表示当前执行器已经产出该结果。

### 本地解析验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-invalid.json
```

### 观察结果、限制与未验证假设

- **观察结果：** 与有效夹具相比，唯一输入差异是 `edges[2].source` 的值由 `shared` 改为 `missing`；节点声明保持不变，因此缺陷可定位到该边端点字段。
- **限制：** 本任务只新增 JSON 夹具和说明，没有实现无效图校验、诊断或对应行为测试；JSON 解析成功只证明语法有效，不证明执行器已按预期拒绝该图。
- **未验证假设：** 将未声明边端点视为执行前拒绝条件，以及上述诊断码和失败结果结构，仅是本合成案例的实验契约，不代表已批准的 Specry 架构；真实系统采用拒绝、阻塞、跳过或其他恢复语义仍未决定。

## 共享依赖节点边界夹具

- `fixtures/共享依赖节点-boundary-empty.json` 将 `nodes` 和 `edges` 都设为空数组。本原型把它视为零节点 DAG，预期 `completion_sequence`、`trajectory` 均为空数组，`execution_counts`、`final_values` 均为空对象；这不等同于 JSON `null` 或缺失字段。
- `fixtures/共享依赖节点-boundary-unicode.json` 使用 `根🙂 → 共享🧩 → {左→枝, 右→枝} → 汇合∑`，根值为 `2`。节点名和 `inputs` 键必须精确保留 Unicode，`共享🧩` 只执行一次，两个消费者各输出 `2`，汇合输出 `4`，FIFO 完成序列保持声明及边遍历顺序。
- 两个夹具均以完整 `expected` 固定结果；`tests/test_共享依赖节点.py` 额外断言空数组/空对象、Unicode 完成序列、共享节点执行次数、消费者与汇合输入，以及重复运行一致性。现有通用 FIFO 和求和实现已经满足这些预期，无需增加边界专用分支。

### 本地验收

```bash
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-boundary-empty.json
python -m json.tool spikes/spike-11-topology-benchmarks/fixtures/共享依赖节点-boundary-unicode.json
python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v
```

观察结果、限制和未验证假设见 `docs/research/spike-11-topology-benchmarks/topics/共享依赖节点.md` 的“边界值实验（任务 4.7）”。
