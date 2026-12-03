# Spike 08：Decomposer Validator

本目录是可替换的 Phase-0 研究原型目录，不代表已批准的 Specry 生产 API、存储格式或架构。当前内容包含本地有效与无效合成夹具及对应的最小校验原型。

## root object 与 additional properties

有效夹具：`fixtures/root-object-与-additional-properties-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md` 中 Acceptance A1 的合成输入。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 只包含 `ideas`、`architecture`、`flows`、`tasks`，没有额外根属性。 |
| `ideas` | array | 必填且至少一项；本夹具包含一个合成 Idea。 |
| `ideas[0].id` | string | 合成 Idea 的标识符，值为 `idea.synthetic.root`。 |
| `ideas[0].statement` | string | 合成 Idea 的陈述，值为 `Synthetic root contract probe.`。 |
| `architecture` | array | 必填；本夹具为空。 |
| `flows` | array | 必填；本夹具为空。 |
| `tasks` | array | 必填；本夹具为空。 |

### 关系

- 四个数组是同一根对象下的并列字段，共同构成这份最小拆解文档。
- 文档只有一个 Idea，没有 architecture、flow 或 task 节点，因此不存在跨数组引用或依赖边。
- 探索性 Schema 草案的根对象使用 `additionalProperties: false`；本夹具通过只列出四个已知根字段满足该约束。

### 无效夹具与预期拒绝

无效夹具：`fixtures/root-object-与-additional-properties-invalid.json`。它在证据基线 Acceptance A2 的共同有效输入上仅新增根字段 `"unexpected": true`。

- **无效字段**：根属性 `unexpected`，JSON Pointer 为 `/unexpected`。
- **预期拒绝原因**：探索性 Schema 草案只允许 `ideas`、`architecture`、`flows`、`tasks` 四个根属性，并设置 `additionalProperties: false`；`unexpected` 是不允许的额外根属性，因此文档应被拒绝。
- **预期诊断**：返回且仅返回 `{"code": "unknown_root_property", "path": "/unexpected", "message": "根对象不允许额外属性 unexpected。"}`。

### 边界合成案例

两个边界夹具都在有效夹具的深拷贝语义上仅增加一个额外根属性，预期校验不修改输入：

| 夹具 | 边界输入 | 预期处理 |
| --- | --- | --- |
| `fixtures/root-object-与-additional-properties-boundary-empty.json` | 额外属性名为空字符串，属性值为 `null` | 额外属性不因空名或空值而被忽略；返回 `unknown_root_property`，`path` 为指向该空名属性的 `/`，而不是指向根值的空字符串。 |
| `fixtures/root-object-与-additional-properties-boundary-unicode.json` | 额外属性名为 `雪/配置~`，同时包含 Unicode 与 JSON Pointer 保留字符 | 返回 `unknown_root_property`；诊断消息保留原名，`path` 为 `/雪~1配置~0`，其中 `/`、`~` 分别转义为 `~1`、`~0`。 |

### 稳定诊断契约（探索性）

以下稳定性仅属于这个可替换的 Phase-0 原型，不构成 Specry 生产诊断协议。

| 条件 | `code` | `path` | `message` |
| --- | --- | --- | --- |
| 根值不是对象 | `invalid_document` | 空字符串，指向根值 | `拆解契约根值必须是对象。` |
| 根对象包含额外属性 | `unknown_root_property` | 该属性的 RFC 6901 JSON Pointer | `根对象不允许额外属性 {name}。`，其中 `{name}` 替换为原属性名 |

JSON Pointer 中的 `~` 转义为 `~0`，`/` 转义为 `~1`。多个额外属性诊断按 `path` 的字符串字典序升序返回，与输入对象的属性插入顺序无关；每项诊断都完整包含 `code`、`path` 和 `message`。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-unicode.json
```

### 观察结果

- 两个夹具均使用固定的本地合成数据，不依赖外部模型、付费 API、公网服务或真实项目资料。
- 有效夹具与证据基线的共同有效输入一致；无效夹具只引入一个额外根属性，使预期拒绝可明确归因于 `unexpected`。
- 2026-12-03 运行 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，实际执行 6 项测试并通过；其中空名/`null` 与 Unicode/保留字符两个边界案例均返回精确预期诊断且不修改输入。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明符合或违反 Schema，也不执行 Spike 03 或 Spike 08 校验器。
- 根对象专项测试覆盖非对象根值、单个未知根属性、两个未知根属性在相反插入顺序下的精确诊断和排序，以及空名/`null` 值和 Unicode/保留字符属性名边界；尚未覆盖属性名长度上限、Unicode 规范化等价或嵌套字段。跨数组引用及未知根字段与图错误的组合由任务 1.12 的独立组合原型另行覆盖。

### 未验证假设

- 严格拒绝额外根属性仍是后续实验沿用的探索性语义；长期扩展字段和版本兼容策略尚未验证。
- 当前诊断码、完整消息与 `path` 排序仅是本 Spike 的合成实验约定；长期兼容性、本地化需求及其他校验主题是否沿用该约定尚未验证。

### 固定种子 JSON mutation corpus（任务 1.11）

`fixtures/mutations/topic-01.json` 由 `src/generate_topic_01_mutations.py` 从上述有效夹具生成。生成器使用局部 `random.Random(80111)`，不依赖全局随机状态；排序键、固定两空格缩进和末尾换行使序列化结果稳定。该语料包含 12 个完整的合成 JSON 文档：

- 4 个 `missing_field`：分别移除 `ideas`、`architecture`、`flows`、`tasks`。
- 4 个 `additional_field`：分别加入一个由固定种子命名的额外根字段。
- 4 个 `type_changed`：分别把上述四个根数组替换为非数组 JSON 值，并记录 `from_type` 与 `to_type`。

每项包含 `id`、`kind`、JSON Pointer `path` 和完整的 `document`。每个案例相对共同有效夹具只引入其声明的一类缺陷；语料仅提供后续实验输入，不声明这些输入的校验诊断。

从仓库根目录重新生成并检查：

```bash
python -B spikes/spike-08-decomposer-validator/src/generate_topic_01_mutations.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/mutations/topic-01.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令默认覆盖 `fixtures/mutations/topic-01.json`；也可用 `--output` 指定隔离输出路径。2026-12-03 连续生成两次的 SHA-256 均为 `10696786cc36a6b7f57aa4cc712253dc7aa2bea0e3bb6350f769f9168a012326`，JSON 解析成功；完整测试实际为 `Ran 17 tests in 0.163s`、`OK`，其中新增 3 项语料测试。

