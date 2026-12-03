# Spike 06：YAML hardening

本目录属于可替换的 Phase-0 研究原型，不批准 Specry 生产 API、解析器选型或长期架构。

## 重复 mapping key 的拒绝与定位：有效夹具

`fixtures/重复-mapping-key-的拒绝与定位-valid.json` 是本地合成对照输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` 的 Acceptance 例 2。这里的“有效”表示同一 mapping 中两个普通字符串 key 不同，按当前实验契约不应产生重复 key 诊断。

### 字段

| 字段 | 含义 |
| --- | --- |
| `source` | 调用方提供的逻辑输入名称，不是文件系统路径。 |
| `yaml` | 单个本地 UTF-8 YAML 文档的字符串内容。 |
| `expected` | 后续可替换原型的期望处理结果。 |
| `expected.valid` | 期望输入被接受；本对照例为 `true`。 |
| `expected.document` | 期望保留的 mapping 数据，包含 `metadata.owner` 和 `metadata.reviewer`。 |
| `expected.diagnostics` | 期望诊断集合；本对照例为空数组。 |

### 字段关系

- `yaml` 是输入，`expected` 是同一输入的确定性期望结果，两者不能分别替换后仍宣称属于同一案例。
- `metadata.owner` 与 `metadata.reviewer` 位于同一 mapping，但 key 不同，因此两个条目及其值都应保留，不能按 first-wins 或 last-wins 丢弃其中一个。
- `source` 是该输入的逻辑名称；若其他案例产生诊断，其诊断 `source` 应与此字段一致。本有效案例没有诊断，因而不展示该关系的实际诊断实例。
- 本文件不描述重复 key 的拒绝结果；明确无效的重复 key 输入见 `fixtures/重复-mapping-key-的拒绝与定位-invalid.json` 及下文说明。

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json
```

该命令只验证 JSON 可解析，不执行 YAML 解析器或原型逻辑。

### 观察结果

- 仓库静态证据基线给出了本对照例的输入与期望关系；本夹具将其固定为本地 JSON 数据。
- 当前任务没有实现或执行重复 mapping key 的检测逻辑，因此没有“重复 key 已被拒绝”或“第二次 key 已被定位”的运行观察。

### 限制

- 本案例仅覆盖同一 mapping 中两个写法不同的普通字符串 key，不覆盖带引号与不带引号的等价 key、Unicode 规范化、非字符串 key、merge key 或复杂 key。
- JSON 解析成功不代表 YAML 输入已被原型接受，也不代表期望字段已经由测试验证。
- 单个合成对照例不能代表真实项目分布、错误恢复能力或性能。

### 未验证假设

- `source`、`yaml`、`expected` 的形状是供后续 Spike 任务使用的实验性夹具契约，不是已批准的长期 Schema。
- `expected.valid == true`、保留两个条目以及空诊断集合均为待后续原型和测试验证的期望，不是当前实现行为的实测结论。

## 重复 mapping key 的拒绝与定位：无效夹具

`fixtures/重复-mapping-key-的拒绝与定位-invalid.json` 是本地合成无效输入，对应证据基线的 Acceptance 例 1。**无效字段是 `yaml`**：其内嵌 YAML 的 `metadata` mapping 在第 2、3 行重复定义普通字符串 key `owner`，重复逻辑路径为 `metadata.owner`。外层 JSON 没有重复字段，因此 JSON 可解析与内嵌 YAML 应被拒绝并不矛盾。

### 字段与预期拒绝原因

| 字段 | 含义 |
| --- | --- |
| `source` | 逻辑输入名称 `<synthetic>`，应与预期诊断的 `source` 一致。 |
| `yaml` | 含重复 `metadata.owner` 的单文档 YAML 字符串；第二次 `owner` 的 key 起于第 3 行第 3 列。 |
| `expected.valid` | 期望为 `false`，不得静默采用 first-wins 或 last-wins。 |
| `expected.document` | 期望为 `null`，不向后续投影提供文档。 |
| `expected.rejection_reason` | 明确记录拒绝原因：同一 mapping 重复定义普通字符串 key `owner`，必须拒绝第二次定义。 |
| `expected.diagnostics` | 期望恰好一项诊断；`source` 为 `<synthetic>`，`path` 为 `metadata.owner`，1 基 `line` 和 `column` 分别为 `3`、`3`。 |
| `expected.diagnostics[0].message_contains` | 夹具要求消息同时包含重复 key `owner`、逻辑路径 `metadata.owner` 和首次定义位置 `2:3`；任务 1.6 的精确消息见下节。 |

### 稳定诊断码、消息与排序（任务 1.6）

- 当前实验诊断码固定为 `duplicate-mapping-key`；测试直接断言该字面值，而不是只排除其他错误码。
- 上述无效夹具的精确 `message` 为 `duplicate mapping key 'owner' at metadata.owner; first defined at <synthetic>:2:3`。主位置仍是第二次 key 的 `<synthetic>:3:3`，完整 `str(diagnostic)` 同时包含主位置、路径、诊断码和首次定义位置。
- 当前原型收集检测到的重复 key 诊断，并按 `(line, column, path, code, message)` 升序排列。新增测试以 `zeta.owner` 先于 `alpha.owner` 的源码位置断言精确顺序，并对同一输入重复加载比较诊断及格式化文本。
- 这些规则仅是本 Spike 的实验契约，不是已批准的 Specry 生产 API 或长期诊断标准。

