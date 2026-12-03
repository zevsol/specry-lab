# root object 与 additional properties：证据基线

## 范围

本文对应任务 1.1 与 1.7，建立“root object 与 additional properties”的可替换 Phase-0 研究基线和边界实验记录，不批准 Specry 生产 API、存储格式或架构。路径均相对仓库根目录；证据仅来自现有仓库文件和本地合成数据，没有调用外部模型、付费 API 或公网服务。

本 change 的边界见 `openspec/changes/spike-08-decomposer-validator/proposal.md:24-26`、`openspec/changes/spike-08-decomposer-validator/design.md:19-24`；证据分类要求见 `openspec/changes/spike-08-decomposer-validator/specs/decomposer-contract-validation/spec.md:27-34`。

## Evidence

### 仓库来源路径与观察结果

| 来源路径 | 可定位内容 | 仓库观察 |
| --- | --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:5-12` | 根 Schema | 根值声明为 `object`，`additionalProperties` 为 `false`，`ideas`、`architecture`、`flows`、`tasks` 均为必填。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:13-39` | 根属性定义 | 四个根属性均为数组；`ideas` 另有 `minItems: 1`，其余三个数组未声明最小项数。 |
| `docs/research/spike-03-decomposer-contract/schema.md:19-28` | 既有根对象研究 | 明确记录四个根数组的必填规则以及“不允许未列出的根字段”；该草案仍被标注为可替换 Spike，而非已批准契约。 |
| `spikes/spike-03-decomposer-contract/validator.py:11-12` | 诊断构造函数 | 单项诊断是包含 `code`、`path`、`message` 的字典。 |
| `spikes/spike-03-decomposer-contract/validator.py:117-142` | 根值与根数组检查 | `validate_document(document)` 对非字典根值返回 `invalid_document`；对字典检查四个必填字段及其数组类型，但这里没有遍历或拒绝未知键。 |
| `docs/research/spike-03-decomposer-contract/validator.md:3-15` | 校验器接口 | 接口接收已解析文档并返回诊断字典列表，`path` 使用 RFC 6901；实现只读、无 CLI，且只覆盖手写校验子集。 |
| `docs/research/spike-03-decomposer-contract/validator.md:33-39` | 已实现范围限制 | 既有研究明确指出手写校验器未覆盖 `additionalProperties`，精确诊断消息也尚不代表稳定协议。 |
| `docs/research/spike-03-decomposer-contract/findings.md:61-64` | Schema/校验器差异 | 既有结论指出：Schema 禁止额外属性，但当前校验器会忽略它们；被忽略的额外字段不属于已定义契约。 |

### 输入契约

现有材料包含两层不可混同的输入约定：

1. **Schema 草案约定**：输入是已解析的 JSON 文档；根值必须为对象，且只能包含 `ideas`、`architecture`、`flows`、`tasks`。四项都必须出现且为数组，其中 `ideas` 至少包含一个符合 Idea 定义的对象。
2. **Spike 03 手写校验器实际输入**：`validate_document(document)` 接收 Python 值，不负责读取文件或解析 JSON 文本。非 `dict` 根值会被拒绝；`dict` 根值会检查四个已知数组，但未知根字段目前不会触发诊断。

因此，“符合 Schema”与“当前手写校验器没有诊断”不是等价命题。本主题的有效合成输入同时满足两者，额外字段案例用于暴露两者差异。

### 输出契约

现有 `validate_document(document)` 的输出是诊断字典列表；每项具有 `code`、RFC 6901 `path` 和 `message`。没有诊断时返回 `[]`，但这只表示已实现子集未报告问题，不表示完整 JSON Schema 校验通过。非对象根值的现有输出为：

```json
[
  {
    "code": "invalid_document",
    "message": "拆解契约根值必须是对象。",
    "path": ""
  }
]
```

其中空字符串 `path` 指向根值。后续 Spike 08 对未知根字段的诊断码和精确消息尚未固定，不能从上述既有输出推断。

### 本地合成观察

以下只读探测从仓库根目录执行；`-I -B` 避免写入字节码，未创建夹具或原型文件：

```bash
python -I -B - <<'PY'
import copy
import json
import runpy

validate_document = runpy.run_path("spikes/spike-03-decomposer-contract/validator.py")["validate_document"]
valid = {
    "ideas": [{"id": "idea.synthetic.root", "statement": "Synthetic root contract probe."}],
    "architecture": [],
    "flows": [],
    "tasks": [],
}
unknown = copy.deepcopy(valid)
unknown["unexpected"] = True
for name, document in (("valid", valid), ("unknown_root_property", unknown), ("array_root", [])):
    before = copy.deepcopy(document)
    diagnostics = validate_document(document)
    print(json.dumps({
        "case": name,
        "diagnostics": diagnostics,
        "unchanged": document == before,
    }, ensure_ascii=False, sort_keys=True))
PY
```

实际输出：

```jsonl
{"case": "valid", "diagnostics": [], "unchanged": true}
{"case": "unknown_root_property", "diagnostics": [], "unchanged": true}
{"case": "array_root", "diagnostics": [{"code": "invalid_document", "message": "拆解契约根值必须是对象。", "path": ""}], "unchanged": true}
```