## 任务 1.12：cross-field 组合回归

`src/topic_01_cross_field.py` 组合本主题的严格根属性检查和 Spike 03 的引用/任务依赖目标存在性检查。`fixtures/topic-01-cross-field-valid.json` 是有效合成图；`fixtures/topic-01-cross-field-invalid.json` 同时包含额外根属性、悬空来源想法引用和悬空任务依赖。`tests/test_topic_01_cross_field.py` 断言对应错误路径分别为 `/unexpected`、`/architecture/0/ideaRefs/0` 和 `/tasks/1/dependsOn/0`，并覆盖有效图、合法前向依赖、非对象根值不重复诊断及输入不变性。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 `Ran 21 tests`、`OK`。该组合仍是可替换 Phase-0 实验，不覆盖全局 ID 唯一性、自依赖或 DAG 环路，不构成 Specry 生产契约或架构批准；详细证据边界、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md` 的任务 1.12 一节。

## 任务 1.13：深度、数组长度与多错误聚合边界组合

`tests/test_topic_01_boundary_combinations.py` 为任务 1.12 的组合入口增加两项回归：一项覆盖 `ideas` 长度 0、1、257 及根字段反转插入顺序；另一项把高于 Python 递归上限 25 层的未知属性值、257 个无效数组项和多个不同类别错误放在同一输入中。后者逐项断言 262 项诊断，并要求重复调用及根字段反转后的结果完全一致。深链由迭代构造，测试不调用 JSON 编解码或递归深拷贝。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 23 tests in 0.141s`**、**`OK`**，无失败或跳过；新增 2 项和既有 21 项均通过。未观察到递归崩溃，聚合诊断顺序稳定。现有组合实现无需修改。

这些观察只适用于已解析的本地合成值和当前隔离原型。长度 0 返回零诊断不代表满足 Schema 的 `ideas.minItems: 1`；深度结果不覆盖 JSON 解析、深层已知字段或循环引用；当前顺序也不是跨主题全局排序协议。详细方法、观察结果、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md` 的任务 1.13 一节。本任务不构成 Specry 生产契约或架构批准。

## 任务 1.16：诊断码、行列与 CLI exit code 联合回归

`src/topic_01_diagnostic_cli.py` 在现有组合校验入口外增加隔离 CLI。`--format json` 输出结构化诊断，`--format text` 输出同一诊断的文本形式；两者共享 `code/path/message/line/column`。有效输入、契约诊断和 JSON 解析错误的退出码分别为 0、1、2。可解析输入的位置为诊断路径对应 JSON 值的 1-based 起始行列；解析错误的位置来自 `JSONDecodeError`。

```bash
python -B spikes/spike-08-decomposer-validator/src/topic_01_diagnostic_cli.py --format json spikes/spike-08-decomposer-validator/fixtures/topic-01-cross-field-invalid.json
python -B spikes/spike-08-decomposer-validator/src/topic_01_diagnostic_cli.py --format text spikes/spike-08-decomposer-validator/fixtures/topic-01-cross-field-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 最终实际运行结果为 **`Ran 33 tests in 0.741s`**、**`OK`**。新增 3 项回归通过真实子进程联合断言错误码、精确行列和退出码；无效文档在 JSON 与文本中的完整诊断列表相等，畸形 JSON 在两种格式中均为 `invalid_json`。详细观察、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/findings/topic-01-diagnostics.md`。本任务不构成 Specry 生产诊断协议或架构批准。

## 任务 1.17：schema、图检查与迁移纵向 fixture

`fixtures/topic-01-vertical-migration.json` 在同一本地合成夹具中包含迁移前后 JSON Schema、四类声明式图检查、四步字段重命名以及预期 ID/边快照。`src/topic_01_vertical_migration.py` 执行深拷贝迁移并生成规范化 `relation/from/to` 边；`tests/test_topic_01_vertical_migration.py` 还调用现有组合校验器检查迁移后文档，并用缺失 ID 与悬空引用两个负例确认 Schema 和图检查生效。

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-01-vertical-migration.json >/dev/null
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 36 tests in 0.785s`**、**`OK`**。迁移前后 5 个关键实体 ID 与 5 条规范化边逐项一致，迁移结果等于 `expectedAfter`，输入夹具未被修改。该观察只覆盖本合成字段重命名案例，不批准 Specry 版本迁移协议或架构；限制和未验证假设见 `docs/research/spike-08-decomposer-validator/findings/topic-01-vertical-migration.md`。

## 嵌套必填字段

有效合成夹具：`fixtures/嵌套必填字段-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/嵌套必填字段.md` 中 Acceptance A1 的共同有效输入，仅用于任务 2.2 的可替换 Phase-0 实验。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 包含 `ideas`、`architecture`、`flows`、`tasks` 四个并列数组，各有一项合成记录。 |
| `ideas[0]` | object | 包含必填的 `id`、`statement`，描述一个合成 Idea。 |
| `architecture[0]` | object | 包含必填的 `id`、`ideaRefs`、`kind`、`status`、`statement`；本例为已确认的 `decision`。 |
| `flows[0]` | object | 包含必填的 `id`、`architectureRefs`、`description`。 |
| `tasks[0]` | object | 包含必填的 `id`、`flowRefs`、`description`、`assertions`；可选的 `dependsOn`、`skillRefs`、`platformRefs` 保持省略。 |
| `tasks[0].assertions[0]` | object | 包含第二层嵌套对象中必填的 `description`、`expected`，描述合成检查及其预期结果。 |

