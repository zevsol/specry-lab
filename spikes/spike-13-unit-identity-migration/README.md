# Spike 13：Unit 身份与迁移

本目录是可替换的 Phase-0 研究原型区，不是已批准的 Specry 架构、统一身份规范或生产 API。当前记录稳定 ID 不变量与相同 display name 区分的本地合成夹具；`expected` 和 `expected_rejection` 分别是行为预期与待验证拒绝预期，实际验证范围以本地单元测试结果为准。

## 稳定 ID 不变量：有效夹具

夹具位于 `fixtures/稳定-id-不变量-valid.json`，依据 `docs/research/spike-13-unit-identity-migration/topics/稳定-id-不变量.md` 的验收例编写。所有值均为本地合成数据，不对应真实用户或项目。

### 顶层字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本 Spike 私有夹具结构的版本，当前为 `1`。 |
| `fixture_id` | 夹具名称，与文件名主体一致。 |
| `description` | 本合成例的控制条件说明。 |
| `id_length` | 派生标识的十六进制字符数，固定为 `12`。 |
| `snapshots.before` | 变更前的 unit 快照。 |
| `snapshots.after` | 变更后的 unit 快照。 |
| `expected` | 后续原型和单元测试应验证的确定性预期。 |

### unit 快照字段

`before` 与 `after` 都具有以下七个字段，对应既有可替换实验 `spikes/unit-indexing/fixture.py` 中 `MockUnit` 的输入字段。JSON 数组在适配为 `MockUnit` 时应转换为元组。

| 字段 | 含义 | 本例关系 |
| --- | --- | --- |
| `id` | 原始 unit 标识，也是派生标识的唯一输入。 | 两个快照均为 `search`。 |
| `scenario` | 合成场景标签。 | 两个快照均为 `test`。 |
| `candidate_type` | 候选 unit 类型标签。 | 两个快照均为 `custom-type`。 |
| `display_name` | 展示名称，同时会进入别名索引。 | 从 `Search` 改为 `Lookup`。 |
| `scope` | 本例中的合成范围或移动表示。 | 从 `inbox` 改为 `archive`。 |
| `aliases` | 显式别名列表。 | 从 `["search"]` 改为 `["Search", "lookup"]`。 |
| `related_ids` | 关联的原始 unit ID 列表。 | 两个快照均为空，排除关联迁移变量。 |

### 预期字段及关系

| 字段 | 待验证预期 |
| --- | --- |
| `expected.before_identifier` | 对 `before` 派生标识的结果为 `241932906782`。 |
| `expected.after_identifier` | 对 `after` 派生标识的结果也为 `241932906782`。 |
| `expected.after_index.queries` | 用 `after` 的 assignment 建索引后，各查询字符串应返回的标识列表。 |
| `expected.after_index.collisions` | `after` 索引的归一化别名冲突列表；单 unit 例中应为空。 |
| `expected.after_alias_removal.removed_alias` | 从 `after` 索引删除的原始别名 `Search`。 |
| `expected.after_alias_removal.query` | 删除后再次查询的字符串 `Search`。 |
| `expected.after_alias_removal.identifiers` | 删除后的查询结果应为空列表。 |
| `expected.after_alias_removal.assignment_identifier` | 删除别名不会改变已经派生的 assignment 标识。 |

核心关系如下：

1. 固定 `id_length=12`，且 `before.id == after.id == "search"`；两个派生标识应等于 `sha256(b"search")` 的前 12 个十六进制字符。
2. 两个快照只有 `display_name`、`scope` 和 `aliases` 不同，因此该例只隔离检验这些变化不影响派生标识。
3. `after` 索引同时收录展示名称和显式别名。`Search` 与 `search` 经 NFKC 和大小写折叠后命中同一别名，`Lookup` 命中展示名称；三项查询都应只返回该标识。
4. 删除别名 `Search` 后，查询 `Search` 应不再命中，但 assignment 的标识仍不变。ID 稳定性与旧别名是否保留是两个独立观察项。

