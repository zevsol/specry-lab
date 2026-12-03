# 线性 pipeline 证据基线

本基线仅用于 Spike-11 的可替换 Phase-0 研究。以下内容区分仓库观察、现有限制、未知项和未验证假设，不构成已批准的 Specry 架构或生产 API。

## Evidence

### 仓库观察

| 仓库来源路径 | 可定位证据 | 观察 |
| --- | --- | --- |
| `spikes/topology-lab/pipeline.py:21-66` | `Stage`、`StageTrace`、`PipelineResult` 及 `as_dict()` | 阶段声明名称、输入键、输出键和本地函数；结果包含成功标志、错误、最终状态、连接顺序和逐阶段轨迹。 |
| `spikes/topology-lab/pipeline.py:87-119` | `connection_order` 与 `Pipeline.run()` | 执行前把 `raw` 写入状态；按阶段列表顺序读取输入、调用函数并记录输出；异常或状态中的 `error` 会停止后续阶段。 |
| `spikes/topology-lab/fixtures.py:140-178` | `build_action_table()` | 现有合成链依次连接 `parse_code → classify_fragment → summarize_fragment → suggest_tests → validate_input`，上游输出键与后续输入键相接。 |
| `spikes/topology-lab/tests/test_pipeline.py:98-134` | 顺序、值传递和输出键断言 | 现存测试要求轨迹顺序等于连接顺序、索引连续，并检查上游输出值等于下游输入值。 |
| `spikes/topology-lab/tests/test_pipeline_failures.py:47-88` | 中间阶段失败断言 | 现存测试要求保留失败前轨迹、不调用后续阶段，且未完成阶段的输出不出现在最终状态中。 |
| `spikes/topology-lab/README.md:1-21`、`:57-61` | toy 范围与限制 | 上述动作和顺序都是可替换假设；不能据此推导生产边界、性能或扩展性。 |

### 输入契约（现有 toy 的可观察契约）

- 入口为 `Pipeline.run(state, raw)` 或 `Pipeline.run_on_fresh(raw)`；`raw: str` 是初始输入，运行时被写入共享状态的 `raw` 键（`spikes/topology-lab/pipeline.py:91-123`）。
- 有序阶段列表中的每项包含 `name: str`、`inputs: Tuple[str, ...]`、`outputs: Tuple[str, ...]` 和 `fn: Callable[[MockState], None]`（`spikes/topology-lab/pipeline.py:21-28`）。列表位置决定连接与执行顺序。
- 每个阶段执行前按 `inputs` 从共享状态取值，执行后按 `outputs` 取值；默认合成夹具通过相同键名表达相邻阶段的数据依赖（`spikes/topology-lab/pipeline.py:99-109`，`spikes/topology-lab/fixtures.py:140-178`）。
- 输入和函数均为本地内存数据；该契约不包含网络、外部模型或付费 API 调用。

### 输出契约（现有 toy 的可观察契约）

`PipelineResult.as_dict()` 产生以下结构（`spikes/topology-lab/pipeline.py:49-66`）：

```text
{
  ok: bool,
  error: str,
  final_state: Dict[str, object],
  connection_order: List[str],
  trajectory: List[{
    index: int,
    name: str,
    inputs: Dict[str, object],
    outputs: Dict[str, object]
  }]
}
```

成功时 `ok=True`、`error=""`；`connection_order` 保留声明顺序，`trajectory` 记录实际完成顺序及各阶段输入输出。失败时 `ok=False` 且 `error` 非空；已完成轨迹保留，后续阶段不执行。

## 限制

- 当前实现按固定列表执行，不是通用 DAG 调度器，不证明并发、重试、资源控制或真实项目性能。
- `inputs`/`outputs` 声明用于取值和轨迹记录；`Pipeline.run()` 使用 `state.get()`，没有执行前输入就绪检查（`spikes/topology-lab/pipeline.py:99-109`）。因此不能从现有证据推出缺键拒绝语义。
- 本任务只建立文档基线，未运行原型、单元测试或性能实验；上文测试相关内容是对仓库现存断言的静态观察，不是本次执行结果。

## Unknown

**声明输入缺失时是否允许启动阶段仍未决定。** 现有 toy 会把缺失键读成 `None` 并继续调用阶段函数，但没有规定后续 Spike 应在执行前拒绝输入、把阶段标为 `blocked`/`skipped`，还是允许阶段自行处理 `None`。需要后续契约和边界测试判定；本基线不预选其中任何一种产品语义。

## 未验证假设

- 三阶段字符串拼接链足以隔离验证顺序和值传递，但它不代表真实工作负载分布，也不验证大规模图行为。
- 把“连接顺序等于轨迹顺序”作为本例的线性执行判据，只是一项合成实验假设，不排除其他合法产品执行模型。

## Acceptance

### 可判定合成例：A → B → C

以下是供后续 Spike-11 原型使用的**未执行验收预言**。从空状态调用 `run_on_fresh("x")`，阶段严格按表中顺序连接：

| 阶段 | `inputs` | `outputs` | 确定性本地函数 |
| --- | --- | --- | --- |
| `A` | `("raw",)` | `("a",)` | 写入 `a = raw + "A"` |
| `B` | `("a",)` | `("b",)` | 写入 `b = a + "B"` |
| `C` | `("b",)` | `("c",)` | 写入 `c = b + "C"` |