### 关系

- `/architecture/0/ideaRefs/0` 引用 `/ideas/0/id`，值为 `idea.synthetic.nested`。
- `/flows/0/architectureRefs/0` 引用 `/architecture/0/id`，值为 `architecture.synthetic.nested`。
- `/tasks/0/flowRefs/0` 引用 `/flows/0/id`，值为 `flow.synthetic.nested`。
- `/tasks/0/assertions/0` 从属于该任务，通过 `description` 与 `expected` 表达验收意图；它不是独立任务，也不表示存在检查执行器。

### 无效夹具与预期拒绝

无效夹具：`fixtures/嵌套必填字段-invalid.json`。它在有效夹具的深拷贝语义上仅删除 `tasks[0].assertions[0].expected`，其余字段和引用关系不变。

- **无效字段**：缺失的 `tasks[0].assertions[0].expected`，JSON Pointer 为 `/tasks/0/assertions/0/expected`。
- **预期拒绝原因**：探索性 Schema 草案要求每个任务断言对象必须同时包含 `description` 和 `expected`；该夹具的断言只保留 `description`，缺少必填字段 `expected`，因此文档应被拒绝并定位到上述路径。
- 任务 2.6 已在下节固定本原型缺失字段诊断的精确分类、消息和排序；这些约定仅用于可替换的 Phase-0 实验。

### 稳定诊断契约（任务 2.6，探索性）

缺失字段诊断指向缺失属性本身的 JSON Pointer，而不是只指向父对象。下表中 `{recordPath}`、`{taskPath}` 和 `{assertionPath}` 分别表示记录、任务和断言对象路径；`{label}` 是记录类别，`{field}` 是缺失字段名；`{location}` 是记录非空 `id` 的单引号形式，没有可用 `id` 时退化为记录路径，`{taskLocation}` 使用同一规则定位任务。

| 条件 | `code` | `path` | `message` |
| --- | --- | --- | --- |
| 已检查记录缺少 `id` | `missing_id` | `{recordPath}/id` | `{label} {location} 缺少必填字段 'id'。` |
| 已检查记录缺少其他必填字段 | `missing_required_field` | `{recordPath}/{field}` | `{label} {location} 缺少必填字段 '{field}'。` |
| 任务缺少 `assertions` | `missing_acceptance_assertions` | `{taskPath}/assertions` | `任务 {location} 至少需要一项验收断言。` |
| 任务断言缺少 `description` 或 `expected` | `missing_required_field` | `{assertionPath}/{field}` | `任务 {taskLocation} 的验收断言 {assertionPath} 缺少必填字段 '{field}'。` |

`validate_document` 在返回前将全部诊断按 `path` 的字符串字典序升序排列。`tests/test_嵌套必填字段.py` 对 `missing_id`、普通字段缺失、深层断言字段缺失及任务断言缺失逐项断言完整诊断字典；多错误案例还断言 `/architecture/0/kind`、`/flows/0/description`、`/ideas/0/statement`、`/tasks/0/assertions/0/expected` 的精确顺序，并要求反转根字段插入顺序后结果不变。

### 边界合成案例（任务 2.7）

三个夹具都在有效夹具的深拷贝语义上只修改一个第二层嵌套断言字段；测试直接断言边界值构造、精确预期处理和输入不变性。

| 夹具 | 边界输入 | 预期处理 |
| --- | --- | --- |
| `fixtures/嵌套必填字段-boundary-null.json` | `tasks[0].assertions[0].expected` 为 `null` | 返回且仅返回 `invalid_text`，`path` 为 `/tasks/0/assertions/0/expected`；消息指出 `expected` 必须是非空字符串。 |
| `fixtures/嵌套必填字段-boundary-empty.json` | `tasks[0].assertions[0].description` 为空字符串 | 返回且仅返回 `invalid_text`，`path` 为 `/tasks/0/assertions/0/description`；消息指出 `description` 必须是非空字符串。 |
| `fixtures/嵌套必填字段-boundary-unicode.json` | `tasks[0].assertions[0].expected` 为非空 Unicode 字符串 `检查通过：雪 結果 / ~` | 返回 `[]`，不因非 ASCII 字符拒绝或改写文本。 |