### 本地验证与观察结果

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

任务 1.6 于 2026-12-03 实际运行第二条命令，执行 3 项测试，结果为 `OK`。现有重复 key 测试使用与夹具等价的内联 YAML，尚未直接读取本无效夹具，因此测试通过不等于 `expected` 各字段已被逐项断言。

### 限制

- 本案例只覆盖同一 mapping 中两个写法完全相同的普通字符串 key，不覆盖引号等价、Unicode 规范化、非字符串 key、merge key 或复杂 key。
- `python -m json.tool` 只验证外层 JSON 语法，不执行 YAML 解析器或原型逻辑。
- 单个合成案例不能代表真实项目分布、错误恢复能力或性能。

### 未验证假设

- `expected.rejection_reason`、`message_contains` 及其余字段形状是本 Spike 的实验性夹具契约，不是已批准的长期 Schema。
- 任务 1.6 固定的诊断码、完整消息和排序规则仅在当前合成案例中验证；其真实用户可理解性、本地化与兼容性尚未验证。本案例不批准 Specry 生产 API、解析器选型或长期架构。

## 重复 mapping key 的拒绝与定位：边界案例（任务 1.7）

本任务在 `tests/test_重复_mapping_key_的拒绝与定位.py` 增加两个本地合成边界案例，不修改 OpenSpec 任务状态：

- **空值**：不同 key 的空 value 控制输入被接受并构造为 `None`；两个 `owner:` 空 value 的重复 key 输入被拒绝，诊断精确定位第二次 key 的 `3:3`，消息记录首次定义 `<synthetic-empty-values>:2:3`。
- **Unicode**：`caf\u00e9`（NFC）与 `cafe\u0301`（NFD）原始字符串不同但 NFC 等价。原型仅将 NFC 用于重复判重标识，因此拒绝第二次定义；诊断路径和消息仍保留第二次 key 的原始写法，位置为 `3:3`，首次定义为 `<synthetic-unicode>:2:3`。

### 本地验证与观察结果

在仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

任务 1.7 于 2026-12-03 实际运行该命令，执行 5 项测试，结果为 `OK`。旧实现上新增 Unicode 测试曾按预期失败，空值测试通过；以 NFC 结果作为内部判重标识后，两项新增边界测试及原有测试均通过。测试没有访问外部服务。

### 限制

- 空值案例不覆盖空 key、空字符串 value、空文档、alias 或嵌套空集合。
- Unicode 案例只验证一组 NFC/NFD 重音字符，不覆盖兼容等价、大小写折叠、全部 Unicode 字符或 key 长度上限，也不构成性能证据。
- 带引号 key、非字符串 key、merge key、复杂 key 和 YAML 语法错误仍不属于本次新增实测范围。

### 未验证假设

- NFC 等价判重只是本 Spike 的实验契约，不是已批准的 Specry 架构、YAML 产品语义或稳定 API；长期等价规则仍待独立决策。
- 保留第二次 key 原始 Unicode 写法的诊断是否满足真实用户显示、复制和编辑器跳转需求尚未验证。
- 空 value 不掩盖重复 key 的结论仅限当前合成输入，不能外推为真实项目迁移或错误恢复策略。

## 重复 mapping key 的拒绝与定位：mutation corpus（任务 1.11）

`fixtures/mutations/topic-01.json` 是由 `src/mutation_topic_01.py` 生成的本地合成 corpus。生成器以固定随机种子 `60111` 创建 12 个有序变体，每种算子出现三次：`exact-duplicate`、`empty-duplicate`、`unicode-normalized-duplicate` 和 `distinct-key-control`。前三类的期望结果为拒绝并给出一项定位诊断，最后一类是接受且无诊断的对照。

### 字段与生成关系

| 字段 | 含义 |
| --- | --- |
| `schema` | 本 Spike 的实验性格式标识 `spike-06-mutation-corpus/v1`，不是长期 Schema。 |
| `topic` | 固定主题标识 `duplicate-mapping-key-rejection-and-location`。 |
| `seed` | 每次生成时重新创建局部 `random.Random` 所用的固定种子。 |
| `base_fixture` | 所有变体共同读取的有效合成基线夹具路径。 |
| `mutations` | 由固定种子打乱算子顺序后生成的 12 项定序 corpus。 |
| `id`、`mutation`、`source` | 变体的稳定标识、算子名称及传给原型的逻辑输入名。 |
| `yaml` | 从 `base_fixture` 的内嵌 YAML 派生的本地合成输入。 |
| `expected` | 实验性期望：是否接受，以及精确诊断码、路径和 1 基行列；有效对照的诊断为 `[]`。 |

JSON 使用 UTF-8、`ensure_ascii=False`、排序后的对象 key、两空格缩进和末尾换行；不写入时间戳、随机运行标识或耗时。修改生成器、种子或基线夹具后必须重新生成并审阅 corpus，不能只手改期望结果。

### 本地生成与验证

在仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/mutation_topic_01.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

