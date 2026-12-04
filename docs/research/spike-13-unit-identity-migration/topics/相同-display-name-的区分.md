# 相同 display name 的区分：证据基线

> 范围：Specry Phase-0、可替换的 Spike-13 研究材料，不是已批准的 Specry 架构、统一身份规范或生产 API。本文件建立任务 2.1 的证据基线，并在末尾记录任务 2.7 的边界实验；合成验收使用本地固定值，不代表真实项目的名称分布或交互决策。

## Evidence

### 仓库观察

| 编号 | 仓库来源路径 | 直接观察结果 |
| --- | --- | --- |
| E-01 | `openspec/changes/spike-13-unit-identity-migration/proposal.md:5-26` | 本 change 研究 unit 在重命名、移动、合并和导入迁移时的标识与引用生命周期；输出被限定为隔离研究和原型，不批准产品架构或生产 API。 |
| E-02 | `openspec/changes/spike-13-unit-identity-migration/specs/stable-unit-identity/spec.md:9-52` | 探索契约要求使用命名的本地合成夹具、记录可复现上下文、提供稳定可定位的失败诊断，并区分仓库观察、合成结果、假设与未决产品决策；禁止外部服务副作用。 |
| E-03 | `spikes/unit-indexing/fixture.py:24-32` | `MockUnit` 将 `id`、`display_name`、`scope`、`aliases` 和 `related_ids` 表示为不同字段，因此显示名与标识在数据结构上不是同一项。 |
| E-04 | `spikes/unit-indexing/fixture.py:83-102` | 既有合成边界数据包含两个 `display_name="Search"` 的 unit：原始 ID 分别为 `edge-search-personal` 与 `edge-search-team`，`scope` 和 `aliases` 也不同。该夹具证明同名输入可以被表示，不证明其引用消解策略已经确定。 |
| E-05 | `spikes/unit-indexing/opaque_alias.py:15-20,37-48` | `assign_opaque_ids` 以原始 `unit.id` 和固定 `id_length` 派生标识，并在 assignment 中保留原 unit；`display_name` 不参与派生计算。 |
| E-06 | `spikes/unit-indexing/opaque_alias.py:51-81` | 索引把每个 unit 的 `display_name` 和显式 `aliases` 都注册为可查询名称；构造时拒绝的是重复派生标识，而不是重复显示名。名称归一化后，不同 unit 的标识可以被追加到同一归一化名称的映射中。 |
| E-07 | `spikes/unit-indexing/opaque_alias.py:104-131` | `find_collisions()` 对至少匹配两个标识的归一化名称输出 `normalized_alias`、`unit_ids`、`identifiers` 和 `raw_aliases`；`query(alias)` 输出全部匹配标识的元组，未命中时输出空元组，没有自动选择单个结果。 |
| E-08 | `spikes/unit-indexing/tests/test_alias_edges.py:28-54` | 既有测试断言两个不同 ID 的归一化别名发生碰撞时，查询返回两个标识，碰撞记录保留两个原始 ID 与原始别名；删除其中一个冲突别名后，查询只剩另一个标识且碰撞消失。该例是归一化别名冲突证据，不是精确相同 `display_name` 的独立测试。 |

### 输入输出契约（既有实验接口）

以下仅转写 `spikes/unit-indexing` 的可替换实验行为，作为本主题后续合成案例的复用基线，不将其提升为跨 Spike 共同契约。

