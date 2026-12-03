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

## 任务 1.11：固定种子的 JSON mutation corpus

### 方法与本地复现

本节只记录可替换 Phase-0 原型的输入语料生成，不批准 Specry Schema、诊断协议或架构。`spikes/spike-08-decomposer-validator/src/generate_topic_01_mutations.py` 读取本主题共同有效夹具，为每个案例深拷贝基础文档，并用局部 `random.Random(80111)` 生成额外字段名和选择非数组替代值。固定种子不会修改 Python 全局随机状态。

输出 `spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json` 记录格式标识、主题、种子、基础夹具路径和 12 个案例。每个案例包含完整变异文档、稳定 ID、变异类别及 JSON Pointer：四个根字段各有一个 `missing_field` 和一个 `type_changed`，另有四个 `additional_field`。缺失案例只删除声明字段；额外字段案例只增加声明字段；类型案例只把声明根数组替换为 `null`、布尔、数值、字符串或对象中的一种。每个案例因此仍是可独立解析的 JSON，而不是 JSON Patch、畸形文本或诊断结果。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/generate_topic_01_mutations.py
sha256sum spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json
python -B spikes/spike-08-decomposer-validator/src/generate_topic_01_mutations.py
sha256sum spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json >/dev/null
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

生成器以排序键、两空格缩进、UTF-8、LF 和末尾换行序列化。`tests/test_generate_topic_01_mutations.py` 还检查直接构建结果与提交夹具相等、三类变异及四个根字段的覆盖、每个文档只发生声明的单项变化，并在不同 `PYTHONHASHSEED` 下通过 CLI 连续生成两次后比较字节内容。

### 观察结果

- 2026-12-03 实际连续执行两次默认生成命令，两个 SHA-256 均为 `10696786cc36a6b7f57aa4cc712253dc7aa2bea0e3bb6350f769f9168a012326`；随后 `python -m json.tool` 解析成功。
- 生成结果包含 12 个案例，三类计数均为 4。四个缺失与四个类型案例的 `path` 分别覆盖 `/ideas`、`/architecture`、`/flows`、`/tasks`；本次固定种子的类型结果依次为字符串、字符串、布尔和数值。
- 完整测试命令实际输出 **`Ran 17 tests in 0.163s`**、**`OK`**，无失败或跳过。其中新增 3 项测试通过，既有 14 项测试仍通过；耗时仅为本次运行记录。
- 所有输入和生成过程均使用本地合成数据与 Python 标准库，没有调用外部模型、付费 API 或公网服务。

### 任务 1.11 限制

- 语料只从同一个最小有效根文档派生，只覆盖四个已知根数组的单字段缺失、单个额外根字段和根数组类型改变；不代表真实项目分布，也不覆盖嵌套字段、数组项、多个同时发生的缺陷、畸形 JSON 或重复键。
- 本任务只生成并检查输入语料，没有扩展 `validate_document` 来诊断缺失字段或类型变化，也没有验证 JSON Schema 与手写 validator 对这些案例的逐项 parity；这些属于后续任务范围。
- 字节一致性在当前本地 Python/Linux 环境及两个不同 `PYTHONHASHSEED` 进程中验证；未声称跨 Python 版本、操作系统或基础夹具变更后仍保持相同字节。
- 固定种子保证当前生成规则可重放，不保证随机选择具有统计代表性；本次 12 个案例也不是覆盖率、性能或生产容量证据。

### 任务 1.11 未验证假设

- 暂定“每个案例只改变一个条件”便于后续归因，但真实消费者是否需要多错误组合、操作序列或更紧凑的 Patch 表示尚未验证。
- 暂定 `format`、`kind`、`path`、`document`、`from_type` 和 `to_type` 足以支持后续本地实验；该语料格式及其字段命名不是稳定或已批准的 Specry 契约。
- 暂定这四类根数组及三种变异类别足以为任务 1.14 的 Schema/validator parity 提供输入；实际诊断聚合、排序和跨字段语义仍需后续实验验证。