第一条命令总是重建同一个 `topic-01.json`。`tests/test_mutation_topic_01.py` 比较两次独立构建的稳定序列化结果与已写入文件，并把每个变体交给重复 key 原型重放两次，断言期望诊断和重复执行一致性。

## Topic 01 本地纵向场景（任务 1.17）

`fixtures/topic-01-vertical.json` 是唯一输入夹具，只包含逻辑 `source` 与一段有效合成 `yaml`，不保存预生成的加载、校验或投影输出。`tests/test_topic_01_vertical.py` 从该夹具依次调用 `load_document()`、`validate_document()` 和 `project_document()`，完整断言三阶段输出，并重复执行比较结果及稳定 JSON 序列化。

`validate_document()` 与 `project_document()` 位于 `src/topic_01_projection_references.py`，由既有组合入口中的校验和投影逻辑提取；`load_and_project()` 继续复用同一实现。纵向测试还断言该组合入口与逐阶段执行得到相同投影。

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-01-vertical.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

该场景只覆盖一个小型有效输入，不覆盖 alias 与三阶段的交互、无效输入的纵向恢复、跨进程或跨版本稳定性。详细实测、限制和未验证假设见 `docs/research/spike-06-yaml-hardening/findings/topic-01-vertical.md`。这些实验函数和夹具不是已批准的 Specry 生产 API 或长期 Schema。

## alias 深度与展开上限：有效夹具

`fixtures/alias-深度与展开上限-valid.json` 是本地单文档合成对照输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` 的 Acceptance 例 1。这里的“有效”仅表示该输入在夹具给定的两项实验预算内恰好达到上限，按候选契约应被接受；它不表示生产阈值或 alias 行为已经确定。

### 字段

| 字段 | 含义 |
| --- | --- |
| `source` | 调用方提供的逻辑输入名称 `<synthetic-valid>`，不是文件系统路径。 |
| `yaml` | 含三个唯一且已定义 anchor、三处显式 alias 的本地 UTF-8 YAML 字符串。 |
| `limits` | 本次有界实验显式提供的限制参数，不包含隐式生产默认值。 |
| `limits.max_alias_depth` | 允许的最大 alias 引用链深度；本例为 `3`。普通 mapping 或 sequence 嵌套不增加该深度。 |
| `limits.max_alias_expansions` | 全文档允许实际跟随 alias 的总次数；本例为 `6`。 |
| `expected` | 后续可替换原型处理同一 `source`、`yaml` 与 `limits` 时的期望结果。 |
| `expected.valid` | 期望输入被接受；本对照例为 `true`。 |
| `expected.document` | 期望保留的可检查构造结果，包含 `a`、`b`、`c` 和 `root`。 |
| `expected.diagnostics` | 期望诊断集合；本对照例为空数组。 |

### 字段关系

- `yaml` 与 `limits` 共同定义输入及实验预算，`expected` 是这一组合的确定性期望结果；不能只替换其中一项后仍宣称属于同一案例。
- `b.inner` 跟随 `*a` 一次，最大深度为 1；`c.inner` 依次跟随 `*b`、`*a`，最大深度为 2、展开 2 次；`root` 依次跟随 `*c`、`*b`、`*a`，最大深度为 3、展开 3 次。加上 `a` 的零次展开，全文档合计 6 次，因此深度和展开次数都恰好达到对应上限。
- `expected.document.root.inner.inner.value == "ok"`；`c` 与 `root` 在 JSON 中具有相同的嵌套数据。该 JSON 表示只检查构造数据，不断言二者是否共享 Python 对象身份，也不规定内部去重或内存表示。
- 达到上限仍属于本有效对照例的候选接受条件；超过上限后的拒绝、诊断及位置不属于本夹具。本有效例没有诊断，因而不展示诊断 `source` 与输入 `source` 的对应实例。

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json
```

该命令只验证外层 JSON 可解析，不执行 YAML 解析器、alias 展开或预算检查。

### 观察结果

- 任务 2.2 于 2026-12-03 实际运行上述 `json.tool` 命令，外层 JSON 解析成功。
- 同一任务实际运行 `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，执行既有 26 项测试，结果为 `OK`。这些测试尚未读取本夹具，不能作为本主题字段关系或 alias 语义已验证的证据。

### 限制

- 本例仅覆盖一个小型、单文档、无环且 anchor 已定义并唯一的合成输入，不覆盖循环、悬空或重复 anchor、分叉 DAG、展开宽度炸弹或跨文档 alias。
- 本例只覆盖两项预算恰好达到上限的有效路径，不验证超限拒绝、稳定诊断、错误恢复或重复执行一致性。
- JSON 解析成功和既有测试通过均不代表新夹具的 YAML 已被解析，也不证明展开次数能映射为 CPU、耗时或峰值内存上限。

### 未验证假设

- `limits.max_alias_depth`、`limits.max_alias_expansions`、深度恢复与全文档按引用计数的规则均为待后续原型和测试验证的实验契约，不是已批准的 Specry 架构或生产默认值。
- `expected.document` 的完整嵌套形状、达到上限即接受以及空诊断集合均为候选期望，不是当前实现行为的实测结论；共享子图的长期对象身份与资源预算语义仍未决定。

## alias 深度与展开上限：无效夹具

`fixtures/alias-深度与展开上限-invalid.json` 是本地单文档合成无效输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` 的 Acceptance 例 2。**无效字段是 `yaml` 与 `limits.max_alias_depth` 的组合**：内嵌 YAML 与有效夹具相同，但本次 `max_alias_depth` 从 `3` 降为 `2`，使 `root: *c` 触发的三级 alias 引用链超过上限。上限值 `2` 本身不是非法参数，内嵌 YAML 也不是在所有预算下都无效。