### 本地语法验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json
```

该命令只验证 JSON 可解析并输出格式化内容，不执行派生标识或别名索引逻辑。

## 稳定 ID 不变量：无效夹具

夹具位于 `fixtures/稳定-id-不变量-invalid.json`，所有值均为本地合成数据。相对有效例，快照数据仅将 `snapshots.after.id` 从 `search` 改为 `lookup`，使 `snapshots.before.id != snapshots.after.id`。

**无效字段是 `snapshots.after.id`。** 本主题的最小不变量以原始 `unit.id` 保持不变为实验前置条件，因此预期拒绝原因是：两快照的原始 ID 分别为 `search` 和 `lookup`，无法作为“仅改变显示名、范围和别名”的有效输入。`expected_rejection.field` 记录该字段位置，`expected_rejection.reason` 记录上述原因。此限制只用于本合成例的输入控制，不表示真实系统不得改变 ID，也不定义 ID 变化时的迁移规则。

### Spike 局部稳定诊断

`run_stable_id_invariant` 在派生标识前检查原始 ID，并以 `StableIdInvariantError` 拒绝无效输入。异常的 `diagnostics` 是按 `(location, code, message)` 字典序排列的元组；每项包含稳定的 `code`、点分字段位置 `location` 和确定性 `message`。异常字符串按同样顺序逐行输出 `<code> at <location>: <message>`。

| 错误码 | 位置 | 消息 |
| --- | --- | --- |
| `STABLE_ID_EMPTY` | 对应的 `snapshots.before.id` 或 `snapshots.after.id` | `unit id must be a non-empty string` |
| `STABLE_ID_MISMATCH` | `snapshots.after.id` | 当前无效夹具精确为 `expected snapshots.after.id to equal snapshots.before.id ('search'), got 'lookup'` |
| `STABLE_ID_LENGTH_OUT_OF_RANGE` | `id_length` | `id_length must be between 1 and 64` |

这些错误码和排序规则仅属于本可替换 Spike，不是 Specry 全局诊断规范。

在仓库根目录运行语法验收：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json
```

该命令只验证 JSON 可解析，不执行字段校验或证明拒绝行为。

## 稳定 ID 不变量：任务 1.7 边界案例

四个边界测试均以本地有效夹具为控制底稿，只修改下表所列字段；输入值、预期标识和诊断均由测试明确断言。

| 边界 | 合成变更 | 明确预期 |
| --- | --- | --- |
| 空字符串 | `before.id` 与 `after.id` 都改为 `""` | 拒绝输入，分别对 `snapshots.after.id`、`snapshots.before.id` 返回一个 `STABLE_ID_EMPTY`，且不混入 ID 不一致诊断。 |
| 长度上限 | `id_length=64` | 接受输入；两个快照都返回完整 64 位 SHA-256 十六进制值 `2419329067823cab5b4e5ac5dd18a6abf1f57f45e753f5fc934292f3085a3717`。 |
| 超过上限 | `id_length=65` | 在派生前以 `STABLE_ID_LENGTH_OUT_OF_RANGE` 拒绝，位置为 `id_length`，消息为 `id_length must be between 1 and 64`。 |
| Unicode 原始 ID | 两快照 ID 都改为 `搜索🔎`，其余有效例变化保持不变 | 接受输入；两个快照都返回 UTF-8 字节 SHA-256 的前 12 位 `ea6fd3021a98`。 |

这些案例不覆盖 NFC/NFD、跨平台别名归一化或真实身份治理；后者不能用单个 Unicode 派生例推定。

## 观察结果

- 既有 `spikes/unit-indexing/opaque_alias.py` 仅根据原始 `unit.id` 和 `id_length` 派生标识，并根据展示名称及显式别名建立可修改索引。
- 有效夹具中的标识值和查询结果来自上述源码及任务 1.1 的验收定义；它们在任务 1.2 中是待执行预期，不是当时新增原型的测试观察。
- 任务 1.5 仅新增无效输入及预期拒绝元数据，当时尚未实现显式校验；任务 1.6 已加入空 ID 与 ID 不一致诊断，任务 1.7 加入 `id_length` 越界诊断。
- 本地运行 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际结果为 `Ran 7 tests`、`OK`：原有 3 项行为保持通过，新增空字符串、64 上限、65 越界和 Unicode 4 项边界断言全部通过。

## 限制