| 接口 | 输入 | 输出或拒绝行为 |
| --- | --- | --- |
| `MockUnit` | `id`、`scenario`、`candidate_type`、`display_name`、`scope`、`aliases`、`related_ids`；后两者为元组 | 一个不可变合成 unit 快照；相同 `display_name` 不要求相同 `id` 或 `scope`。 |
| `assign_opaque_ids(units, id_length=12)` | 可迭代的 `MockUnit`；每个原始 `id` 非空；`1 <= id_length <= 64` | 按输入顺序输出 `OpaqueAliasAssignment(unit, identifier)` 元组；`identifier` 是原始 ID 的 UTF-8 SHA-256 十六进制摘要按指定长度截断的结果，原 unit 被保留。 |
| `OpaqueAliasIndex(assignments)` | 派生标识互不重复的 assignments | 注册各项的显示名与别名；重复派生标识抛出 `ValueError("duplicate opaque identifier")`，重复显示名本身不被该检查拒绝。 |
| `OpaqueAliasIndex.query(alias)` | 一个名称字符串；匹配键使用 NFKC + `casefold()` | 匹配标识的元组；同名多项全部返回，未命中返回 `()`。接口没有 `scope` 参数，也不返回“唯一推荐项”。 |
| `OpaqueAliasIndex.find_collisions()` | 已构造的索引 | 每个多重匹配名称对应一个 `OpaqueAliasCollision`，其中同时给出归一化名称、原始 unit ID、派生标识和原始名称；无多重匹配时返回 `()`。 |

**本主题待检验的最小区分不变量：** 两个原始 ID 和派生标识不同、`display_name` 完全相同的 unit 被同时索引后，名称查询必须保留两个可区分结果，碰撞记录必须能定位两个原始 ID；不得因名称相同而静默覆盖其中一个 unit。

### 限制

- L-01：以上是对既有源码、夹具和测试断言的阅读观察；本任务没有新增或运行主题 2 的原型与测试，也没有把 E-08 的归一化别名例冒充为精确同名例的实测结果。
- L-02：`query` 返回多个标识只能说明当前索引保留了候选，不能说明真实调用方应依据 `scope`、`candidate_type`、权限或交互提示选择哪一个。
- L-03：当前查询与碰撞记录沿用输入和插入顺序；既有证据没有建立跨输入排列的稳定排序契约。
- L-04：`scope` 在既有数据中只是合成字符串，没有全局唯一性、可见性或命名空间语义保证；NFKC + `casefold()` 也不等于跨语种翻译或完整 Unicode 身份规则。

## Unknown

### 未验证假设

- A-01：后续最小验收可固定 `id_length=12`、输入顺序及两个不同的原始 ID，只让 `display_name` 相同，以隔离同名区分行为。这些是实验控制条件，不是真实系统 ID 连续性或顺序保证的背书。
- A-02：后续验收可把 `scope="inbox"` 与 `scope="team/catalog"` 当作定位合成 unit 的辅助标签；它们是否适合真实权限边界、用户展示或自动消解尚未验证。

### 未知项

- U-01：**当一个显示名对应多个稳定 ID 时，调用方应提供什么上下文或收到什么诊断，才能在自动引用、交互选择和跨范围导入中确定目标？** `spikes/unit-indexing/opaque_alias.py:130-131` 只按名称返回全部标识，`spikes/unit-indexing/fixture.py:83-102` 虽提供同名不同范围的合成表示，但二者都没有决定排序、选择、拒绝或澄清规则；本基线不预选答案。

## Acceptance

### 可判定合成验收例

此例定义后续原型的预期行为，使用纯本地合成值；它是待执行验收，不是本任务已经取得的测试通过结果。

**固定输入**

共同字段为 `scenario="test"`、`candidate_type="custom-type"`、`aliases=()`、`related_ids=()`、`id_length=12`，输入顺序固定为 `first`、`second`。

| 顺序 | `id` | `display_name` | `scope` |
| --- | --- | --- | --- |
| 1 | `first` | `Search` | `inbox` |
| 2 | `second` | `Search` | `team/catalog` |

对两个 `MockUnit` 依次调用 `assign_opaque_ids`，再按同一顺序构造 `OpaqueAliasIndex`。

**可判定预期**

1. 两个 assignment 分别保留对应输入 unit，其 `identifier` 精确等于 `a7937b64b8ca` 与 `16367aacb67a`，且互不相同；固定值分别由 `sha256(b"first")` 和 `sha256(b"second")` 的前 12 个十六进制字符独立给出。
2. 索引接受这两个派生标识不同的 unit；`query("Search")` 与 `query("SEARCH")` 都精确返回 `("a7937b64b8ca", "16367aacb67a")`，不得只返回其中一项。
3. `find_collisions()` 精确返回一项，其字段为 `normalized_alias="search"`、`unit_ids=("first", "second")`、`identifiers=("a7937b64b8ca", "16367aacb67a")`、`raw_aliases=("Search", "Search")`。
4. `query("missing")` 精确返回 `()`，作为未命中对照；该结果不得被解释为同名候选已经消解。