### 字段与预期拒绝原因

| 字段 | 含义 |
| --- | --- |
| `source` | 逻辑输入名称 `<synthetic-depth>`，应与预期诊断的 `source` 一致。 |
| `yaml` | 含三个唯一且已定义 anchor、三处显式 alias 的本地 UTF-8 YAML 字符串；`root` 的引用链深度为 `3`。 |
| `limits.max_alias_depth` | 本例允许的最大 alias 引用链深度为 `2`，与上述 `yaml` 组合后明确超限。 |
| `limits.max_alias_expansions` | 全文档展开预算仍为 `6`，用于隔离深度超限，不得把本例误分类为展开次数超限。 |
| `expected.valid` | 期望为 `false`。 |
| `expected.document` | 期望为 `null`，不向后续投影提供部分展开文档。 |
| `expected.rejection_reason` | 明确记录拒绝原因：`root` 的最外层 alias `*c` 触发深度为 `3` 的引用链，超过上限 `2`。 |
| `expected.diagnostics` | 期望恰好一项诊断；`source` 为 `<synthetic-depth>`，`path` 为 `root`，1 基 `line` 和 `column` 分别为 `6`、`7`，定位 `root: *c` 中最外层 alias 的 `*`。 |
| `expected.diagnostics[0].message_contains` | 夹具要求消息同时包含 `depth`、观察值 `3` 和上限 `2`；精确诊断码与完整稳定消息留给任务 2.6。 |

### 稳定诊断码、消息与排序（任务 2.6）