- 本例只有一个 unit、两个快照，不覆盖真实项目分布、ID 生成与持久化、跨项目导入、合并、拆分或引用自动迁移。
- 64 个十六进制字符是既有实验允许的上限，不构成全局唯一性、无碰撞或生产长度决策；越界诊断也不定义截断或恢复策略。
- 空值边界仅覆盖空字符串；JSON `null`、缺失字段、错误类型、重复派生 ID 及其他 schema 错误尚无本主题稳定错误码。
- Unicode 案例只验证原始 ID 的 UTF-8 派生及跨快照稳定性，不验证 NFC/NFD、大小写折叠、别名碰撞或跨平台一致性。
- JSON 语法验收不能证明任何 `expected` 或 `expected_rejection` 行为；行为验证由对应测试与实现任务负责。
- 排序测试使用两个本地合成缺陷验证确定性，不证明该顺序适合所有真实工具或用户界面。

## 未验证假设

- 真实重命名或移动流程能否持续提供同一个原始 `unit.id` 尚未验证；本例固定该字段只是实验控制条件。
- 本原型满足有效夹具不代表 Specry 已采用该身份模型，也不证明真实系统会保留原始 ID。
- 错误码、点分位置、英文消息和排序规则能否直接服务真实调用方尚未验证；它们只是便于本 Spike 复核的实验接口。
- 64 是否应成为真实系统上限，以及 Unicode 原始 ID 在派生前是否应归一化，均是未决产品问题，本任务不作选择。

## 任务 1.11：固定种子操作序列

`fixtures/mutations/topic-01.json` 是由 `src/topic_01_mutations.py` 生成的本地合成夹具，固定种子为 `130111`，共 12 步，`rename`、`move`、`import` 各 4 步。它只描述操作及其合成字段，不执行迁移，也不定义 Specry 生产 API。

所有操作都以 `unit_id="search"` 为实验控制条件；`unit.identifier` 复用该原始 ID 的 12 位派生结果 `241932906782`。`rename` 记录 `from_display_name` 与 `to_display_name`，`move` 记录 `from_scope` 与 `to_scope`，且前后状态相连、目标不与来源相同。`import` 记录合成的 `source_project`、源和目标 unit ID，以及导入时的目标显示名和范围；本任务没有实现或验证真实导入行为。

生成器用 SHA-256 对 `topic-01-v1|seed|sequence|stream` 计数器输入派生候选索引，不依赖随机模块、时间戳或进程哈希随机化。JSON 使用 UTF-8、两个空格缩进、排序键及单个末尾 LF。操作类型按固定周期排列，种子只选择操作数；这只是便于复核的 Spike 局部规则。

在仓库根目录可用 Bash 逐字节比较两个独立生成结果，并比较第三次生成结果与已保存夹具：

```bash
cmp \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) &&
cmp \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) \
  spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json
```

两条 `cmp` 均无输出且退出码为 0 时表示完全一致。`tests/test_topic_01_mutations.py` 还在不同 `PYTHONHASHSEED` 下运行两个独立进程，并断言操作覆盖、受控 ID、连续状态及非空操作边界。详细结果和结论边界见 `docs/research/spike-13-unit-identity-migration/findings/topic-01-mutations.md`。

## 任务 1.16：Unicode 与平台输入碰撞

`fixtures/mutations/topic-01-unicode-collisions.json` 是本地合成夹具，包含 NFC/NFD 与大小写折叠、兼容字符与大小写展开、同 owner 重复变体、重音差异四组案例。`synthetic-macos-nfd`、`synthetic-windows-nfc` 和 `synthetic-linux-mixed` 只是把输入分别转换为 NFD、NFC 或保留混合写法的测试 profile，不表示在真实操作系统或文件系统上执行。

`src/topic_01_unicode_collisions.py` 复用 `spikes/unit-indexing/opaque_alias.py` 的 NFKC + `casefold()` 索引。输出按 unit ID 和归一化 alias 稳定排序；`alias_counts`、`collisions`、`queries` 分别用于观察同 owner 幂等、跨 unit 碰撞及查询目标。输出还记录当前 Python 的 Unicode 数据版本，避免把结果外推到未运行的运行时。

在仓库根目录运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover \
  -s spikes/spike-13-unit-identity-migration/tests -v
PYTHONDONTWRITEBYTECODE=1 python \
  spikes/spike-13-unit-identity-migration/src/topic_01_unicode_collisions.py