这确认了当前差异：同一有效根对象添加 `unexpected` 后仍返回 `[]`，与根 Schema 的 `additionalProperties: false` 不一致。该结果仅是三个内联合成输入的观察，不是通用 JSON Schema 执行结果。

## Unknown

1. **多缺陷诊断的聚合与排序尚未定义。**当根对象同时含多个未知字段，或同时含未知字段和缺失/错误根数组时，现有材料没有决定应首错返回还是聚合全部错误，也没有决定未知字段诊断的稳定排序。本基线的验收例使用单缺陷输入，不暗中选择策略；该未知项应由后续诊断与多错误边界实验判定。

## Acceptance

以下是后续 Spike 08 原型的**探索性验收预期**，不是当前 Spike 03 已全部满足的行为，也不是已批准产品契约。共同有效输入为：

```json
{
  "ideas": [
    {
      "id": "idea.synthetic.root",
      "statement": "Synthetic root contract probe."
    }
  ],
  "architecture": [],
  "flows": [],
  "tasks": []
}
```

| 编号 | 合成输入 | 可判定预期输出 | 当前 Spike 03 观察 |
| --- | --- | --- | --- |
| A1 | 上述共同有效输入 | 返回 `[]`，且不修改输入。 | 已满足：本地探测返回 `[]`，输入未变。 |
| A2 | 深拷贝共同有效输入，并增加根字段 `"unexpected": true`；其余内容不变 | 返回且仅返回一个未知根属性诊断；`path == "/unexpected"`，`message` 明确包含字段名 `unexpected`，`code` 为非空字符串；输入不被修改。诊断码与完整消息由后续任务固定。 | 未满足：本地探测返回 `[]`，未知字段被忽略。 |
| A3 | 根值为 `[]` | 返回且仅返回一个诊断，精确等于 `{"code":"invalid_document","path":"","message":"拆解契约根值必须是对象。"}`；输入不被修改。 | 已满足：本地探测得到该精确诊断，输入未变。 |

A2 的判据足以区分“拒绝并定位未知根字段”与当前的“静默忽略”，同时避免在任务 1.1 提前锁定任务 1.6 才定义的稳定诊断码和消息文本。

## 任务 1.7：边界合成实验

### 合成输入与探索性预期

两个案例均以 `root-object-与-additional-properties-valid.json` 为共同内容，只增加一个额外根属性；它们检验属性是否存在，而不是把属性值是否为空作为存在性的替代判断。

| 夹具 | 边界 | 探索性预期处理 |
| --- | --- | --- |
| `spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-empty.json` | 空字符串属性名，值为 `null` | 返回且仅返回 `unknown_root_property`；`path == "/"` 指向空名属性，区别于根路径 `""`；消息为 `根对象不允许额外属性 。`；输入不变。 |
| `spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-unicode.json` | 属性名 `雪/配置~` 同时含 Unicode、`/` 与 `~` | 返回且仅返回 `unknown_root_property`；`path == "/雪~1配置~0"`，消息保留未转义的原属性名；输入不变。 |

对应测试还直接断言空名键存在且其值为 `None`，以及 Unicode 原键存在，避免只检查诊断而漏掉夹具边界构造错误。这里没有设置或推断属性名长度上限。

### 本地复现

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

2026-12-03 从仓库根目录运行上述命令，实际结果为 `Ran 6 tests in 0.001s`、 `OK`。两个新增边界测试均通过：空名/`null` 案例和 Unicode/保留字符案例分别返回表中精确诊断，且输入保持不变。现有 `validate_document` 的通用未知属性遍历和 JSON Pointer 转义已满足这两个预期，因此本任务没有为其增加特殊分支。该结果只说明本地合成测试行为，不构成 Specry 架构批准。

### 任务 1.7 限制

- 仅覆盖两个已解析的 JSON 合成文档；未测试属性名长度上限、Unicode 规范化等价、重复 JSON 键、畸形 JSON 文本或真实项目分布。
- 测试中的 `0.001s` 是本次运行记录，不是性能目标或可外推的性能结论。

### 任务 1.7 未验证假设

- 本实验暂定空字符串和 Unicode 属性名都按普通额外属性严格拒绝；未来是否引入扩展字段、名称规范化或兼容窗口尚未验证。
- 本实验暂定诊断消息保留原属性名、仅转义 JSON Pointer；该表示是否适合长期机器消费和本地化尚未验证。

## 任务 1.1 限制

- 证据只覆盖现有 Spike 03 文件和三个内联合成输入；未使用真实项目、外部 Schema 引擎、畸形 JSON 文本或 CLI。
- 未实验多个未知字段、嵌套额外属性、未知字段与其他错误的组合，也未得出排序、性能或兼容性结论。
- 本地命令是现状探测，不是 Spike 08 单元测试。任务 1.1 未要求创建原型或测试，因此该任务未创建这些产物，也未运行 Spike 08 测试套件。

## 任务 1.1 未验证假设