- 深度超限的实验诊断码固定为 `alias-depth-exceeded`，上述无效夹具的精确 `message` 为 `alias depth 3 exceeds limit 2`。主位置仍为 `root` 的 `<synthetic-depth>:6:7`，完整格式化文本为 `<synthetic-depth>:6:7: root: alias-depth-exceeded: alias depth 3 exceeds limit 2`。
- 展开次数超限的实验诊断码固定为 `alias-expansion-exceeded`；合成例中第三个 `*base` 的精确 `message` 为 `alias expansion 3 exceeds limit 2`，主位置为 `root[2]` 的 `<synthetic-expansion>:5:5`。
- 原型在事件遍历中收集检测到的 alias 上限诊断，存在诊断时不构造文档，并按 `(line, column, path, code, message)` 升序排列。新增顺序案例中的 `zeta` `(6,7)` 先于 `alpha` `(7,8)`，不会按路径字母序颠倒；测试还逐项断言精确码、路径、行列、完整消息及重复执行一致性。
- 这些码、消息、继续收集诊断的方式和排序键均是可替换实验契约，不是已批准的 Specry 生产 API 或长期诊断标准。实测与边界见 `docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` 的任务 2.6 记录。

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json
```

该命令只验证外层 JSON 可解析，不执行 YAML 解析器、alias 展开、预算检查或诊断断言。

### 观察结果

- 任务 2.5 于 2026-12-03 实际运行上述 `json.tool` 命令，外层 JSON 解析成功。
- 本任务只新增无效夹具及本文档，没有新增或修改原型与测试，也没有把上述 `expected` 字段作为已执行行为的结果。

### 限制

- 本例只覆盖同一 YAML 在较低深度预算下的一个孤立缺陷，不覆盖展开次数超限、循环、悬空或重复 anchor、分叉 DAG、展开宽度炸弹或跨文档 alias。
- JSON 解析成功不代表内嵌 YAML 已被原型拒绝，也不代表诊断码、位置、消息或重复执行一致性已经由测试验证。
- 单个合成案例不能代表真实项目分布、生产默认阈值、错误恢复能力或 CPU、耗时与峰值内存上限。

### 未验证假设

- `expected.rejection_reason`、诊断字段形状及最外层 alias 定位策略是本 Spike 的实验性夹具契约，不是已批准的长期 Schema 或 Specry 架构。
- `expected.valid == false`、空 `document`、单项诊断及 `message_contains` 均为候选期望，不是本任务的实测原型行为；精确稳定诊断码与完整消息仍待任务 2.6 决策和验证。

## alias 深度与展开上限：边界案例（任务 2.7）

`fixtures/alias-深度与展开上限-boundaries.json` 固定两个本地合成案例，测试逐项读取并断言结果：

- `null-target-at-limits`：`empty: &empty` 定义空值 anchor，`root: *empty` 跟随一次；`max_alias_depth = 1` 与 `max_alias_expansions = 1` 均恰好达到上限。预期接受，两个构造值都为 `None`，诊断集合为空。
- `unicode-anchor-at-limits`：`模板: &锚点 {值: "雪"}` 与 `引用: *锚点` 使用 Unicode mapping key、anchor、alias 和值；两项上限同样均为 `1`。预期接受并保留 `模板.值 == "雪"`、`引用 == {"值": "雪"}`，诊断集合为空。

两个案例都重复执行并比较完整 `LoadResult`。原型以局部 `_UnicodeAnchorSafeLoader` 保留 `SafeLoader` 构造能力，只把 anchor/alias 名称的字母数字字符识别从 ASCII 扩展到 `str.isalnum()`，原有 `-_` 与结束分隔符规则保留；事件遍历与文档构造都使用该子类。

### 本地验证与观察结果

在仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

新增测试先在旧实现上运行：空值案例通过，Unicode 案例在 `<synthetic-unicode-alias>:1:6` 得到 `invalid-yaml`，完整结果为 32 项中 1 项失败。实现上述局部扫描器后，于 2026-12-03 重跑同一命令，实际结果为 `Ran 32 tests`、`OK`。所有输入均为本地合成数据，没有访问外部服务。

### 限制

- 空值实测只覆盖一个锚定空 scalar 和一次 alias，不覆盖空文档、空集合、多个空值引用或空值参与的超限诊断。
- Unicode 实测只覆盖一组中文 key、anchor/alias 与值，以及恰好达到上限的一次引用；不覆盖 Unicode 规范化、标点、全部字符类别、跨解析器兼容性或超限诊断中的 Unicode 路径。
- 本任务没有新增生产默认阈值、性能门槛、真实项目语料或资源消耗结论；32 项测试通过只代表当前本地运行时和固定合成输入。

### 未验证假设

- 接受空值 alias、保留两个 `None`，以及接受 Unicode 字母数字 anchor/alias，均是本 Spike 的候选边界行为，不是已批准的 Specry 产品语义。
- `str.isalnum()` 是否是长期 anchor 字符规则、是否应进行 Unicode 规范化，以及局部扫描器是否满足完整 YAML 语法和兼容性要求，均未验证。
- 保持 `SafeLoader` 构造器不代表已经完成生产安全审查；恶意输入、诊断上限和资源预算仍属于独立任务。

## alias 深度与展开上限：mutation corpus（任务 2.11）

`fixtures/mutations/topic-02.json` 是由 `src/mutation_topic_02.py` 生成的本地合成 corpus。生成器每次创建局部 `random.Random(60211)`，从 `alias-深度与展开上限-valid.json` 派生 12 个定序变体，以下四种算子各出现三次：

- `depth-over-limit`：把深度上限降为 `2`，展开上限从 `6`、`7`、`8` 中按固定序列选择；期望 `root` 的 `6:7` 返回一项 `alias-depth-exceeded`，精确消息为 `alias depth 3 exceeds limit 2`。
- `expansion-over-limit`：保留深度上限 `3`，展开上限从 `3`、`4`、`5` 中按固定序列选择；期望同一位置返回一项 `alias-expansion-exceeded`，消息记录实际展开数 `6` 与对应上限。
- `at-limit-control`：保留原夹具双上限 `3/6` 和完整文档，期望接受且无诊断。
- `plain-scalar-control`：追加一个普通顶层 scalar，保留双上限 `3/6`；期望接受、空诊断且完整文档包含新增键值。

每项包含稳定 `id`、`mutation`、`source`、`yaml`、显式 `limits` 和 `expected`。`expected` 固定完整文档或 `null`，以及精确诊断码、路径、消息、逻辑来源和 1 基行列。corpus 顶层记录实验性 `schema`、主题、种子和基线路径。JSON 使用 UTF-8、排序后的对象 key、两空格缩进和末尾换行，不写时间戳或耗时。

### 本地生成与验证

在仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/mutation_topic_02.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/mutations/topic-02.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

第一条命令可连续执行以重建同一文件；逐字节比较命令及实测摘要见 `docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` 的任务 2.11 记录。`tests/test_mutation_topic_02.py` 比较两次独立构建与已写入 corpus，检查各算子恰好出现三次，并把 12 项分别交给 alias 原型重放两次，断言完整结果及格式化诊断一致。

### 观察结果

- 任务 2.11 于 2026-12-03 实际连续执行两次生成命令，两次均为 9391 字节，逐字节比较相等，SHA-256 均为 `f54b7b8bb727a52ccd25f805545e5e7a0a5725251ae5518803e94563fd724f1c`。
- 实际运行完整单元测试 discovery，结果为 `Ran 38 tests`、`OK`；新增两项测试通过，12 个变体的期望结果均与当前原型一致。
- 所有输入均由本地有效夹具派生，没有调用外部模型、付费 API 或公网服务。

### 限制

- 本 corpus 只派生自一个三级、无环、anchor 已定义且唯一的单文档链；没有生成循环、悬空或重复 anchor、分叉 DAG、多文档、非法 YAML 或新的 alias 拓扑。
- 固定种子和本次逐字节比较只证明当前代码、基线及本地命令的可重复性，不构成跨 Python 版本、跨解析器或未来修改后的兼容性保证。
- 38 项测试通过只覆盖当前 Spike 的固定合成输入，不代表真实项目分布、生产阈值、资源消耗或性能结论。

### 未验证假设

- 四种算子、种子 `60211`、corpus 字段和期望值形状只是可替换实验选择，尚未验证为长期 fuzzing 契约或稳定 Schema。
- 当前变体对真实项目缺陷的覆盖率、长期诊断语义以及这些预算是否适合生产仍未验证；本任务不批准 Specry 生产 API、资源预算或架构。

## Topic 02 边界组合（任务 2.13）

`src/topic_02_boundary_combinations.py` 生成 `fixtures/topic-02-boundary-combinations.json`，并提供独立的 `load_and_project()` 组合入口。夹具固定重复 mapping key、alias 深度、悬空数据节点引用和错误类型四个维度的全部 15 个非空组合，另含一个注入 9 条悬空引用的 `diagnostic-overflow` 变体，共 16 个无效变体。

每项记录稳定 `id`、`defects`、`source`、内嵌 `yaml` 和精确 `expected.diagnostics`。实验常量固定为 alias 深度上限 2、展开上限 6、返回诊断上限 8；`defect_order` 只是生成维度顺序，组合入口实际按 alias 预算、重复 key、字段类型、数据引用的顺序短路。类型或引用诊断允许行列是 `null`，alias 与重复 key 诊断保留 1 基坐标。

在仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/topic_02_boundary_combinations.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-02-boundary-combinations.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

### 观察结果

- 任务 2.13 于 2026-12-03 实际运行生成命令及完整测试 discovery，结果为 `Ran 44 tests in 0.588s`、`OK`。
- 16 个无效变体都被拒绝且不返回投影；每个变体至少一项、至多八项诊断，连续两次执行的结果及精确诊断字段一致。
- 四个单缺陷变体分别覆盖 `duplicate-mapping-key`、`alias-depth-exceeded`、`missing-reference` 和 `invalid-type`。九条悬空引用只返回前八条；另一个深度 2 对照被接受且无诊断。

### 限制

- “悬空引用”仅指数据节点 ID 缺失，不是未定义 YAML alias。矩阵只覆盖普通字符串重复 key、一条三级 alias 链和 `output_ids` 的 string/sequence 类型错误。
- 短路意味着多缺陷组合不一定报告所有注入缺陷。诊断数量上限不等于解析或校验工作量上限，截断结果也没有摘要诊断。
- 实测仅限当前环境、本地合成输入和同进程重复执行，不代表真实项目、跨版本稳定性、性能或资源安全。

### 未验证假设

- 实验预算、诊断字段与排序、短路优先级及“不报告全部缺陷仍满足组合拒绝”的解释都不是已批准的 Specry 产品契约。
- 详细证据边界和未决项见 `docs/research/spike-06-yaml-hardening/findings/topic-02-boundary-combinations.md`。

## Topic 02 本地纵向场景（任务 2.17）

`fixtures/topic-02-vertical.json` 是唯一输入夹具，只包含逻辑 `source`、一段有效合成 `yaml` 和显式 alias `limits`，不保存预生成的加载、校验或投影输出。三个 scalar alias 的深度均为 1、展开总数为 3，恰好达到夹具给定的两项上限。

`tests/test_topic_02_vertical.py` 从该夹具依次调用 alias `load_document()`、共享 `validate_document()` 和 `project_document()`，完整断言三阶段输出，并重复执行比较结果及稳定 JSON 序列化。测试还检查既有 `topic_02_boundary_combinations.load_and_project()` 对同一 YAML 返回相同投影；该组合入口使用自身固定预算，此比较不证明不同预算配置等价。

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/topic-02-vertical.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

该场景只覆盖一个小型有效输入，不覆盖超限或无效输入的纵向路径、重复 key 与三阶段的交互、跨进程或跨版本稳定性。详细实测、限制和未验证假设见 `docs/research/spike-06-yaml-hardening/findings/topic-02-vertical.md`。这些实验函数和夹具不是已批准的 Specry 生产 API、资源预算或长期 Schema。

## 多文档分隔符语义：有效夹具

`fixtures/多文档分隔符语义-valid.json` 是本地合成对照输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/多文档分隔符语义.md` 的 Acceptance 例 1。这里的“有效”表示输入恰好包含一个非空 mapping 文档：开头允许一个显式 `---`，字面块标量中的 `---` 与 `...` 是普通内容，不增加文档数。

