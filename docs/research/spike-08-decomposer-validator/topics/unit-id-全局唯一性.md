# unit ID 全局唯一性：证据基线

## 范围

本文对应任务 3.1，只建立“unit ID 全局唯一性”的可替换 Phase-0 证据基线，不批准 Specry 生产 API、存储格式、诊断协议或架构。路径均相对仓库根目录；证据来自当前仓库文件和本地合成数据，没有调用外部模型、付费 API 或公网服务。

本 change 的研究边界见 `openspec/changes/spike-08-decomposer-validator/proposal.md:24-26`、`openspec/changes/spike-08-decomposer-validator/design.md:19-24`；仓库观察、合成结果、假设和未决决策的分类要求见 `openspec/changes/spike-08-decomposer-validator/specs/decomposer-contract-validation/spec.md:27-34`。

## Evidence

### 仓库来源路径与观察结果

| 来源路径 | 可定位内容 | 仓库观察 |
| --- | --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:13-39` | 四个 unit 根数组 | `ideas`、`architecture`、`flows`、`tasks` 分别包含对应记录；这些数组没有声明 `uniqueItems`。即使对记录数组使用 `uniqueItems`，也不能直接等同于按 `id` 跨记录查重。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-62` | 公共 ID 与引用定义 | unit ID 只被约束为 `minLength: 1` 的字符串；`uniqueItems: true` 出现在 `references` 和 `optionalReferences` 上，约束的是引用数组元素，不是 unit 定义的全局 ID 唯一性。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:64-113` | Idea 与 Architecture 记录 | 两类对象均必填 `id`，并引用公共非空字符串定义；这里没有跨对象或跨数组的唯一性断言。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:158-213` | Flow 与 Task 记录 | 两类对象同样必填 `id`；Task 的 `dependsOn` 等引用字段不构成新的 unit 定义。 |
| `spikes/spike-03-decomposer-contract/validator.py:144-177` | 手写 validator 的 ID 收集 | ID 按四个根数组分别放入四个 `set`；对象缺少 `id` 得到 `missing_id`，非字符串或空字符串得到 `invalid_id`，有效 ID 直接加入对应集合，此段没有重复检测分支。分类型集合也不会把同一 ID 的跨类型出现合并为一个全局命名空间。 |
| `docs/research/spike-03-decomposer-contract/validator.md:5-15` | 校验器接口和遍历方式 | `validate_document(document)` 接收已解析值并返回诊断字典列表；所有对象 ID 先收集再检查任务依赖。这是只读手写子集，不是通用 JSON Schema 引擎。 |
| `docs/research/spike-03-decomposer-contract/validator.md:33-39` | 已实现范围限制 | 既有研究明确列出“对象 ID 重复”未覆盖；精确诊断消息也尚不代表稳定协议。 |
| `docs/research/spike-03-decomposer-contract/schema.md:84-95` | Schema 限制与命名假设 | 既有研究把跨数组 ID 唯一性留给后续校验器，并指出 `minLength: 1` 不排除纯空白字符串，ID 命名规则尚未确定。 |
| `docs/research/spike-03-decomposer-contract/validator.md:41-46` | 未验证假设 | 既有研究明确指出“ID 唯一性作用域”未确定，不应从该 Spike 推断生产架构。 |

### 输入契约

现有材料包含两层不可混同的输入约定：

1. **Schema 草案约定**：输入是 JSON 文档；unit 是 `ideas`、`architecture`、`flows`、`tasks` 四个数组中的记录对象。每类记录的 `id` 必填且为非空字符串。当前 Schema 没有声明这些 ID 在单个数组或四个数组之间唯一，因此“符合当前 Schema”不能推出“unit ID 全局唯一”。
2. **Spike 03 手写 validator 实际输入**：`validate_document(document)` 接收已解析的 Python 值，不负责读取文件或解析 JSON 文本。它检查 ID 是否存在且为非空字符串，再按根数组分别收集；当前不把重复 ID 本身分类为错误。

后续 Spike 08 验收例采用的**探索性工作定义**是：只把上述四类记录视为 unit 定义，把四类记录的 `id` 放入同一个全局命名空间；`ideaRefs`、`architectureRefs`、`flowRefs`、`dependsOn` 等字段中的 ID 是引用，不额外计为 unit 定义。这个工作定义不是现有 Schema 已表达的规则，也不是已批准产品语义。