前两类诊断的完整消息分别为 `任务 'task.synthetic.nested' 的验收断言 /tasks/0/assertions/0 的 'expected' 必须是非空字符串。` 和 `任务 'task.synthetic.nested' 的验收断言 /tasks/0/assertions/0 的 'description' 必须是非空字符串。`。字段缺失仍使用上节 `missing_required_field`，不会因本次值检查额外产生重复诊断。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-invalid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-boundary-null.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/嵌套必填字段-boundary-unicode.json
```

### 观察结果

- 两个夹具使用固定的本地合成数据，不依赖外部模型、付费 API、公网服务或真实项目资料；有效夹具与证据基线 A1 的共同有效输入一致，无效夹具对应 A3 的单字段缺失变化。
- 两个夹具的引用字段值均与对应目标记录的 `id` 逐项相同；任务省略了证据基线列出的三个可选引用字段，因此无效夹具的拒绝原因可单独归因于深层 `expected` 缺失。
- 2026-12-03 运行完整本地套件，实际结果为 `Ran 45 tests in 0.851s`、`OK`，无失败或跳过。本主题的 9 项测试全部通过：既有测试覆盖缺失字段的精确诊断和排序，新增测试覆盖嵌套 `null`、空字符串及 Unicode 值；两个无效边界返回精确单项 `invalid_text`，Unicode 边界返回 `[]`，三者均保持输入不变。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明符合或违反探索性 Schema，也不执行 Spike 03 或 Spike 08 校验器。
- 值检查仅加入任务断言的 `description`、`expected`；现有案例不覆盖其他记录文本、引用数组、空断言数组、数值/数组/对象等其他错误类型、纯空白字符串、文本长度上限、Unicode 规范化等价或完整 Schema parity。任务 2.6 的多错误输入仍只覆盖四条缺失字段诊断，不证明其他错误类别或跨主题排序稳定。

### 未验证假设

- 当前必填字段集合、三个任务引用字段的可选性以及字段级定位方式仅是后续隔离实验的探索性基线；长期版本兼容、条件必填规则和诊断协议尚未验证。
- 这些合成文档及其关系不批准 Specry 生产 API、存储格式或架构。

### 固定种子 JSON mutation corpus（任务 2.11）

`fixtures/mutations/topic-02.json` 由 `src/generate_topic_02_mutations.py` 从本主题有效夹具生成。生成器使用局部 `random.Random(80211)`，以固定目标顺序、排序键、两空格缩进和末尾换行输出，不依赖全局随机状态。

语料包含 15 个完整的合成 JSON 文档，每项具有 `id`、`kind`、RFC 6901 `path` 和 `document`：

- 5 个 `missing_field`：分别删除 `/ideas/0/statement`、`/architecture/0/ideaRefs`、`/flows/0/description`、`/tasks/0/assertions` 和 `/tasks/0/assertions/0/expected`。
- 5 个 `additional_field`：在上述目标的父对象中分别加入一个由固定种子命名的字段，包括第二层任务断言对象；新增字段路径互不相同。
- 5 个 `type_changed`：分别替换上述五个目标的 JSON 值类型，并用 `from_type`、`to_type` 记录类型变化；替换类型始终不同于原类型。

从仓库根目录重新生成并检查：

```bash
python -B spikes/spike-08-decomposer-validator/src/generate_topic_02_mutations.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/mutations/topic-02.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令默认覆盖 `fixtures/mutations/topic-02.json`；也可用 `--output` 指定隔离输出路径。

#### 观察结果

- 2026-12-03 连续执行三次默认生成并计算 SHA-256，结果均为 `d633c1beb6450df423327957f74f7070a2c1a17ea5d594fc85f89ec32eb09c68`；`python -m json.tool` 解析成功。
- 完整本地测试实际为 `Ran 56 tests in 1.100s`、`OK`，无失败或跳过。新增 3 项测试验证固定语料与直接生成结果相等、三类变异各 5 项且每项只引入声明的一处变化，并在 `PYTHONHASHSEED=1`、`2` 两个子进程中获得与已保存 fixture 逐字节相同的输出。
- 所有输入均为本地合成数据，生成与测试不调用外部模型、付费 API 或公网服务。

#### 限制

- 语料只覆盖五个固定路径及其父对象，不代表真实项目错误分布，也不覆盖畸形 JSON、重复键、多数组项、多个变异组合或所有字段类型。
- 本任务只生成后续实验输入，不声明各文档的校验诊断、Schema 接受状态或额外字段的允许/拒绝语义；这些哈希与结果不证明 Schema/validator parity。
- 字节一致性已在当前本地环境及两个哈希种子下验证，不把该 SHA-256 作为跨 Python 版本或跨平台的长期序列化承诺。

#### 未验证假设

- 固定种子 `80211`、目标字段集合、变异命名与分类标签仅是本 Spike 的合成实验选择；它们是否适合长期回归语料尚未验证。
- 把额外字段加入嵌套记录和断言对象只用于提供变异输入，不预先决定长期扩展字段或版本兼容策略。
- 本任务不构成 Specry 生产 Schema、校验器、诊断协议或架构的批准。

## 任务 2.12：cross-field 组合回归

`src/topic_02_cross_field.py` 组合本主题的嵌套必填字段校验与 Spike 03 的引用/任务依赖目标存在性检查。后者也会检查必填字段，因此组合入口只提取其 `dangling_reference` 诊断，再与本主题诊断合并并按 `path` 排序，避免重复报告。

`fixtures/topic-02-cross-field-valid.json` 包含两个存在合法依赖关系的合成任务；`fixtures/topic-02-cross-field-invalid.json` 同时删除 `/architecture/0/kind` 和 `/tasks/0/assertions/0/expected`，并制造悬空 `/architecture/0/ideaRefs/0` 与 `/tasks/1/dependsOn/0`。`tests/test_topic_02_cross_field.py` 对四条完整诊断及路径顺序作精确断言，还覆盖有效输入、合法前向依赖、非对象根值不重复诊断及输入不变性。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 60 tests in 1.043s`**、**`OK`**，无失败或跳过；新增 4 项和既有 56 项均通过。观察、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/topics/嵌套必填字段.md` 的任务 2.12 一节。本任务仍是可替换 Phase-0 实验，不构成 Specry 生产契约或架构批准。

## 任务 2.13：深度、数组长度与多错误聚合边界组合