### 字段

| 字段 | 含义 |
| --- | --- |
| `source` | 调用方提供的逻辑输入名称 `<synthetic-valid>`，不是文件系统路径。 |
| `yaml` | 本地 UTF-8 YAML 字符串，包含一个显式文档起始标记和一个非空 mapping。 |
| `expected` | 后续可替换原型处理同一 `source` 与 `yaml` 时的期望结果。 |
| `expected.valid` | 期望输入被接受；本对照例为 `true`。 |
| `expected.document` | 期望保留的单个 mapping 本身，不包装为文档列表。 |
| `expected.document.metadata.template` | 期望保留块标量文本 `---\n...\n`，包括两行内容及各自末尾换行。 |
| `expected.document.metadata.owner` | 期望保留普通字符串值 `specry`。 |
| `expected.diagnostics` | 期望诊断集合；本对照例为空数组。 |

### 字段关系

- `source` 与 `yaml` 共同定义输入，`expected` 是同一输入的确定性期望结果，不能分别替换后仍宣称属于同一案例。
- `yaml` 第 1 行第 1 列的 `---` 是唯一文档的显式起始标记，不表示额外文档；`metadata.template` 使用字面块标量 `|`，其中缩进的 `---` 与 `...` 都是该标量的内容。
- `expected.document.metadata.template` 必须与上述块标量内容一致。文档边界应由 YAML 解析结果识别，不能按字符串 `---` 或 `...` 直接切分，否则会产生与本夹具矛盾的结果。
- `expected.valid == true`、单个 mapping 形状的 `expected.document` 与空 `expected.diagnostics` 共同表达“恰好一个有效文档”的候选契约。本有效例没有诊断，因而不展示诊断 `source` 与输入 `source` 的对应实例。

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-valid.json
```

该命令只验证外层 JSON 可解析，不执行 YAML 解析器、多文档计数或原型逻辑。

### 观察结果

- 任务 3.2 于 2026-12-03 实际运行上述 `json.tool` 命令，外层 JSON 解析成功。
- 本任务只新增有效夹具及本文档，没有新增或执行多文档原型与测试，因此没有块标量已被 YAML 解析器保留或文档数已被正确识别的运行观察。

### 限制

- 本例仅覆盖一个小型非空 mapping、一个显式起始标记和一个字面块标量，不覆盖空文档、显式结束标记的边界、多个额外文档、流式块标量、带引号标量、YAML 指令、CRLF 或真实项目分布。
- JSON 解析成功不代表内嵌 YAML 已被接受，也不代表 `expected` 字段、重复执行一致性或分隔符语义已经由测试验证。
- 真正的第二个非空文档及其拒绝与定位不属于本有效夹具，不能由本例推断无效输入行为。

### 未验证假设

- `source`、`yaml`、`expected` 的形状是供后续 Spike 任务使用的实验性夹具契约，不是已批准的长期 Schema。
- `expected.valid == true`、保留单个 mapping 和块标量文本、空诊断集合，以及通过 YAML 解析结果而非文本切分识别边界，均为待后续原型和测试验证的候选规则，不是已批准的 Specry 架构或生产 API。

## 多文档分隔符语义：无效夹具

`fixtures/多文档分隔符语义-invalid.json` 是本地合成无效输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/多文档分隔符语义.md` 的 Acceptance 例 2。**无效字段是 `yaml`**：内嵌 YAML 的第 3 行第 1 列出现第二个列 1 的 `---`，引入第二个非空 mapping 文档，违反恰好一个文档的实验契约。两个文档分别具有合法 YAML 语法，但它们的组合不符合本主题的单文档输入范围；外层 JSON 语法有效，因此 JSON 可解析与内嵌 YAML 组合应被拒绝并不矛盾。