### 输出契约

现有 `validate_document(document)` 返回诊断字典列表，每项具有 `code`、RFC 6901 `path` 和 `message`。没有诊断时返回 `[]`，但这只表示已实现子集未报告问题；尤其在当前未实现 ID 查重的情况下，`[]` 不能作为全局唯一性的证明。

当前 ID 结构诊断使用 `missing_id` 或 `invalid_id`，路径指向对应记录的 `/id` 属性。仓库没有现成的重复 unit ID 诊断码、消息或排序约定。后续 Spike 08 的稳定诊断码和精确消息由任务 3.6 定义，本基线只要求验收例能判定重复是否被发现、定位是否正确以及输入是否保持不变。

### 本地合成观察

以下只读探测从仓库根目录执行；`-I -B` 避免写入字节码，未创建夹具、原型或测试文件。`valid` 同时作为下文 Acceptance 的共同有效输入：

```bash
python -I -B - <<'PY'
import copy
import json
import runpy

validate_document = runpy.run_path("spikes/spike-03-decomposer-contract/validator.py")["validate_document"]
valid = {
    "ideas": [{"id": "idea.synthetic.unique", "statement": "Synthetic idea."}],
    "architecture": [{
        "id": "architecture.synthetic.unique",
        "ideaRefs": ["idea.synthetic.unique"],
        "kind": "decision",
        "status": "confirmed",
        "statement": "Synthetic architecture decision.",
    }],
    "flows": [{
        "id": "flow.synthetic.unique",
        "architectureRefs": ["architecture.synthetic.unique"],
        "description": "Synthetic flow.",
    }],
    "tasks": [{
        "id": "task.synthetic.unique",
        "flowRefs": ["flow.synthetic.unique"],
        "description": "Synthetic task.",
        "assertions": [{
            "description": "Run a synthetic local check.",
            "expected": "The synthetic check passes.",
        }],
    }],
}
within_tasks = copy.deepcopy(valid)
within_tasks["tasks"].append(copy.deepcopy(within_tasks["tasks"][0]))
across_collections = copy.deepcopy(valid)
across_collections["tasks"][0]["id"] = across_collections["flows"][0]["id"]
for name, document in (
    ("valid", valid),
    ("duplicate_within_tasks", within_tasks),
    ("duplicate_across_collections", across_collections),
):
    before = copy.deepcopy(document)
    diagnostics = validate_document(document)
    print(json.dumps({
        "case": name,
        "diagnostics": diagnostics,
        "unchanged": document == before,
    }, ensure_ascii=False, sort_keys=True))
PY
```

2026-12-03 实际输出：

```jsonl
{"case": "valid", "diagnostics": [], "unchanged": true}
{"case": "duplicate_within_tasks", "diagnostics": [], "unchanged": true}
{"case": "duplicate_across_collections", "diagnostics": [], "unchanged": true}
```

这三个结果只代表现有 Spike 03 validator 对内联合成输入的实际行为：两个重复案例均被静默接受。它们不表示 Spike 08 已实现查重，也不表示当前 Schema 已声明全局唯一性。

## Unknown

1. **全局唯一性的作用域尚未决定。**`docs/research/spike-03-decomposer-contract/validator.md:41-46` 明确将“ID 唯一性作用域”列为未确定项。当前 validator 按根数组分别建立 ID 集合，只描述了引用目标的查找实现，不能据此认定产品已经选择分类型命名空间；同样，任务名称中的“全局”也不构成跨四类记录共享命名空间的产品批准。下文 Acceptance 为形成可判定的隔离实验，暂采用四类 unit 共享命名空间，并用 A3 与分类型查重策略作区分；长期应采用全文档原始 ID 还是 `(collection, id)` 仍待独立决策。

## Acceptance

以下是后续 Spike 08 原型的**探索性验收预期**，不是当前 Spike 03 已满足的行为，也不是已批准产品契约。共同有效输入为上述 `valid` 值；每个无效案例都从它的深拷贝开始，只增加或修改指定 unit ID。遍历顺序暂按 `ideas`、`architecture`、`flows`、`tasks` 及各数组索引递增，重复诊断指向首次出现之后的那个 `/id` 属性。