`tests/test_topic_02_boundary_combinations.py` 为任务 2.12 的组合入口增加两项回归：一项覆盖断言数组长度 0、1、257 及根字段反转插入顺序；另一项把高于 Python 递归上限 25 层的嵌套 `expected` 值、257 个无效断言、缺失字段和多个悬空引用放在同一输入中。后者逐项断言 261 条完整诊断，并要求重复调用及根字段反转后的结果完全一致。深链由迭代构造，测试不调用 JSON 编解码或递归深拷贝。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 62 tests in 1.249s`**、**`OK`**，无失败或跳过；新增 2 项和既有 60 项均通过。本组合未观察到递归崩溃，聚合诊断顺序稳定，现有组合实现无需修改。

这些观察只适用于已解析的本地合成值和当前隔离原型。长度 0 返回零诊断不代表满足 Schema 的 `assertions.minItems: 1`；深度结果不覆盖 JSON 解析、深层已知字段遍历或循环引用；257 不是声明的长度上限，当前顺序也不是跨主题全局排序协议。详细方法、观察结果、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/topics/嵌套必填字段.md` 的任务 2.13 一节。本任务不构成 Specry 生产契约或架构批准。

## unit ID 全局唯一性

有效合成夹具：`fixtures/unit-id-全局唯一性-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/unit-id-全局唯一性.md` 中 Acceptance A1 的共同有效输入，仅用于任务 3.2 的可替换 Phase-0 实验。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 包含 `ideas`、`architecture`、`flows`、`tasks` 四个并列数组，各有一项合成 unit 记录。 |
| `ideas[0]` | object | 包含 `id`、`statement`；ID 为 `idea.synthetic.unique`。 |
| `architecture[0]` | object | 包含 `id`、`ideaRefs`、`kind`、`status`、`statement`；ID 为 `architecture.synthetic.unique`，本例为已确认的 `decision`。 |
| `flows[0]` | object | 包含 `id`、`architectureRefs`、`description`；ID 为 `flow.synthetic.unique`。 |
| `tasks[0]` | object | 包含 `id`、`flowRefs`、`description`、`assertions`；ID 为 `task.synthetic.unique`，可选引用字段保持省略。 |
| `tasks[0].assertions[0]` | object | 包含 `description`、`expected`，描述一项合成本地检查及其预期结果；它不是独立 unit，也没有 `id`。 |

### 关系

- `/architecture/0/ideaRefs/0` 引用 `/ideas/0/id`，值为 `idea.synthetic.unique`。
- `/flows/0/architectureRefs/0` 引用 `/architecture/0/id`，值为 `architecture.synthetic.unique`。
- `/tasks/0/flowRefs/0` 引用 `/flows/0/id`，值为 `flow.synthetic.unique`。
- 有效夹具的四个 unit 的 `id` 原始字符串两两不同。探索性工作定义只把四类记录中的 `id` 视为 unit 定义并放入同一命名空间；上述引用字段复用目标 ID，但不额外计为 unit 定义。

### 无效夹具与预期拒绝

无效夹具：`fixtures/unit-id-全局唯一性-invalid.json`。它对应证据基线 Acceptance A3，在有效夹具的深拷贝语义上仅将 `tasks[0].id` 从 `task.synthetic.unique` 改为已有 Flow ID `flow.synthetic.unique`，其余字段和引用关系不变。

- **无效字段**：`tasks[0].id`，JSON Pointer 为 `/tasks/0/id`；它与 `/flows/0/id` 使用相同的原始字符串 `flow.synthetic.unique`。
- **预期拒绝原因**：探索性工作定义把四类 unit 的 ID 放入同一个全局命名空间，因此 Flow 与 Task 使用相同 ID 违反 unit ID 全局唯一性，文档应被拒绝。
- **可判定预期**：返回且仅返回一个重复 ID 诊断，定位到首次出现之后的 `/tasks/0/id`，消息包含重复值 `flow.synthetic.unique`，且校验不修改输入。精确诊断码和稳定排序不属于本任务的验收范围。

### 稳定诊断契约（任务 3.6，探索性）

以下稳定性仅属于这个可替换的 Phase-0 原型，不构成 Specry 生产诊断协议。

| 条件 | `code` | `path` | `message` |
| --- | --- | --- | --- |
| 非空字符串 unit ID 在首次定义之后再次出现 | `duplicate_unit_id` | 当前重复记录的 `/id` RFC 6901 JSON Pointer | `unit ID '{id}' 重复，首次定义位于 {firstPath}。`，其中 `{id}` 是重复值，`{firstPath}` 是首次定义的 `/id` 路径 |

首次定义按 `ideas`、`architecture`、`flows`、`tasks` 及各数组索引递增的固定遍历顺序确定；引用字段中的 ID 不参与查重。返回前全部诊断按 `path` 的字符串字典序升序排列。`tests/test_unit_id_全局唯一性.py` 对同数组与跨数组重复断言完整诊断字典，并对四组重复的精确顺序、根字段插入顺序反转后的相同结果及输入不变性作回归断言。

### 边界合成案例（任务 3.7）

本入口只负责非空字符串 ID 的重复诊断。`null` 与空字符串沿用现有守卫，不进入 `seen_ids`，也不在本入口新增 `invalid_id`；因此下表的 `[]` 只表示没有重复诊断，不表示 ID 或文档整体有效。

| 夹具 | 边界输入 | 明确预期处理 |
| --- | --- | --- |
| `fixtures/unit-id-全局唯一性-boundary-null.json` | `/ideas/0/id` 与 `/tasks/0/id` 均为 `null` | 两个 `null` 不进入全局 ID 映射，不因同值产生 `duplicate_unit_id`；返回 `[]` 且不修改输入。 |
| `fixtures/unit-id-全局唯一性-boundary-empty.json` | `/ideas/0/id` 与 `/tasks/0/id` 均为空字符串 | 两个空字符串不进入全局 ID 映射，不因同值产生 `duplicate_unit_id`；返回 `[]` 且不修改输入。 |
| `fixtures/unit-id-全局唯一性-boundary-unicode.json` | Idea 使用 `unit.é.雪`，Architecture 使用原始字符串不同但 NFC 等价的 `unit.é.雪`；Flow 与 Task 均使用 `流程.雪.🧪` | 不做 Unicode 规范化合并，前两者不构成重复；后两者按原始字符串精确相等，只返回 `/tasks/0/id` 的 `duplicate_unit_id`，消息保留 Unicode 并指向首次路径 `/flows/0/id`。 |