- A2 暂定沿用当前 Schema 的严格未知根字段拒绝语义，仅用于隔离原型；未来版本是否需要扩展字段或兼容窗口尚未验证。
- 以 RFC 6901 路径 `/unexpected` 定位未知根字段是后续实验假设，其长期机器消费和人工诊断价值尚未评估。
- 验收例假定输入已经完成 JSON 解析；解析失败与根契约失败是否共用诊断协议不在本主题基线内。

## 任务 1.9：可重复规模阶梯（计数基准）

### 方法与本地复现

本节只记录可替换 Phase-0 原型的确定性计数实验，不批准 Specry 架构、生产诊断协议或性能目标。基准每次从 `root-object-与-additional-properties-valid.json` 重新读取四个已知根属性的共同输入，再加入 `N` 个名为 `extra/{index:04d}~雪` 的合成额外属性，属性值为 `{"synthetic_index": index}`。固定阶梯为 `N = 1, 10, 100, 1000`；名称同时覆盖 `/`、`~` 和 Unicode，编号补零使路径字典序与编号顺序一致。所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/benchmarks/bench_root_object_与_additional_properties.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令每个规模输出一行 JSONL，记录根属性数、额外属性数、诊断总数、按诊断码计数、首尾诊断路径、路径排序观察和输入不变性。它不记录耗时，因此重复执行的输出可逐字比较；新增测试实际连续运行两次 CLI，断言 stdout 相同、stderr 为空、每行均可由 `json.loads` 解析，并与直接函数调用结果一致。第二个命令中的零额外属性边界测试还断言根属性数为 4、诊断数为 0、首尾路径为 `null`。

### 观察结果

2026-12-03 实际运行基准，得到以下 4 行 JSONL：

```jsonl
{"additional_property_count": 1, "diagnostic_count": 1, "diagnostic_counts": {"unknown_root_property": 1}, "diagnostics_sorted_by_path": true, "first_diagnostic_path": "/extra~10000~0雪", "input_unchanged": true, "last_diagnostic_path": "/extra~10000~0雪", "root_property_count": 5}
{"additional_property_count": 10, "diagnostic_count": 10, "diagnostic_counts": {"unknown_root_property": 10}, "diagnostics_sorted_by_path": true, "first_diagnostic_path": "/extra~10000~0雪", "input_unchanged": true, "last_diagnostic_path": "/extra~10009~0雪", "root_property_count": 14}
{"additional_property_count": 100, "diagnostic_count": 100, "diagnostic_counts": {"unknown_root_property": 100}, "diagnostics_sorted_by_path": true, "first_diagnostic_path": "/extra~10000~0雪", "input_unchanged": true, "last_diagnostic_path": "/extra~10099~0雪", "root_property_count": 104}
{"additional_property_count": 1000, "diagnostic_count": 1000, "diagnostic_counts": {"unknown_root_property": 1000}, "diagnostics_sorted_by_path": true, "first_diagnostic_path": "/extra~10000~0雪", "input_unchanged": true, "last_diagnostic_path": "/extra~10999~0雪", "root_property_count": 1004}
```

在这组合成输入上，四个规模的根属性数分别为 5、14、104、1004；每个额外属性都产生一个 `unknown_root_property`，诊断数分别为 1、10、100、1000。所有行均观察到路径已按字典序排列且校验前后输入相等。完整测试套件实际结果为 **`Ran 14 tests in 0.080s`**、**`OK`**，其中新增 3 项基准测试通过，既有 11 项测试仍通过。`0.080s` 只是本次测试套件运行报告，不是基准耗时或性能目标。

### 任务 1.9 限制

- 本实验只记录计数和确定性行为，没有测量校验耗时、吞吐量或内存，也没有设置 SLA、性能预算或通过门槛；不能从这些计数推断时间复杂度、生产容量或性能结论。
- 阶梯只改变同一有效合成根对象的额外属性数量，属性名和值按固定规则生成；它不代表真实项目的字段分布、值大小、嵌套深度或错误组合。
- 基准调用的是本主题隔离的根类型/额外属性校验器，不是完整 JSON Schema 引擎；四个已知根属性只作为共同输入，不在此实验中检查其缺失、类型或嵌套内容。
- 机器输出汇总诊断数、首尾路径和排序布尔值，没有逐条输出或断言所有规模的全部消息；单项精确诊断及两项排序由既有单元测试覆盖。
- `input_unchanged: true` 仅表示本次调用前后 Python 值相等，不证明序列化、并发共享或大型对象的内存行为。

### 任务 1.9 未验证假设

- 本实验暂定每个未知根属性都应聚合并产生一个诊断；超过 1000 个属性时是否仍应全量聚合、截断或设置上限尚未验证。
- 固定补零编号让路径排序便于观察，但真实属性名是否保持相同排序特征、Unicode 规范化是否影响路径和排序尚未验证。
- 额外属性数与诊断数在这四个点相等，不构成对任意规模或其他实现均成立的线性关系假设；更大规模、不同数据分布和资源约束均未实验。
- 严格拒绝及全量诊断是否是长期产品语义仍未决定；本基准不构成 Specry 架构或契约批准。