## 任务 1.12：root object 与引用/依赖图的 cross-field 回归

### 方法与本地复现

本节只记录可替换 Phase-0 原型的组合实验，不批准 Specry Schema、诊断协议或架构。`spikes/spike-08-decomposer-validator/src/topic_01_cross_field.py` 提供独立组合入口：先调用本主题 `root_object_与_additional_properties.py` 的根类型/额外属性检查，再调用仓库现有 `spikes/spike-03-decomposer-contract/validator.py` 的结构与引用目标存在性检查。非对象根值只返回一次 `invalid_document`，避免两个入口重复报告同一根错误。除此之外，本任务没有修改两个被组合的校验器。

本地命名夹具为：

- `spikes/spike-08-decomposer-validator/fixtures/topic-01-cross-field-valid.json`：一个 Idea、两个架构记录、一个 Flow 和两个 Task 的合成图，包含合法任务依赖；所有根属性均已声明。
- `spikes/spike-08-decomposer-validator/fixtures/topic-01-cross-field-invalid.json`：在相同图上只加入额外根属性 `unexpected`，把 `/architecture/0/ideaRefs/0` 改为不存在的 Idea ID，并把 `/tasks/1/dependsOn/0` 改为不存在的 Task ID。

回归测试位于 `spikes/spike-08-decomposer-validator/tests/test_topic_01_cross_field.py`。从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 无效夹具实际返回三项诊断：`unknown_root_property` 的路径为 `/unexpected`；来源想法的 `dangling_reference` 路径为 `/architecture/0/ideaRefs/0`；任务依赖的 `dangling_reference` 路径为 `/tasks/1/dependsOn/0`。路径分别定位额外根属性、触发悬空来源引用的数组元素和触发悬空依赖的数组元素，而不是只定位所属记录或根对象。
- 有效夹具返回 `[]`。将两个任务倒序形成合法前向依赖后仍返回 `[]`，说明组合入口保留了先收集 ID 再检查依赖的既有行为。
- 非对象根值只返回一个 `invalid_document`，路径为根路径 `""`。有效、无效和前向依赖案例均断言校验前后输入相等。
- 2026-12-03 实际运行上述完整命令，结果为 **`Ran 21 tests`、`OK`**，无失败或跳过；其中本任务新增 4 项测试，既有 17 项测试仍通过。所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 任务 1.12 限制

- 本实验组合的是根额外属性检查与 Spike 03 已实现的目标存在性检查，不是通用 JSON Schema 引擎，也没有新增嵌套 `additionalProperties`、全局 ID 唯一性、任务自依赖或 DAG 环路检测。
- 无效夹具同时包含三类已知缺陷，只用于验证组合后诊断仍可定位；没有覆盖深度、超大数组、诊断数量上限或任意多错误排序，也不推断真实项目中的错误分布。
- 当前输出顺序是根诊断在前、Spike 03 遍历诊断在后的本地组合结果；本任务没有定义跨所有校验主题的全局诊断排序协议。
- 组合入口直接读取仓库内 Spike 03 原型，因此本次结果依赖该本地文件当前的已实现子集；没有验证它独立演化后的兼容策略，也没有执行外部技能/平台解析或验收断言。

### 任务 1.12 未验证假设

- 暂定把额外根属性与引用/依赖目标错误聚合返回，且保留各自 RFC 6901 路径；这是否是长期产品所需的聚合、首错或排序语义尚未验证。
- 暂定复用 Spike 03 的 `dangling_reference` 分类和中文消息用于本实验；其长期稳定性、本地化及机器消费兼容性仍未决定。
- 合法前向依赖与悬空目标检查只在这份固定合成图上得到回归验证；真实项目是否需要自依赖、环路、跨阶段引用或不同 ID 作用域规则仍是未决问题。

## 任务 1.13：深度、数组长度与多错误聚合边界组合

### 方法与本地复现