测试分别用 `assertIsNone`、空字符串相等断言和 NFC 等价/原始字符串不等断言固定边界构造；Unicode 案例还精确断言完整诊断字典及输入不变性。现有 `src/unit_id_全局唯一性.py` 已覆盖这些预期，本任务无需修改查重逻辑。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-invalid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-null.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-unicode.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 两个基础夹具使用固定的本地合成数据，分别对应证据基线 A1 和 A3；三个边界夹具同样是本地合成数据，不依赖外部模型、付费 API、公网服务或真实项目资料。
- 2026-12-03 运行基础夹具的两条 `python -m json.tool` 命令，两份 JSON 文本均解析成功；任务 3.7 新增的三个边界夹具也分别解析成功。
- 无效夹具仍有四个 unit 定义，但只有三个不同的 ID；三个引用字段及其目标保持不变，拒绝原因可单独归因于 `/tasks/0/id` 与 `/flows/0/id` 跨数组重复。
- 2026-12-03 新增边界测试后实际运行完整套件，结果为 `Ran 82 tests in 1.717s`、`OK`，无失败或跳过。本主题现有 7 项测试全部通过；重复 `null`、重复空字符串均返回 `[]`，Unicode 案例只返回一个精确预期的重复诊断，三者都不修改输入。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明符合或违反探索性 Schema，也不执行全局 ID 查重、引用检查或 Spike 03/Spike 08 校验器。
- 基础有效/无效夹具只覆盖 ID 全部不同和单个跨数组重复；同数组重复与多错误排序由既有测试覆盖。任务 3.7 新增 `null`、空字符串和 Unicode 边界，但没有覆盖纯空白、大小写折叠、ID 长度上限、同一 ID 三次以上或完整 Schema/图组合。
- `null` 与空字符串案例的零诊断只表示本查重入口不报告重复，不表示 ID 或文档整体有效；这两份夹具未用于引用目标或图校验。Unicode 案例只验证一对 NFC 等价值和一组精确重复值，不证明其他规范化形式或真实项目分布。
- 当前 Schema 没有已确认的 ID 长度上限，因此本任务不虚构上限数值。完整 82 项测试通过也不证明跨主题诊断协议或生产兼容性。

### 未验证假设

- 把四类 unit 的原始 ID 放入同一个全局命名空间只是证据基线为隔离实验采用的工作定义；长期采用全文档 ID 还是 `(collection, id)` 尚未决定。
- 将重复诊断定位到首次出现之后的 `/id` 属性只是当前探索性预期；长期是否报告全部出现位置或采用其他定位方式尚未验证。
- 暂定 `null`、空字符串和其他非字符串 ID 的结构诊断由其他校验职责负责；长期是否由本入口返回 `invalid_id` 尚未验证。原始字符串精确比较及不做 Unicode 规范化、大小写折叠或空白清理同样只是本实验假设。
- 这些夹具及字段关系不批准 Specry 生产 API、存储格式、诊断协议或架构。

## 任务 3.12：cross-field 组合回归

`src/topic_03_cross_field.py` 组合本主题的 unit ID 全局查重与 Spike 03 的引用/任务依赖目标存在性检查。组合入口只从后者提取 `dangling_reference` 诊断，再与 `duplicate_unit_id` 合并并按 `path` 字符串字典序排序；非对象根值只返回一项 `invalid_document`。

`fixtures/topic-03-cross-field-valid.json` 包含四个集合中的五个两两不同 unit ID 和两个存在合法依赖关系的合成任务。`fixtures/topic-03-cross-field-invalid.json` 同时制造悬空 `/architecture/0/ideaRefs/0`、跨 Flow/Task 重复的 `/tasks/0/id` 和悬空 `/tasks/1/dependsOn/0`。`tests/test_topic_03_cross_field.py` 对三条完整诊断及路径顺序作精确断言，还覆盖有效输入、合法前向依赖、非对象根值不重复诊断及输入不变性。

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 98 tests in 3.002s`**、**`OK`**，无失败、错误或跳过；新增 4 项和既有 94 项均通过。该组合仍是可替换 Phase-0 实验，不覆盖重复 ID 的引用歧义、自依赖、DAG 环路、完整 Schema 或全部图诊断，不构成 Specry 生产契约或架构批准；详细观察、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/topics/unit-id-全局唯一性.md` 的任务 3.12 一节。

## 任务 3.16：错误码、行列与 CLI exit code 联合回归

`src/topic_03_diagnostic_cli.py` 在现有组合校验入口外增加隔离 CLI。`--format json` 输出结构化诊断，`--format text` 输出同一诊断的文本形式；两者共享 `code/path/message/line/column`。有效输入、契约诊断和 JSON 解析错误的退出码分别为 0、1、2。可解析输入的位置为诊断路径对应 JSON 值的 1-based 起始行列；解析错误的位置来自 `JSONDecodeError`。

```bash
python -B spikes/spike-08-decomposer-validator/src/topic_03_diagnostic_cli.py --format json spikes/spike-08-decomposer-validator/fixtures/topic-03-cross-field-invalid.json
python -B spikes/spike-08-decomposer-validator/src/topic_03_diagnostic_cli.py --format text spikes/spike-08-decomposer-validator/fixtures/topic-03-cross-field-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 110 tests in 4.114s`**、**`OK`**，无失败、错误或跳过。新增 3 项回归通过真实子进程联合断言错误码、精确行列和退出码；无效文档在 JSON 与文本中还原后的完整诊断列表相等，畸形 JSON 在两种格式中均为 `invalid_json`。详细观察、限制和未验证假设见 `docs/research/spike-08-decomposer-validator/findings/topic-03-diagnostics.md`。本任务不构成 Specry 生产诊断协议或架构批准。