| 编号 | 合成输入变化 | 可判定预期输出 | 当前 Spike 03 观察 |
| --- | --- | --- | --- |
| A1 | 不修改共同有效输入；四个 unit ID 各不相同 | 返回 `[]`，且校验前后输入相等。 | 已满足：本地探测返回 `[]`，输入未变；这同时确认共同输入未触发其他已实现诊断。 |
| A2 | 将 `/tasks/0` 深拷贝追加为 `/tasks/1`，两项因此都使用 `task.synthetic.unique`；其余内容不变 | 返回且仅返回一个重复 ID 诊断；`path == "/tasks/1/id"`，`code` 为非空字符串，`message` 明确包含重复值 `task.synthetic.unique`；输入不被修改。 | 未满足：本地探测返回 `[]`，同数组重复被忽略。 |
| A3 | 只把 `/tasks/0/id` 改为已有 Flow ID `flow.synthetic.unique`，其余内容不变 | 返回且仅返回一个重复 ID 诊断；`path == "/tasks/0/id"`，`code` 为非空字符串，`message` 明确包含重复值 `flow.synthetic.unique`；输入不被修改。 | 未满足：本地探测返回 `[]`，跨数组重复被忽略。 |

A2 可区分“检查重复”与“只收集 ID”，A3 进一步区分“每个数组各自查重”与“四类 unit 共享一个全局命名空间”。三例都断言诊断总数和输入不变性；非空 `code` 与消息包含重复值的判据足以验证可诊断性，同时避免在任务 3.1 提前固定任务 3.6 的精确诊断协议。

## 限制