对 `PipelineResult.as_dict()` 的期望如下；对象键序不参与比较，数组顺序和全部值参与比较：

```json
{
  "ok": true,
  "error": "",
  "final_state": {
    "raw": "x",
    "a": "xA",
    "b": "xAB",
    "c": "xABC"
  },
  "connection_order": ["A", "B", "C"],
  "trajectory": [
    {
      "index": 0,
      "name": "A",
      "inputs": {"raw": "x"},
      "outputs": {"a": "xA"}
    },
    {
      "index": 1,
      "name": "B",
      "inputs": {"a": "xA"},
      "outputs": {"b": "xAB"}
    },
    {
      "index": 2,
      "name": "C",
      "inputs": {"b": "xAB"},
      "outputs": {"c": "xABC"}
    }
  ]
}
```

**通过条件：** 实际结果与上述结构完全相等，且以相同输入再次运行得到完全相等的结果。任一阶段乱序、轨迹缺失、索引不连续或值传递不符均判定失败。该例只判定成功路径的顺序、确定性和值传递，不决定上面的 Unknown。

## 稳定诊断实验（任务 1.6）

### 合成契约

- 无来源输入使用稳定诊断码 `LINEAR_PIPELINE_MISSING_INPUT`；每条诊断包含 `code`、`path` 和 `message`。
- `path` 使用 `stages[<阶段下标>].inputs[<输入下标>]` 定位声明位置；`message` 重复该路径并给出缺失键名及原因，`error` 等于首条诊断消息。
- 诊断按阶段下标、输入下标、诊断码依次升序排列。实现位于 `spikes/spike-11-topology-benchmarks/src/线性_pipeline.py`，精确期望保存在 `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-invalid.json`。
- `spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline.py` 还构造 `z_missing` 位于 `a_missing` 之前的双缺陷案例，避免把按键名排序误当成按位置排序，并断言两次运行的完整结果一致。

### 观察结果

- 本地执行 `python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v`，3 项测试全部通过，结果为 `OK`。
- 测试精确断言无效夹具的诊断码、`stages[1].inputs[0]` 路径、完整消息、双诊断位置顺序及重复运行一致性；原有效夹具的完整输出断言保持通过。
- 上述观察只来自本仓库代码和本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 限制

- 当前诊断只覆盖“声明输入既不是 `raw`，也不是前序阶段输出”这一类静态缺陷；未覆盖其他 schema 错误、操作异常或运行中失败。
- 三阶段及双缺陷合成案例不证明真实项目的诊断覆盖率、可理解性或大规模排序性能。
- 失败结果目前只包含 `ok`、`error`、`diagnostics`；这不是已批准的 Specry 通用失败 schema。

### 未验证假设

- 在执行前收集全部无来源输入、并令后续阶段声明的输出可用于静态来源判断，是本原型的实验选择；是否应采用级联错误、逐阶段失败或其他产品语义尚未验证。
- 按字段数组位置排序便于本例复现，但它是否适合未来 DAG、并行执行或跨文件诊断仍未决定。

## 边界值实验（任务 1.7）

### 合成案例与预期处理

| 命名夹具 | 边界输入 | 本原型的预期处理 |
| --- | --- | --- |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-empty.json` | `raw = ""`，后缀为 `A` | 空字符串是有效字符串，不与缺键或 JSON `null` 混同；轨迹保留空输入，输出精确等于 `A`。 |
| `spikes/spike-11-topology-benchmarks/fixtures/线性-pipeline-boundary-unicode.json` | `raw = "你好🙂"`，后缀为 `→世界`，阶段名和输出键也含 Unicode | 直接拼接且不做规范化或转码；最终 `结果` 精确等于 `你好🙂→世界`。 |

两个夹具均包含完整 `expected`。`spikes/spike-11-topology-benchmarks/tests/test_线性_pipeline.py` 分别比较完整结果，并额外断言空输入及其输出、Unicode 输入及最终输出；现有 `run_pipeline()` 的字符串拼接已满足这两个预期，无需增加边界专用分支。

### 观察结果

- 本地执行 `python -m unittest discover -s spikes/spike-11-topology-benchmarks/tests -v`，5 项测试全部通过，结果为 `OK`。
- 空字符串案例的实际轨迹保留 `inputs.raw = ""` 并得到 `outputs.a = "A"`；Unicode 案例实际保留 `你好🙂` 并得到最终状态 `结果 = "你好🙂→世界"`，均与夹具完整期望一致。
- 实验只使用上述本地合成 JSON 和 Python 标准库，没有调用外部模型、付费 API 或公网服务。

### 限制

- 两个案例各只有一个阶段，只验证当前线性原型的空字符串和 Unicode 拼接；不证明长链、并行图、真实用户文本或大规模输入行为。
- 本任务未定义或测试字符串长度上限，也未把 JSON `null` 纳入 `raw: str` 契约；不能据此推断 `None`、空阶段数组或超长输入的处理方式。
- Unicode 断言只覆盖夹具中的字符序列，不覆盖 NFC/NFD 规范化、非法 Unicode、文件编码策略或不同显示环境的字形一致性。

### 未验证假设

- 接受空字符串并继续拼接是本合成原型的实验选择，不是已批准的 Specry 输入校验规则。
- 精确保留 Unicode 字符且不做规范化是本例的可复现预期；未来产品是否需要长度限制、规范化或编码策略仍未决定。