```

2026-12-04 本地实际结果为 `Ran 47 tests in 0.249s`、`OK`，其中任务 1.16 新增 7 项测试。三个 profile 均得到 4 个案例和 2 个显式跨 unit 碰撞；两个不同 `PYTHONHASHSEED` 的独立进程输出逐字节一致。平台 profile 是合成输入控制，不是真实跨平台兼容性证明。详细观察、限制与未验证假设见 `docs/research/spike-13-unit-identity-migration/findings/topic-01-identity-continuity.md` 的任务 1.16 部分。

## 相同 display name 的区分：有效夹具

夹具位于 `fixtures/相同-display-name-的区分-valid.json`，依据 `docs/research/spike-13-unit-identity-migration/topics/相同-display-name-的区分.md` 的可判定合成验收例编写。所有值均为本地合成数据，不对应真实用户或项目；`expected` 是后续原型与单元测试的待验证预期，不是本任务已经取得的行为测试结果。

### 顶层字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本 Spike 私有夹具结构的版本，当前为 `1`。 |
| `fixture_id` | 夹具名称，与文件名主体一致。 |
| `description` | 本合成例的控制条件说明。 |
| `id_length` | 派生标识的十六进制字符数，固定为 `12`。 |
| `units` | 按固定顺序排列的两个 unit 快照。 |
| `expected` | 后续原型和单元测试应验证的确定性预期。 |

### unit 字段及关系

`units` 中两项都具有以下七个字段，对应既有可替换实验 `spikes/unit-indexing/fixture.py` 中 `MockUnit` 的输入字段。JSON 数组在适配为 `MockUnit` 时应转换为元组。

| 字段 | 含义 | 本例关系 |
| --- | --- | --- |
| `id` | 原始 unit 标识，也是派生标识的唯一输入。 | 按输入顺序分别为 `first`、`second`，二者不同。 |
| `scenario` | 合成场景标签。 | 两项均为 `test`。 |
| `candidate_type` | 候选 unit 类型标签。 | 两项均为 `custom-type`。 |
| `display_name` | 展示名称，同时会进入别名索引。 | 两项均精确为 `Search`，是本例的同名控制条件。 |
| `scope` | 合成范围标签。 | 分别为 `inbox`、`team/catalog`，只用于辅助区分两个输入。 |
| `aliases` | 显式别名列表。 | 两项均为空，隔离展示名称自身的碰撞。 |
| `related_ids` | 关联的原始 unit ID 列表。 | 两项均为空，排除关联迁移变量。 |

### 预期字段及关系

| 字段 | 待验证预期 |
| --- | --- |
| `expected.assignments` | 按 `units` 输入顺序记录 `unit_id` 与对应派生 `identifier`。 |
| `expected.index.queries` | 记录 `Search`、`SEARCH` 和未命中对照 `missing` 的查询结果。 |
| `expected.index.collisions` | 记录同名索引应保留的一项碰撞及其归一化名称、原始 ID、派生标识和原始名称。 |

核心关系如下：

1. 固定 `id_length=12`，两个原始 ID 分别派生为 `sha256(b"first")` 的前 12 位 `a7937b64b8ca` 和 `sha256(b"second")` 的前 12 位 `16367aacb67a`；显示名不参与派生。
2. 两项的 `display_name` 完全相同，但原始 ID 和派生标识不同。`Search` 与 `SEARCH` 经 NFKC 和大小写折叠后都应按输入顺序返回两个标识，不得因同名而静默覆盖其中一项。
3. 唯一预期碰撞的 `normalized_alias` 为 `search`，`unit_ids`、`identifiers` 与 `raw_aliases` 分别保留两项输入的对应值和顺序。
4. `missing` 的预期结果为空列表，仅作为未命中对照，不表示同名候选已经自动消解。

### 本地语法验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-valid.json
```

该命令只验证 JSON 可解析并输出格式化内容，不执行派生标识、索引查询或碰撞检测逻辑。

### 观察结果