**后续本地复现入口**

任务 2.3 起按 OpenSpec 约定使用：

```bash
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

任务 2.1 不创建该主题的夹具、测试目录或原型，因此此处没有虚构测试运行结果。

## 任务 2.7：边界合成实验

以下案例均以 `fixtures/相同-display-name-的区分-valid.json` 为控制底稿，由 `tests/test_相同_display_name_的区分.py` 在内存中只修改指定字段；所有值均为本地合成数据。实现位于 `src/相同_display_name_的区分.py`，路径均相对 `spikes/spike-13-unit-identity-migration/`。

### 观察结果

| 边界 | 合成变更 | 测试明确断言及本地观察 |
| --- | --- | --- |
| 空字符串 | 两个 unit 的 `display_name` 都改为 `""` | 输入被 `DisplayNameDistinctionError` 拒绝；诊断按位置顺序精确为 `DISPLAY_NAME_EMPTY at units[0].display_name` 与 `DISPLAY_NAME_EMPTY at units[1].display_name`，消息均为 `display name must be a non-empty string`。 |
| 派生长度上限 | `id_length=64` | 输入被接受；`first`、`second` 分别得到完整 64 位摘要 `a7937b64b8caa58f03721bb6bacf5c78cb235febe0e70b1b84cd99541461a08e`、`16367aacb67a4a017c8da8ab95682ccb390863780f7114dda0a0e0c55644c7c4`，查询 `Search` 仍按固定输入顺序返回这两个不同标识。 |
| 超过派生长度上限 | `id_length=65` | 在派生前拒绝输入；精确诊断为 `DISPLAY_NAME_ID_LENGTH_OUT_OF_RANGE`，位置 `id_length`，消息 `id_length must be between 1 and 64`。 |
| Unicode 同名 | 两个 `display_name` 都改为 `Ｓtraße` | 查询原始名称和 `STRASSE` 均返回 `a7937b64b8ca`、`16367aacb67a`；唯一碰撞的 `normalized_alias` 为 `strasse`，同时保留两个原始 ID 及两个未改写的 `raw_aliases`。 |

在仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

2026-12-04 本地实际结果为 `Ran 54 tests in 0.244s`、`OK`。相对任务 2.6 的 50 项测试，本次新增 4 项边界测试全部通过，既有 50 项也保持通过；耗时只是本次运行观察，不是性能目标。

### 限制

- 空值案例只覆盖空字符串，不覆盖 JSON `null`、缺失字段、错误类型或纯空白名称；拒绝空显示名是本 Spike 的显式实验处理，不是全局名称规范。
- 64 位上限沿用 `spikes/unit-indexing` 的既有实验接口，不证明截断标识在任意规模下无碰撞，也不构成生产长度决策。
- Unicode 案例只覆盖当前 Python 运行时中 NFKC 与 `casefold()` 对单个合成名称的处理，不覆盖 NFC/NFD、跨平台文件系统、翻译或所有 Unicode 版本。
- 固定输入顺序只用于复现候选与碰撞结果；本实验没有验证自动选择、权限过滤、交互澄清或真实引用消解。

### 未验证假设

- 真实调用方是否应拒绝空显示名，以及是否应保留全部同名候选，尚未由真实工作流验证。
- `DISPLAY_NAME_EMPTY`、`DISPLAY_NAME_ID_LENGTH_OUT_OF_RANGE`、字段位置和英文消息能否直接用于真实工具尚未验证；它们仅是本 Spike 局部诊断。
- 完整 64 位摘要和 Unicode 归一化是否应成为长期 Specry 行为仍是未决产品问题，本实验不表示相关架构已获批准。