## 任务 3.17：schema、图检查与迁移纵向 fixture

`fixtures/topic-03-vertical-migration.json` 在同一本地合成夹具中包含迁移前后 JSON Schema、四类声明式图检查、四步字段重命名以及预期 ID/边快照。`src/topic_03_vertical_migration.py` 执行深拷贝迁移并生成规范化 `relation/from/to` 边；`tests/test_topic_03_vertical_migration.py` 还调用现有组合校验器检查迁移后文档，并用缺失 ID、跨集合重复 ID 与悬空引用三个负例确认 Schema、全局查重和图检查生效。

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-03-vertical-migration.json >/dev/null
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

2026-12-03 实际运行结果为 **`Ran 114 tests in 4.542s`**、**`OK`**，无失败、错误或跳过。迁移前后 5 个两两不同的关键实体 ID 与 5 条规范化边逐项一致，迁移结果等于 `expectedAfter`，输入夹具未被修改。该观察只覆盖本合成字段重命名案例，不批准 Specry ID 命名空间、版本迁移协议或架构；限制和未验证假设见 `docs/research/spike-08-decomposer-validator/findings/topic-03-vertical-migration.md`。

## 引用目标存在性

有效合成夹具：`fixtures/引用目标存在性-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/引用目标存在性.md` 中 Acceptance A1 的共同有效输入，仅用于任务 4.2 的可替换 Phase-0 实验。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 包含 `ideas`、`architecture`、`flows`、`tasks` 四个并列数组，各有一项合成记录。 |
| `ideas[0]` | object | 包含 `id`、`statement`；ID 为 `idea.synthetic.refs`。 |
| `architecture[0]` | object | 包含 `id`、`ideaRefs`、`kind`、`status`、`statement`；ID 为 `architecture.synthetic.refs`，本例为已确认的 `decision`。 |
| `architecture[0].ideaRefs` | array | 包含一个非空字符串 ID，指向合成 Idea。 |
| `flows[0]` | object | 包含 `id`、`architectureRefs`、`description`；ID 为 `flow.synthetic.refs`。 |
| `flows[0].architectureRefs` | array | 包含一个非空字符串 ID，指向合成 Architecture。 |
| `tasks[0]` | object | 包含 `id`、`flowRefs`、`description`、`assertions`；ID 为 `task.synthetic.refs`，可选的 `dependsOn`、`skillRefs`、`platformRefs` 保持省略。 |
| `tasks[0].flowRefs` | array | 包含一个非空字符串 ID，指向合成 Flow。 |
| `tasks[0].assertions[0]` | object | 包含 `description`、`expected`，描述一项合成本地检查及其预期结果。 |

### 关系

- `/architecture/0/ideaRefs/0` 引用 `/ideas/0/id`，两者的原始字符串均为 `idea.synthetic.refs`。
- `/flows/0/architectureRefs/0` 引用 `/architecture/0/id`，两者的原始字符串均为 `architecture.synthetic.refs`。
- `/tasks/0/flowRefs/0` 引用 `/flows/0/id`，两者的原始字符串均为 `flow.synthetic.refs`。
- 三条引用分别指向证据基线规定的 Idea、Architecture、Flow 目标阶段，组成 `Task → Flow → Architecture → Idea` 的合成追溯链。
- `/tasks/0/assertions/0` 从属于该任务，不是独立引用目标。夹具未声明任务依赖或外部技能、平台引用，因此不为这些关系提供存在性证据。

### 无效夹具与预期拒绝

无效夹具：`fixtures/引用目标存在性-invalid.json`。它对应证据基线 Acceptance A2，在有效夹具的深拷贝语义上仅将 `architecture[0].ideaRefs[0]` 从 `idea.synthetic.refs` 改为 `idea.synthetic.missing`，其余字段和引用关系不变。

- **无效字段**：`architecture[0].ideaRefs[0]`，JSON Pointer 为 `/architecture/0/ideaRefs/0`。
- **预期拒绝原因**：`ideas` 中唯一的 `id` 是 `idea.synthetic.refs`，不存在 ID 为 `idea.synthetic.missing` 的 Idea；该 Architecture 因此包含悬空来源引用，文档应被拒绝。
- **稳定诊断（任务 4.6）**：返回且仅返回一个诊断，`code` 为 `dangling_reference`，`path` 为 `/architecture/0/ideaRefs/0`，完整 `message` 为 `架构记录 'architecture.synthetic.refs' 的来源想法 'idea.synthetic.missing' 不存在。`，且校验不修改输入。诊断字典只包含这三个字段。
- **稳定排序**：多个目标不存在诊断按 `path` 字符串升序返回；测试用完整诊断列表断言顺序，并验证反转根字段插入顺序不改变结果。该约定仅限本 Spike，不构成长期诊断协议。

### 边界合成案例（任务 4.7）

| 夹具 | 边界输入 | 明确预期处理 |
| --- | --- | --- |
| `fixtures/引用目标存在性-boundary-null.json` | `/architecture/0/ideaRefs/0` 为 `null` | 返回且仅返回 `invalid_reference`，路径指向该元素，消息为 `架构记录 'architecture.synthetic.refs' 的来源想法必须是非空字符串 ID。`；不把 Python `None` 格式化为缺失 ID，也不额外返回 `dangling_reference`。 |
| `fixtures/引用目标存在性-boundary-empty.json` | `/flows/0/architectureRefs/0` 为空字符串 | 返回且仅返回 `invalid_reference`，路径为 `/flows/0/architectureRefs/0`，消息为 `流程 'flow.synthetic.refs' 的架构引用必须是非空字符串 ID。`；不额外返回 `dangling_reference`。 |
| `fixtures/引用目标存在性-boundary-unicode.json` | Idea ID 与首项引用都是 `idea.é.雪.🧪`，其中 `é` 为 U+00E9；第二项引用使用原始不同但 NFC 等价的 U+0065 + U+0301 序列 | 首项按原始字符串精确相等命中目标；第二项不做 Unicode 规范化，只返回 `/architecture/0/ideaRefs/1` 的 `dangling_reference`，消息保留原始分解序列。 |