- 本夹具直接采用任务 2.1 证据基线中的固定输入和预期值；两个派生值分别来自对应原始 ID 的 SHA-256 截断定义。
- 任务 2.2 只新增有效夹具与字段说明，没有新增或执行本主题的行为原型和单元测试。
- 2026-12-04 本地运行上述 `json.tool` 命令退出码为 0；现有全套测试实际结果为 `Ran 47 tests in 0.249s`、`OK`，其中没有本主题的新行为测试。

### 限制

- JSON 语法验收不能证明任何 `expected` 行为；行为验证由任务 2.3 起的测试与实现负责。
- 固定输入顺序只用于复现本例，不建立跨输入排列的稳定排序契约；`scope` 也只是合成标签，不定义权限、可见性或自动选择规则。
- 两个同名 unit 的最小案例不覆盖真实项目的名称分布、引用消解、跨项目导入或交互决策。

### 未验证假设

- 真实系统是否会持续提供不同的稳定原始 ID，以及名称查询是否应保留全部候选，尚未由本任务验证。
- 调用方应如何利用 `scope`、其他上下文或诊断选择目标仍未决；本夹具不预选产品方案，也不表示 Specry 已采用该身份模型。

## 相同 display name 的区分：无效夹具

夹具位于 `fixtures/相同-display-name-的区分-invalid.json`，所有值均为本地合成数据。相对有效例，仅将 `units[1].id` 从 `second` 改为 `first`，其余输入字段保持不变。

**无效字段是 `units[1].id`。** 本主题的最小区分不变量要求两个同名 unit 具有不同的原始 ID 和派生标识；当前两项原始 ID 均为 `first`，在 `id_length=12` 下派生标识均为 `a7937b64b8ca`，因此以重复派生标识为由拒绝输入。`expected_rejection.field` 记录该字段位置，`expected_rejection.reason` 记录上述原因。

### Spike 局部稳定诊断

`run_display_name_distinction` 在构造索引前检查派生标识，并以 `DisplayNameDistinctionError` 拒绝重复项。异常的 `diagnostics` 是按 `(location, code, message)` 字典序排列的元组；每项包含稳定的 `code`、字段位置 `location` 和确定性 `message`。异常字符串按同样顺序逐行输出 `<code> at <location>: <message>`。

| 错误码 | 位置 | 当前无效夹具的精确消息 |
| --- | --- | --- |
| `DISPLAY_NAME_DUPLICATE_IDENTIFIER` | 重复项的 `units[<index>].id`，本例为 `units[1].id` | `duplicate derived identifier 'a7937b64b8ca' for unit id 'first'; first defined at units[0].id` |

消息同时给出重复派生标识、原始 unit ID 和首次定义位置。相同 `display_name` 本身不是错误；只有派生标识重复才产生此诊断。错误码、位置字符串和字典序排序仅属于本可替换 Spike，不是 Specry 全局诊断规范。

### 本地语法验收

在仓库根目录运行：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-invalid.json
```

### 观察结果

- 既有 `OpaqueAliasIndex` 要求派生标识互不重复；本例通过重复原始 ID 构造出重复派生标识，对应既有索引的拒绝条件。
- 任务 2.6 已在构造索引前加入重复派生标识诊断；无效夹具测试精确断言 `DISPLAY_NAME_DUPLICATE_IDENTIFIER`、`units[1].id`、完整消息和异常字符串，另一个合成测试精确断言 `units[10].id` 先于 `units[2].id` 的字典序结果。
- 2026-12-04 本地运行 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际结果为 `Ran 50 tests in 0.240s`、`OK`；其中本主题的有效行为、精确诊断和稳定排序 3 项测试均通过。

### 限制

- 上述 `json.tool` 命令只验证 JSON 可解析，不执行派生标识或索引逻辑，也不证明拒绝行为。
- 本例的行为测试仅覆盖重复原始 ID 导致的重复派生标识，不覆盖空 ID、错误字段类型、缺失字段或不同原始 ID 经截断后产生的派生标识碰撞。
- 字典序排序测试使用固定合成位置验证确定性，不证明该顺序适合所有真实工具、数值索引展示或用户界面。

### 未验证假设

- 将重复原始 ID 作为本合成例的无效输入只是实验前置条件，不表示真实系统应如何合并、去重或迁移重复 ID。
- 本 Spike 局部的错误码、位置和排序尚未形成 Specry 全局契约，也不表示该可替换 Spike 已获架构批准。