- 证据只覆盖当前 Spike 03 Schema、手写 validator、既有研究说明和三个内联合成输入；未使用真实项目数据、外部 Schema 引擎、外部模型或网络服务。
- 合成探测未覆盖空 ID、错误类型、多个重复组、同一 ID 出现三次以上、重复 JSON 键、畸形 JSON 文本、大小写、空白或 Unicode 规范化，也没有验证多错误排序、诊断数量上限或性能。
- A1 的零诊断只表示当前手写子集接受该输入，不证明所有 Schema 约束均已由 validator 执行；A2 与 A3 的零诊断是当前缺少查重的观察，不是可接受性的产品结论。
- 本任务只运行只读现状探测，没有创建 Spike 08 夹具、原型或单元测试；任务 3.1 未要求运行测试套件，因此本次没有运行 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`。

## 未验证假设

- Acceptance 暂定把重复诊断定位到首次之后的 `/id` 属性；该定位方式仅用于后续隔离实验，长期是否报告全部出现位置、只报告首处或首错返回尚未验证。
- 验收例暂定原始 ASCII 字符串精确相等即构成重复；真实 ID 是否需要大小写、空白、Unicode 规范化或转义规则尚未验证。
- 本基线暂定复用 `code`、RFC 6901 `path` 和 `message` 的诊断形状；其长期机器消费、本地化及行列信息映射需求尚未评估。
- 所有验收预期都以输入已完成 JSON 解析为前提；解析失败、重复键和非 JSON Python 值是否共用诊断协议不在本主题基线内。

## 任务 3.6：稳定诊断与排序实验

### 探索性诊断与排序约定

本实验在 `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py` 中把重复 unit ID 的分类固定为 `duplicate_unit_id`。`path` 指向首次定义之后当前重复记录的 `/id` 属性；完整消息为 `unit ID '{id}' 重复，首次定义位于 {firstPath}。`，同时保留重复值和首次定义路径。`seen_ids` 由集合改为 ID 到首次路径的映射，以支持该定位消息。

首次定义仍按 Acceptance 的固定遍历顺序确定。返回前所有诊断按 `path` 的字符串字典序升序排列。`spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py` 不再只检查非空错误码或消息子串，而是对同数组、跨数组案例的完整诊断字典使用相等断言；多错误案例在四类数组各追加一个重复记录，精确要求路径顺序为 `/architecture/1/id`、`/flows/1/id`、`/ideas/1/id`、`/tasks/1/id`，并反转根字段插入顺序后要求完整列表不变。

### 本地复现

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 新增预期测试后、修改实现前实际运行上述命令，结果为 `Ran 79 tests in 1.726s`、`FAILED (failures=3)`；失败仅是本主题两条消息缺少首次定义路径以及多错误列表仍按遍历顺序排列，其余 76 项通过。这次失败用于确认测试能区分旧行为，不是最终验收结果。
- 记录首次定义路径并在返回前按 `path` 排序后，2026-12-03 实际运行上述完整命令，结果为 **`Ran 79 tests in 1.801s`、`OK`**，无失败或跳过。本主题 4 项测试全部通过，完整错误码、路径、消息和四组诊断排序均与预期精确相等，两个根字段顺序下结果一致且输入未被修改。
- 所有输入均为本地合成数据；实现和测试没有调用外部模型、付费 API 或公网服务。上述耗时只是本次 unittest 报告，不是性能目标。

### 任务 3.6 限制

- 观察只覆盖已解析的本地合成 Python 值、同数组单个重复、跨数组单个重复和四类数组各一个重复；没有覆盖同一 ID 三次以上、无效 ID 类型、空值、大小写、空白、Unicode 规范化、重复 JSON 键或真实项目分布。
- 当前位置是 JSON Pointer，不是 JSON 文本的行列号；当前稳定排序只定义本主题 `validate_document` 返回列表的 `path` 字典序，不是跨主题全局排序协议，也不表示数组索引采用自然数排序。
- 完整套件通过只证明本次 79 项本地回归通过，不证明完整 JSON Schema parity、引用/依赖图正确性、诊断本地化或生产消费者兼容性。

### 任务 3.6 未验证假设

- 暂定只把首次之后的定义报告为重复，并在消息中保留首次路径；长期是否报告所有出现位置、聚合每个重复组或首错返回尚未验证。
- 暂定 `duplicate_unit_id`、当前中文消息模板和 `path` 字典序适合本隔离实验的机器断言；长期命名、本地化、跨版本兼容及新增诊断类别的排序规则尚未验证，也不是已批准的 Specry 决策。
- 本任务不决定全文档 ID 与 `(collection, id)` 两种长期唯一性作用域，也不批准 Specry 生产 API、诊断协议或架构。

## 任务 3.7：空值与 Unicode 边界实验

### 合成案例与探索性预期处理

本任务新增三个本地合成 JSON 夹具，并在 `spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py` 中直接断言边界构造、完整处理和输入不变性。这里的输入都是已解析 JSON 值；预期仅属于当前隔离的 unit ID 查重入口。

| 夹具 | 固定边界 | 预期处理 |
| --- | --- | --- |
| `spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-null.json` | Idea 与 Task 的 `id` 都为 `null` | 非字符串 ID 不进入 `seen_ids`，两个 `null` 不被报告为重复；返回 `[]`，输入保持不变。 |
| `spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-empty.json` | Idea 与 Task 的 `id` 都为空字符串 | 空字符串不进入 `seen_ids`，两个空值不被报告为重复；返回 `[]`，输入保持不变。 |
| `spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-unicode.json` | Idea ID 为 `unit.é.雪`（`é` 是 U+00E9），Architecture ID 为 `unit.é.雪`（`e` 后接 U+0301）；Flow 与 Task ID 都为 `流程.雪.🧪` | 前两者原始字符串不同但 NFC 规范化后相同，不合并为重复；后两者原始字符串精确相同，只诊断 `/tasks/0/id`，首次路径为 `/flows/0/id`，消息原样保留 `流程.雪.🧪`。 |

`null` 测试用两个 `assertIsNone` 固定值，空字符串测试用两个 `assertEqual("", ...)` 固定值，两者都要求完整结果为 `[]` 且输入不变。Unicode 测试先断言两个规范化等价 ID 的原始字符串不相等、NFC 结果相等，再对精确重复项断言 `duplicate_unit_id`、路径和完整中文消息。这样零诊断不会被误读为“没有构造边界值”，Unicode 案例也能区分精确比较与规范化比较。

`spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:11-13` 已有非字符串/空字符串守卫，字典键比较已提供原始字符串精确相等语义。新增预期测试在该实现下直接通过，因此本任务没有修改原型逻辑；这是一项仓库观察，不是额外架构决策。

### 本地复现

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-null.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-unicode.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 2026-12-03 实际运行上述三条 `python -m json.tool` 命令，三个新增夹具均解析成功。
- 新增测试后实际运行完整 unittest 命令，结果为 **`Ran 82 tests in 1.717s`、`OK`**，无失败或跳过；相比修改前 79 项，新增 3 项分别为重复 `null`、重复空字符串和 Unicode 精确比较/规范化边界。既有 79 项也全部通过。
- 所有输入都是固定本地合成数据；解析和测试未调用外部模型、付费 API 或公网服务。耗时只是本次命令输出，不是性能目标。

### 限制

- `null` 与空字符串案例中的 `[]` 仅表示本专项查重器没有产生重复诊断，不表示这些 ID 符合非空字符串 Schema，也不表示文档整体有效。两份夹具只修改两个 ID、保留其他字段，因此原引用可能不再指向现存有效 ID；它们不是引用或图校验夹具。
- Unicode 案例只验证一对 NFC 等价的 Latin 字符和一组包含中文、Emoji 的精确重复；未覆盖 NFD/NFKC/NFKD 全矩阵、大小写折叠、空白 trim、不可见字符、易混淆字符或真实项目 ID 分布。
- 当前 Schema 只有 `minLength: 1`，没有已确认的 ID 长度上限，因此本任务没有虚构“上限”数值；也未覆盖同一 ID 三次以上、畸形 JSON、重复 JSON 键、解析行列或性能。
- `python -m json.tool` 只证明文本可解析；完整 82 项测试通过只证明当前本地回归结果，不证明完整 Schema parity、跨主题诊断协议或生产兼容性。

### 未验证假设

- 暂定 `null`、空字符串及其他非字符串 ID 的结构诊断由其他校验职责负责，本查重入口只跳过它们；长期是否由同一入口返回 `invalid_id`、如何聚合结构错误与重复错误尚未验证。
- 暂定 unit ID 使用原始字符串精确相等，不做 Unicode 规范化、大小写折叠或空白清理；长期命名与等价规则仍未决定。
- 暂定 Unicode 诊断消息保留原始 ID，且不另设转义或规范化表示；机器消费者、本地化及日志安全需求尚未评估。
- 这些合成案例与预期不构成已批准的 Specry 生产 API、Schema、诊断协议或架构。

## 任务 3.12：unit ID 查重与引用/依赖图组合回归

### 范围与组合方式

本任务只把本主题的 unit ID 全局查重与 Spike 03 的引用/任务依赖目标存在性检查组合，不扩展为完整 Schema validator 或通用图引擎。新增文件均位于本 Spike 两条输出目录内：

- `spikes/spike-08-decomposer-validator/src/topic_03_cross_field.py`：调用 `unit_id_全局唯一性.validate_document`，并从 Spike 03 validator 的结果中只保留 `dangling_reference`，合并后按 `path` 字符串字典序排序。非对象根值直接返回 Spike 03 的单项 `invalid_document`，避免调用只接受对象的专项查重器或重复报告根错误。
- `spikes/spike-08-decomposer-validator/fixtures/topic-03-cross-field-valid.json`：四个集合中的五个 unit ID 两两不同，两个 Task 之间存在合法依赖。
- `spikes/spike-08-decomposer-validator/fixtures/topic-03-cross-field-invalid.json`：在有效图的同类合成数据上同时放入一个悬空 Idea 引用、一个跨 Flow/Task 的重复 ID 和一个悬空 Task 依赖。
- `spikes/spike-08-decomposer-validator/tests/test_topic_03_cross_field.py`：精确断言有效结果、三条完整错误诊断、路径顺序、前向依赖、非对象根值及输入不变性。

### 仓库观察

- `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:9-29` 已按四类 unit 的固定遍历顺序查重，并把首次之后的重复定位到当前 `/id`；本任务没有修改这套规则。
- `spikes/spike-03-decomposer-contract/validator.py:144-177` 先收集各集合 ID，随后在 `spikes/spike-03-decomposer-contract/validator.py:179-279` 检查引用与依赖目标。因此，把有效夹具中的 Task 数组反转后，指向后出现 Task 的前向依赖仍能找到目标；这只是当前实现的观察。
- 与任务 2.12 一样，本组合只提取 Spike 03 的 `dangling_reference`，避免把该入口误描述为全量结构校验器。跨集合重复不会自动变成目标不存在：无效夹具中 Task 复用 Flow ID 后，`/tasks/0/flowRefs/0` 仍能在 Flow 集合找到目标，因此预期没有额外的悬空 `flowRefs` 诊断。

### 合成案例与可判定预期

| 触发字段 | 合成缺陷 | 精确预期分类与定位 |
| --- | --- | --- |
| `/architecture/0/ideaRefs/0` | 引用不存在的 `idea.synthetic.missing-source` | `dangling_reference`，路径指向该引用数组元素。 |
| `/tasks/0/id` | 从 `task.synthetic.unique` 改为已有 Flow ID `flow.synthetic.unique` | `duplicate_unit_id`，路径指向后出现的 Task `/id`，消息中的首次定义路径为 `/flows/0/id`。 |
| `/tasks/1/dependsOn/0` | 依赖不存在的 `task.synthetic.missing-prerequisite` | `dangling_reference`，路径指向该依赖数组元素。 |

三条预期诊断按上述路径的字符串字典序返回。测试同时断言完整 `code/path/message` 字典列表，而不是只检查错误数量或消息子串；有效与无效案例都使用深拷贝快照检查调用未修改输入。

### 本地复现与实际观察结果

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_03_cross_field.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际观察到：

- 定向命令为 **`Ran 4 tests in 0.001s`**、**`OK`**。
- 任务指定的完整命令为 **`Ran 98 tests in 3.002s`**、**`OK`**，无失败、错误或跳过；新增 4 项和既有 94 项均通过。
- 多错误案例实际返回且仅返回上述三条诊断，路径依次为 `/architecture/0/ideaRefs/0`、`/tasks/0/id`、`/tasks/1/dependsOn/0`；有效图和反转 Task 顺序后的前向依赖均返回 `[]`，所测输入调用前后相等。
- 所有输入均为固定本地合成 JSON；测试只使用 Python 标准库和仓库文件，没有调用外部模型、付费 API 或公网服务。上述耗时仅为本次 unittest 输出，不是性能目标或 SLA。

### 限制

1. 本组合只聚合重复 unit ID 和悬空引用/依赖目标，不执行完整 JSON Schema，也不保留 Spike 03 的缺失字段、无效字段、重复引用数组元素等其他诊断。有效夹具的 `[]` 只表示这个已实现的组合子集未报告问题。
2. 固定多错误案例只覆盖一个跨集合重复、一个 Idea 来源引用和一个 Task 依赖；没有覆盖所有引用字段、多重复组、多个图错误、无效 ID 类型与图错误的组合、深度、长数组、畸形 JSON 或行列映射。
3. 当前 Spike 03 只检查依赖目标是否存在；本任务没有新增自依赖、DAG 环路、重复 ID 导致的引用歧义或图可达性检查。Flow/Task 同 ID 的案例不能证明真实消费者如何解析这种冲突。
4. `path` 是 RFC 6901 JSON Pointer，排序是字符串字典序，不是数组索引自然数排序，也不是跨主题已批准的诊断协议。输入不变性只覆盖测试中的 Python 值相等。
5. 完整 98 项测试通过只说明当前本地合成回归结果，不证明真实项目分布、生产兼容性、性能或任务 3.13 及后续任务已完成。

### 未验证假设

- 暂定四类 unit 继续共享原始字符串命名空间，并只诊断首次之后的重复定义；长期唯一性作用域、ID 等价规则和报告哪些出现位置仍未决定。
- 暂定组合入口只保留 `dangling_reference` 并按 `path` 排序适合隔离实验；长期应聚合哪些校验职责、如何去重及采用何种全局诊断顺序尚未验证。
- 暂定把错误定位到重复记录的 `/id` 和具体引用/依赖数组元素足以满足本任务的可定位性；机器消费者是否还需要首次定义路径的结构化字段、行列号或关联诊断尚未评估。
- 本任务不批准 Specry 生产 Schema、校验器、引用解析语义、诊断协议或架构，也不决定后续任务是否沿用该组合方式。

## 任务 3.13：深度、数组长度与多错误聚合边界组合

### 方法与合成输入

`spikes/spike-08-decomposer-validator/tests/test_topic_03_boundary_combinations.py` 复用任务 3.12 的 `topic_03_cross_field.validate_document`，增加两项本地回归。长度阶梯把共同有效夹具的 `tasks` 替换为长度 0、1、257 的合成对象数组；非空数组使用互不相同的 Task ID、现存 Flow 引用和非空验收断言，并分别在原根字段顺序和反转插入顺序下校验。

多错误组合在同一已解析 Python 值中放入以下边界：

- `/ideas/0/id` 是迭代构造的 `{"nested": ...}` 深链，嵌套层数为测试进程的 `sys.getrecursionlimit() + 25`；不对包含该深链的文档执行 JSON 编解码或递归深拷贝。原 Architecture 的 `ideaRefs` 保持不变，因此原 Idea ID 不再注册为有效字符串 ID，预期产生一项悬空来源引用。
- `tasks` 包含 257 个对象，全部复用现存 Flow ID `flow.synthetic.unique`，预期每项各产生一个 `duplicate_unit_id`，首次定义路径均为 `/flows/0/id`。
- `/tasks/1/dependsOn/0` 指向不存在的 `task.synthetic.missing-prerequisite`，预期再产生一项 `dangling_reference`。

测试逐项构造并断言 259 条完整诊断，即 257 条重复 ID 与两条悬空引用。组合入口按 `path` 字符串字典序排序，所以数组索引不是数值顺序，且 `/tasks/1/dependsOn/0` 位于 `/tasks/1/id` 之前。测试要求连续两次调用及根字段反转后的调用返回完全相同的列表，并迭代检查深链叶值、长数组 ID 和依赖字段未被改写。

### 本地复现

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 2026-12-03 实际运行上述完整命令，结果为 **`Ran 100 tests in 3.235s`**、**`OK`**，无失败、错误或跳过；其中本任务新增 2 项测试，既有 98 项测试仍通过。`3.235s` 仅为本次运行记录，不是性能目标或 SLA。
- 超过当前 Python 递归上限 25 层的非字符串 ID 与 257 个重复 ID、两个悬空引用在同一输入中完成校验，本次未观察到 `RecursionError` 或进程崩溃。现有原型无需修改即通过测试。
- 多错误案例实际返回且仅返回预期的 259 条诊断；重复调用和根字段插入顺序反转后的完整列表逐项相等。长度 0、1、257 的三组 Task 数组在两种根字段顺序下均返回 `[]`，所测输入未被修改。
- 所有输入均为本地合成数据，执行只使用 Python 标准库和仓库文件，没有调用外部模型、付费 API 或公网服务。

### 任务 3.13 限制

- 深度案例只覆盖一个非字符串 `id` 值。专项查重器与 Spike 03 的文本检查只判断其类型，没有递归遍历深链；Spike 03 产生的 `invalid_id` 又被当前组合入口过滤，只保留由原引用失去目标而产生的 `dangling_reference`。因此本结果不证明通用深层字段遍历、循环引用处理、JSON 解析/序列化或递归 Schema 引擎安全。
- 测试避免对深链所在文档执行 `copy.deepcopy` 和 JSON 编解码；“无递归崩溃”严格限于组合校验函数及上述已解析输入。`sys.getrecursionlimit() + 25` 是当前解释器上的合成探针，不是可移植容量上限。
- 长度阶梯只改变 `tasks`，多错误案例只覆盖一个 257 项重复组；没有测试所有根数组的组合长度、多个大重复组、超大数组、内存上限或性能门槛。长度 0 的零诊断只表示当前组合子集未报告问题，不证明完整 Schema 或其他契约约束通过。
- 稳定顺序的观察范围是本次 259 条不同路径的诊断、重复调用及根字段反转；没有验证同一路径多诊断的次级排序、所有嵌套对象插入顺序或跨 Python 版本一致性。字符串字典序不是数组索引自然数排序，也不是长期诊断协议。

### 任务 3.13 未验证假设

- 本实验暂定多错误应全量聚合并以精确 `path` 字典序表达确定性；真实消费者是否需要首错、截断、优先级、数值路径排序或错误预算尚未验证。
- 以高于当前递归上限的 opaque 非字符串 ID 作为探针，只用于区分本组合是否发生递归遍历；是否需要通用迭代式遍历、显式最大深度或循环检测仍是未决问题。
- 0、1、257 是合成边界观察点，不是已批准的最小值、最大值、容量或 SLA；真实项目分布和资源限制仍未验证。
- 本任务只提供可替换 Phase-0 证据，不批准 Specry 生产 Schema、校验器实现、数组容量、深度保护、诊断协议或架构。