`src/引用目标存在性.py` 在目标集合查找前先拒绝非字符串和空字符串引用，再对非空字符串做精确成员检查。`tests/test_引用目标存在性.py` 分别用 `assertIsNone`、空字符串相等断言及 NFC 等价/原始不等断言固定边界构造，并对三例的完整诊断列表和输入不变性作断言。这里不虚构尚未确认的 ID 长度上限。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-invalid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-boundary-null.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-boundary-unicode.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 观察结果

- 2026-12-03 的既有记录表明有效夹具解析命令成功；任务 4.5 实际运行无效夹具解析命令，JSON 文本解析成功，退出码为 0。任务 4.7 新增的三个边界夹具也已分别通过 `python -m json.tool` 解析。
- 所有夹具均使用固定的本地合成数据；有效夹具的三类内部引用均有目标，无效夹具仅缺少上述 Idea 目标。解析与测试过程未调用外部模型、付费 API 或公网服务。
- 2026-12-03 任务 4.7 完整测试实际结果为 `Ran 123 tests in 4.001s`、`OK`，无失败、错误或跳过。本主题 9 项测试全部通过，其中新增 3 项分别覆盖 `null`、空字符串和 Unicode；耗时只是本次本地观察，不是性能目标。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明有效夹具的引用目标存在，也不会发现无效夹具的悬空引用；该命令不执行 JSON Schema、Spike 03 或 Spike 08 校验器。
- 当前入口只检查三类内部来源引用及其值形状，不是完整 Schema validator。基础测试另构造四个同时缺失的内部引用以验证精确消息和路径排序；尚未覆盖重复 ID、跨阶段同 ID、外部注册表或真实项目数据。
- 三个边界夹具不覆盖纯空白、大小写折叠、其他 Unicode 规范化形式、引用数组长度上限或非字符串容器等全部组合。完整套件通过不证明跨主题诊断组合或生产兼容性。

### 未验证假设

- 按预期阶段查找目标及原始字符串精确相等只是证据基线的探索性语义；长期命名空间、外部目标注册和规范化规则尚未决定。
- 将 `null` 与空字符串分类为 `invalid_reference` 沿用 Spike 03 的局部行为，只是本 Spike 的实验选择；长期诊断码、是否与其他形状错误聚合及消息兼容性尚未验证。
- 这些夹具及其字段关系不构成 Specry 生产 API、存储格式、诊断协议或架构的批准。

## 依赖 DAG 环路

有效合成夹具：`fixtures/依赖-dag-环路-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/依赖-dag-环路.md` 中 Acceptance A1 的共同有效输入，仅用于任务 5.2 的可替换 Phase-0 实验。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 包含 `ideas`、`architecture`、`flows`、`tasks` 四个并列数组。 |
| `ideas[0]` | object | 包含 `id`、`statement`；ID 为 `idea.synthetic.dag`。 |
| `architecture[0]` | object | 包含 `id`、`ideaRefs`、`kind`、`status`、`statement`；ID 为 `architecture.synthetic.dag`。 |
| `flows[0]` | object | 包含 `id`、`architectureRefs`、`description`；ID 为 `flow.synthetic.dag`。 |
| `tasks` | array | 包含 ID 分别为 `task.synthetic.dag.a` 和 `task.synthetic.dag.b` 的两个合成 Task。 |
| `tasks[0].dependsOn` | array | 只包含非空字符串 `task.synthetic.dag.b`，声明 Task A 依赖 Task B。 |
| `tasks[1]` | object | 省略可选的 `dependsOn`；其余 `flowRefs`、`description`、`assertions` 提供共同有效输入所需的合成字段。 |

### 关系

- `/architecture/0/ideaRefs/0`、`/flows/0/architectureRefs/0` 和两个任务的 `/flowRefs/0` 分别引用已存在的 Idea、Architecture 和 Flow ID，形成合成追溯关系；这些字段不属于本主题的任务依赖图。
- 按证据基线的探索性工作定义，`/tasks/0/dependsOn/0` 建立有向边 `task.synthetic.dag.a → task.synthetic.dag.b`，表示 A 依赖 B；Task B 省略 `dependsOn`，因此没有出边。
- 任务依赖图只有两个顶点和上述一条边，不存在从 B 返回 A 的路径，所以该合成图无环。两个 Task ID 唯一，且唯一依赖目标已声明，避免混入重复 ID 或未知目标问题。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/依赖-dag-环路-valid.json
```

### 观察结果

- 2026-12-03 实际运行上述命令，退出码为 0，命令成功输出格式化后的 JSON；未调用外部模型、付费 API 或公网服务。
- 夹具使用固定的本地合成数据，其字段值和关系与证据基线 Acceptance A1 的共同有效输入一致。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明文档符合探索性 Schema，也不检查依赖目标是否存在或图是否无环。
- 本任务只新增有效夹具和说明，没有实现或验证任务 5.3、5.4 所述的环路检测原型与测试；当前解析结果不是校验器行为证据。

### 未验证假设

- 以 `A → B` 表示“A 依赖 B”以及省略 `dependsOn` 表示无出边，均只是证据基线为隔离实验暂定的工作定义；长期图方向、存储和执行语义尚未决定。
- 该夹具及其字段关系不构成 Specry 生产 API、DAG 语义、校验器、诊断协议或架构的批准。