本节只记录可替换 Phase-0 原型的本地合成边界实验，不批准 Specry Schema、诊断协议、资源限制或架构。新增回归位于 `spikes/spike-08-decomposer-validator/tests/test_topic_01_boundary_combinations.py`，继续调用任务 1.12 的 `topic_01_cross_field.validate_document`；被测输入是已解析的 Python 值，不经过 JSON 文本解析或序列化。

测试用迭代构造器生成深度为 `sys.getrecursionlimit() + 25` 的 `{"nested": ...}` 链，放在额外根属性 `alpha` 下。另一个额外根属性为 `zeta`；`ideas` 同时放入 257 个非对象项，`architecture` 放入一个同时含空陈述、悬空来源想法引用和非法决定状态的记录。这个组合预期聚合 262 项诊断：2 项 `unknown_root_property`、257 项 `invalid_record`，以及各一项 `invalid_text`、`dangling_reference` 和 `decision_must_be_confirmed`。

测试逐项断言完整诊断列表，并在同一输入上重复校验、再把根字段按相反插入顺序构造浅拷贝后校验。三次结果必须完全一致；顺序固定为 `/alpha`、`/zeta`，随后是 `/ideas/0` 至 `/ideas/256` 的数组遍历顺序，最后是 `/architecture/0/statement`、`/architecture/0/ideaRefs/0`、`/architecture/0/status`。测试还迭代检查深链叶值未变，并断言 257 个无效数组项未被改写。

独立的长度阶梯以共同有效夹具为基础，把 `ideas` 替换成长度为 0、1、257 的合成数组；非空数组使用唯一合成 ID 和非空陈述。每个长度均在原根字段顺序和反转顺序下调用组合入口。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 2026-12-03 实际运行上述完整命令，结果为 **`Ran 23 tests in 0.141s`**、**`OK`**，无失败或跳过；其中本任务新增 2 项测试，既有 21 项测试仍通过。耗时仅为本次运行记录。
- 超过当前 Python 递归上限 25 层的额外属性值没有导致 `RecursionError` 或其他递归崩溃。现有组合入口无需新增递归、深度特殊分支或数组长度分支即通过测试。
- 多错误案例实际返回预期的 262 项诊断；重复调用和反转根字段插入顺序后的完整列表逐项相等。数组诊断保持数值索引遍历顺序，未观察到字典或集合的哈希迭代顺序影响输出。
- 长度 0、1、257 的三组 `ideas` 输入在两种根字段插入顺序下均返回 `[]`。其中长度 0 的结果只代表现有手写校验子集没有诊断，不代表满足 Schema 草案的 `minItems: 1`。
- 所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 任务 1.13 限制

- 深度案例只覆盖**额外根属性的值**。根校验器在拒绝该属性时不递归遍历其值；本实验没有验证深层已知字段、任意嵌套 Schema、循环 Python 引用、JSON 解析/序列化或递归 Schema 引擎。
- 长度阶梯只改变 `ideas`，多错误案例另含一个架构记录；没有测试所有根数组的组合长度、超大数组、内存上限或性能门槛。长度 0 的零诊断暴露了现有子集未执行 `ideas.minItems`，不能解释为 Schema/validator parity。
- 稳定顺序是当前组合入口的“根诊断在前、Spike 03 分阶段遍历诊断在后”语义，不是所有路径的全局字典序，也不是跨其他校验主题的统一协议。测试没有覆盖诊断截断、错误数量上限或消费者重排。
- 测试避免了会对深链自身递归的 `copy.deepcopy` 和 JSON 编解码，因此“无递归崩溃”严格限于组合校验函数及上述已解析输入，不能外推到整个工具链。

### 任务 1.13 未验证假设

- 本实验暂定多错误应全量聚合并保持当前组合顺序；真实消费者是否需要首错、截断、优先级、全局路径排序或错误预算尚未验证。
- 超过递归上限的未知属性值可直接拒绝而无需遍历，只是当前隔离原型的行为；长期契约是否要求检查未知属性内部或报告嵌套位置尚未决定。
- 0、1、257 是合成边界观察点，不是已批准的最小值、最大值、容量或 SLA；真实项目分布和资源限制仍未验证。