### 字段与预期拒绝原因

| 字段 | 含义 |
| --- | --- |
| `source` | 逻辑输入名称 `<synthetic-multiple>`，应与预期诊断的 `source` 一致。 |
| `yaml` | 含两个非空 mapping 文档的 YAML 字符串；第二个文档由第 3 行第 1 列的 `---` 引入。 |
| `expected.valid` | 期望为 `false`，不得合并文档、转换为文档列表或静默采用 first-wins/last-wins。 |
| `expected.document` | 期望为 `null`，不得保留第一个文档供后续投影。 |
| `expected.rejection_reason` | 明确记录拒绝原因：第二个非空文档违反单文档实验契约，必须拒绝整个输入。 |
| `expected.diagnostics` | 期望恰好一项诊断；`source` 为 `<synthetic-multiple>`，`path` 为 `documents[1]`，1 基 `line` 和 `column` 分别为 `3`、`1`，定位第二个 `---`。 |
| `expected.diagnostics[0].message_contains` | 夹具要求消息同时包含 `additional document` 和 `single document`，以区分额外文档违反单文档契约与 YAML 语法错误；精确诊断码与完整稳定消息留给任务 3.6。 |

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-invalid.json
```

该命令只验证外层 JSON 可解析，不执行 YAML 解析器、多文档计数或原型逻辑。

### 观察结果

- 任务 3.5 于 2026-12-03 实际运行上述 `json.tool` 命令，外层 JSON 解析成功。
- 本任务只新增无效夹具及本文档，没有新增或修改原型与测试，也没有把上述 `expected` 字段作为已执行行为的结果。

### 限制

- 本例只覆盖两个非空 mapping 文档及一个额外文档分隔符，不覆盖空文档、显式结束标记、更多额外文档、块标量或带引号标量中的分隔符文本、YAML 指令、CRLF、错误恢复或真实项目分布。
- JSON 解析成功不代表内嵌 YAML 已被原型拒绝，也不代表诊断码、位置、消息或重复执行一致性已经由本夹具直接测试验证。
- 单个合成案例不能代表真实项目分布、生产兼容性、错误恢复能力或性能。

### 未验证假设

- `expected.rejection_reason`、诊断字段形状、`documents[1]` 路径及定位第二个 `---` 的策略是本 Spike 的实验性夹具契约，不是已批准的长期 Schema 或 Specry 架构。
- `expected.valid == false`、空 `document`、单项诊断及 `message_contains` 均为候选期望，不是本任务的实测原型行为；精确稳定诊断码、完整消息和排序仍待任务 3.6 决策和验证。

## 多文档分隔符语义：稳定诊断（任务 3.6）

- 额外文档的实验诊断码固定为 `multiple-documents`，完整消息固定为 `additional document is not allowed; expected a single document`。双文档案例的主位置仍为第二个 `---` 的 `<synthetic-multiple>:3:1`，路径为 `documents[1]`；测试直接断言精确码、来源、路径、1 基行列、完整消息及完整格式化文本。
- 原型为每个额外文档生成 `documents[index]` 诊断，并按 `(line, column, path, code, message)` 升序排列。新增三文档案例精确断言 `documents[1]` `(2,1)` 先于 `documents[2]` `(4,1)`，且同一输入两次执行的诊断和格式化文本一致。
- 详细实验记录、限制与未验证假设见 `docs/research/spike-06-yaml-hardening/topics/多文档分隔符语义.md` 的任务 3.6 记录。这些规则是本 Spike 的可替换实验契约，不是已批准的 Specry 生产 API、诊断标准或长期架构。

### 本地验证与观察结果

在仓库根目录实际运行：

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

修改实现前，新增顺序测试因旧实现遗漏 `documents[2]` 而按预期失败；修改后于 2026-12-03 重跑同一命令，结果为 `Ran 55 tests`、`OK`。全部输入为本地合成数据，没有访问外部服务。

### 限制

- 新增顺序实测只覆盖三个非空 mapping 文档及两个不同源码位置，不覆盖空文档、显式结束标记、混合诊断、语法错误恢复或真实项目分布。
- 55 项测试通过不构成跨解析器、跨版本、性能或生产兼容性结论。

### 未验证假设

- 收集全部额外文档诊断、精确英文措辞及排序键是否适合长期使用尚未验证；诊断数量上限和编辑器跳转体验仍需独立决策。

## 多文档分隔符语义：mutation corpus（任务 3.11）

`fixtures/mutations/topic-03.json` 是由 `src/mutation_topic_03.py` 生成的本地合成 corpus。生成器每次创建局部 `random.Random(60311)`，从 `多文档分隔符语义-valid.json` 派生 12 个定序变体，以下四种算子各出现三次：

- `additional-document`：追加一个非空 mapping 文档，期望在第二个 `---` 的 `7:1` 返回一项 `multiple-documents`，路径为 `documents[1]`。
- `multiple-additional-documents`：追加两个非空 mapping 文档，期望按源码顺序在 `7:1`、`10:1` 返回 `documents[1]`、`documents[2]` 两项诊断。
- `block-scalar-marker-control`：在原字面块标量中增加一行缩进的 `---` 或 `...`；期望接受、保留更新后的完整块标量文本且无诊断。
- `implicit-start-control`：移除基线开头唯一的显式 `---`；期望接受同一个 mapping，块标量内容不变。

每项包含稳定 `id`、`mutation`、`source`、内嵌 `yaml` 和 `expected`；`expected` 固定完整文档或 `null`，以及精确诊断码、路径、消息、逻辑来源和 1 基行列。corpus 顶层记录实验性 `schema`、主题、种子和基线路径。JSON 使用 UTF-8、排序后的对象 key、两空格缩进和末尾换行，不写时间戳或耗时。

### 本地生成与验证

在仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/src/mutation_topic_03.py
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/mutations/topic-03.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

第一条命令可连续执行以重建同一文件。`tests/test_mutation_topic_03.py` 比较两次独立构建与已写入 corpus，检查各算子恰好出现三次，并把 12 项分别交给多文档原型重放两次，断言完整结果及格式化诊断一致。

### 观察结果

- 任务 3.11 于 2026-12-03 实际连续执行两次生成命令，两次均为 7634 字节，逐字节比较相等，SHA-256 均为 `133ef3fcca681f7c79ccd47fa5b780fa58d1e183cc61d6f0fdc0d6b9ef15a1f3`。
- 实际运行 `python -m json.tool`，生成文件解析成功；完整单元测试 discovery 结果为 `Ran 63 tests in 2.069s`、`OK`，新增两项测试通过，12 个变体的期望结果均与当前原型一致。
- 所有输入均由本地有效夹具派生，没有调用外部模型、付费 API 或公网服务。

### 限制

- 本 corpus 只从一个小型单文档基线追加非空 mapping、修改字面块标量或移除首个显式起始标记；不覆盖空文档、连续分隔符、显式 `...`、YAML 指令、CRLF、非法 YAML 或真实项目分布。
- 固定种子和两次逐字节比较只证明当前生成器、基线夹具及本地命令的可重复性，不构成跨 Python 版本或未来修改后的兼容性保证。
- 63 项测试通过只覆盖当前 Spike 的固定合成输入，不代表生产多文档策略、诊断上限、性能或资源安全结论。

### 未验证假设

- 四种算子、种子 `60311`、corpus 字段和期望值形状只是可替换实验选择，尚未验证为长期 fuzzing 契约或稳定 Schema。
- 当前变体对真实项目缺陷的覆盖率及长期诊断语义仍未验证；本任务不批准 Specry 生产 API、多文档产品策略或架构。
