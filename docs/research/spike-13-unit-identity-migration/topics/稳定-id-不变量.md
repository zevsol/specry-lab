# 稳定 ID 不变量：证据基线

> 范围：Specry Phase-0、可替换的 Spike-13 研究材料，不是已批准的 Specry 架构、统一身份规范或生产 API。本文件保留任务 1.1 的证据基线，并在末尾追加任务 1.6 的诊断观察与任务 1.7 的边界观察；不宣称合并、导入或自动引用迁移已经得到验证。

## Evidence

### 仓库观察

| 编号 | 仓库来源路径 | 直接观察结果 |
| --- | --- | --- |
| E-01 | `openspec/changes/spike-13-unit-identity-migration/proposal.md:5-26` | 本 change 研究 unit 在重命名、移动、合并和导入迁移时的标识与引用生命周期；影响范围被限定为隔离研究和原型，且不批准产品架构或生产 API。 |
| E-02 | `openspec/changes/spike-13-unit-identity-migration/specs/stable-unit-identity/spec.md:9-52` | 探索契约要求使用命名的本地合成夹具、可复现上下文、稳定可定位的失败诊断和本地测试，并区分仓库观察、合成结果、假设与未决产品决策；禁止外部服务副作用。 |
| E-03 | `spikes/unit-indexing/fixture.py:24-32` | 既有 `MockUnit` 输入字段为 `id`、`scenario`、`candidate_type`、`display_name`、`scope`、`aliases`、`related_ids`；其中标识、显示名、范围和别名是不同字段。 |
| E-04 | `spikes/unit-indexing/opaque_alias.py:15-20` | `make_opaque_id` 以原始 `unit_id` 的 UTF-8 字节计算 SHA-256，并默认取前 12 个十六进制字符；空 ID 或超出 1–64 的 `length` 会抛出 `ValueError`。 |
| E-05 | `spikes/unit-indexing/opaque_alias.py:37-67,130-135` | `assign_opaque_ids` 输出保留原 `unit` 的 assignment 元组；索引构造拒绝重复派生标识；别名查询输出标识元组，未命中时输出空元组。 |
| E-06 | `spikes/unit-indexing/tests/test_opaque_alias.py:28-56` | 既有测试预期：在原始 `unit.id` 不变时，修改显示名、范围、别名或输入顺序不会改变固定长度下的派生标识。 |
| E-07 | `spikes/unit-indexing/tests/test_alias_edges.py:56-85` | 既有测试区分标识与别名：保留旧别名时，新旧名称都解析到同一标识；删除旧别名后旧名称不再命中，但标识不变。 |
| E-08 | `docs/research/minimal-unit-study.md:231-241,249-260` | 既有研究记录语义路径在改名后可能未解析或错指；稳定 ID 不会自动维护旧名称。稳定性完全依赖输入 `unit.id` 不变，拆分/合并、跨系统导入、ID 生成治理及更大命名空间碰撞未验证。 |
| E-09 | `docs/research/spike-05-integration-map/evidence-inventory.md:214-224` | 跨材料盘点明确指出现有不同标识没有共同的生成、持久化、拆分/合并或迁移规则；同名或同版本字符串不能证明同一身份。 |

### 输入输出契约（既有实验接口）

以下仅转写 `spikes/unit-indexing` 的可替换实验行为，作为 Spike-13 后续合成案例的可复用基线，不将其提升为跨 Spike 共同契约。

| 接口 | 输入 | 输出或拒绝行为 |
| --- | --- | --- |
| `MockUnit` | E-03 所列七个字段；`aliases` 与 `related_ids` 为元组 | 一个不可变合成 unit 快照。 |
| `make_opaque_id(unit_id, length=12)` | 非空 `unit_id: str`；`1 <= length <= 64` | `sha256(unit_id.encode("utf-8")).hexdigest()[:length]`；无效 ID 或长度抛出 `ValueError`。 |
| `assign_opaque_ids(units, id_length=12)` | 可迭代的 `MockUnit` 和固定 `id_length` | `OpaqueAliasAssignment(unit, identifier)` 元组；每个 assignment 保留对应输入 unit。 |
| `OpaqueAliasIndex(assignments)` | 派生标识不重复的 assignments | 以 `display_name` 和 `aliases` 建索引；重复派生标识抛出 `ValueError("duplicate opaque identifier")`。 |
| `OpaqueAliasIndex.query(alias)` | 别名字符串 | 匹配到的派生标识元组；未命中为 `()`。别名匹配使用 NFKC + `casefold()`，不代表跨语种翻译。 |

**本主题待检验的最小不变量：** 在固定 `id_length`、原始 `unit.id` 非空且保持不变的前提下，仅改变 `display_name`、`scope` 或 `aliases`，`assign_opaque_ids` 为该 unit 产生的 `identifier` 必须保持一致。别名是否继续解析是独立观察项，不能由标识相等自动推出。

### 限制

- L-01：派生标识稳定的前提是调用方持续提供同一个原始 `unit.id`；现有材料没有证明该原始 ID 的生成、持久化或跨系统稳定性。
- L-02：默认 12 个十六进制字符是既有实验参数，不是全局唯一性保证；索引能发现重复派生标识，但没有提供碰撞消解规则。
- L-03：`scope` 改变只能作为本基线的合成移动表示，不能据此推断真实源文件移动、目录冲突或引用修复行为已经覆盖。
- L-04：旧别名由输入显式保留或由调用方增删；标识不变不表示旧名称、语义路径或 `related_ids` 会自动迁移。
- L-05：本任务只阅读既有源码和测试断言，未新增原型、夹具或测试，也未把既有合成样本外推为真实项目结论。

## Unknown

### 未验证假设

- A-01：后续最小合成验收可有意固定原始 `unit.id = "search"`，只修改显示名、范围和别名，以隔离派生规则是否依赖这些字段。这是实验控制条件，不是对真实系统 ID 连续性的假设性背书。

### 未知项

- U-01：**两个具有不同原始 `unit.id` 的 unit 合并后，哪个 ID 应存续，非存续 ID 的引用与历史别名应如何解析或拒绝？** `docs/research/minimal-unit-study.md:257-260` 和 `docs/research/spike-05-integration-map/evidence-inventory.md:222-224` 都只把合并及迁移规则列为未验证项，现有仓库材料不足以判定存续者、冲突诊断或 tombstone 语义；本基线不预选答案。

## Acceptance

### 可判定合成验收例

此例定义后续原型的预期行为，使用纯本地合成值；它是待执行验收，不是本任务已经取得的测试通过结果。

**固定输入**

- 两快照共有：`scenario="test"`、`candidate_type="custom-type"`、`related_ids=()`、`id_length=12`。
- `before`：`id="search"`、`display_name="Search"`、`scope="inbox"`、`aliases=("search",)`。
- `after`：`id="search"`、`display_name="Lookup"`、`scope="archive"`、`aliases=("Search", "lookup")`。
- 对 `before` 和 `after` 分别调用 `assign_opaque_ids`，再用 `after` 的 assignment 构造 `OpaqueAliasIndex`。

**可判定预期**

1. 两个 assignment 的 `unit` 分别等于对应输入快照，且二者的 `identifier` 都精确等于 `"241932906782"`；该固定值由 `sha256(b"search")` 的前 12 个十六进制字符独立给出。
2. `before` 与 `after` 的派生标识相等，尽管显示名、范围和别名均发生变化。
3. 新索引中 `query("Search")`、`query("Lookup")` 和 `query("search")` 均精确返回 `("241932906782",)`，且 `find_collisions()` 返回 `()`。
4. 从索引删除旧别名 `"Search"` 后，`query("Search")` 必须返回 `()`，而 assignment 的 `identifier` 仍为 `"241932906782"`；该对照防止把“ID 稳定”误判为“旧别名自动永久有效”。

**后续本地复现入口**

任务 1.3 起按 OpenSpec 约定使用：

```bash
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

任务 1.1 不创建该测试目录或原型，因此此处没有虚构测试运行结果。

## 任务 1.6：稳定诊断合成观察

### Spike 局部诊断契约

`spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py` 定义 `StableIdDiagnostic(code, location, message)` 和 `StableIdInvariantError`。`run_stable_id_invariant` 在派生标识前拒绝已知无效 ID 输入，异常的 `diagnostics` 元组及逐行异常消息均按 `(location, code, message)` 字典序排序。

| 错误码 | 可定位字段 | 确定性消息 |
| --- | --- | --- |
| `STABLE_ID_EMPTY` | `snapshots.before.id` 或 `snapshots.after.id` | `unit id must be a non-empty string` |
| `STABLE_ID_MISMATCH` | `snapshots.after.id` | `expected snapshots.after.id to equal snapshots.before.id (<before>), got <after>`，其中合成字符串值使用 Python `repr` |

无效夹具的精确消息为 `expected snapshots.after.id to equal snapshots.before.id ('search'), got 'lookup'`。这些名称、字段路径和消息格式只用于本 Spike，可整体替换，不是 Specry 全局诊断规范。

### 观察结果

- `spikes/spike-13-unit-identity-migration/tests/test_稳定_id_不变量.py` 对无效夹具精确断言 `STABLE_ID_MISMATCH`、`snapshots.after.id`、完整消息和异常字符串。
- 同一测试文件以 `before.id=""`、`after.id="lookup"` 构造包含两个缺陷的本地合成输入，精确断言排序后的序列：先为 `snapshots.after.id` 的 `STABLE_ID_MISMATCH`，后为 `snapshots.before.id` 的 `STABLE_ID_EMPTY`。实现先遍历 `before`，因此该预期也排除了直接暴露检测顺序。
- 2026-12-03 在仓库根目录运行下列命令，实际结果为 `Ran 3 tests`、`OK`，有效例原有行为保持通过；未调用外部模型、付费 API 或公网服务。

```bash
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

### 限制

- 稳定诊断仅覆盖空字符串 ID 和两快照 ID 不一致；字段缺失、错误类型、schema 版本、重复派生 ID 和其他异常未被统一分类。
- 排序确定性只在这组小型合成输入上验证，不代表真实项目的诊断量、展示顺序或性能特征。
- 单个无效夹具仍只证明“本实验要求两快照 ID 相同”这一前置条件可诊断，不定义真实 ID 改变时的迁移或恢复策略。

### 未验证假设

- 点分路径、英文消息及 `(location, code, message)` 排序是否适合真实调用方尚未验证。
- 真实重命名、移动、合并和导入流程是否持续提供同一个非空原始 ID 尚未验证。
- 本任务没有请求或获得 Specry 生产错误码、诊断格式或身份模型决策；后续产品化必须独立评审。

## 任务 1.7：稳定 ID 边界合成观察

### 合成输入与预期

四个用例都在 `spikes/spike-13-unit-identity-migration/tests/test_稳定_id_不变量.py` 中读取命名的本地有效夹具 `稳定-id-不变量-valid.json`，再仅修改下表字段。所有值均为合成数据，测试直接断言精确结果，而不是只检查“未崩溃”。

| 边界 | 合成输入变化 | 可判定预期 |
| --- | --- | --- |
| 空字符串 | 两快照的 `id` 均为 `""` | 返回且仅返回两个 `STABLE_ID_EMPTY`：按稳定排序分别定位 `snapshots.after.id`、`snapshots.before.id`；相同空值不额外制造 `STABLE_ID_MISMATCH`。 |
| 派生长度上限 | `id_length=64` | 接受输入，两个标识都精确等于 `sha256(b"search")` 的完整 64 位十六进制值 `2419329067823cab5b4e5ac5dd18a6abf1f57f45e753f5fc934292f3085a3717`。 |
| 超过派生长度上限 | `id_length=65` | 在派生前以 `StableIdInvariantError` 拒绝，唯一诊断精确为 `STABLE_ID_LENGTH_OUT_OF_RANGE`、`id_length`、`id_length must be between 1 and 64`。 |
| Unicode 原始 ID | 两快照的 `id` 均为 `搜索🔎`，有效例原有显示名、范围和别名变化保持不变 | 接受输入，两个标识都精确等于 `sha256("搜索🔎".encode("utf-8"))` 的前 12 位 `ea6fd3021a98`。 |

`spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py` 在既有空 ID 与不一致检查之外，将 `id_length` 越界转换为上述 Spike 局部诊断，避免把底层 `ValueError("length must be between 1 and 64")` 当作本主题的精确定位契约。

### 观察结果

- 测试先行时，空字符串、`id_length=64` 和 Unicode 三项已经满足预期；`id_length=65` 一项如预期暴露出未分类的底层 `ValueError`。补充局部诊断后，该项转为精确断言 `StableIdInvariantError`。
- 2026-12-03 在仓库根目录运行 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，最终实际结果为 `Ran 7 tests`、`OK`，没有跳过或预期失败项。
- 原有有效例、无效例及诊断排序测试仍通过；新增四项测试名称分别明确包含 empty string、upper boundary 64、above upper boundary 和 Unicode，可在 `-v` 输出中逐项定位。
- 实验只使用仓库源码、标准库和本地合成值，未调用外部模型、付费 API 或公网服务。

### 限制

- 空值边界只覆盖空字符串，不覆盖 JSON `null`、缺失 ID、非字符串类型或完整 schema 校验。
- `id_length=64` 是既有可替换派生器的上限；接受完整 SHA-256 字符串不构成唯一性或无碰撞保证，`65` 的拒绝也不定义截断、扩容或迁移策略。
- Unicode 用例只观察原始 ID 经 UTF-8 编码后的确定性派生和两快照稳定性，不覆盖 NFC/NFD、大小写折叠、别名冲突、跨平台文件系统或任务 1.16 的组合安全场景。
- 这些小型合成例不验证真实项目中的 ID 生成、持久化、重命名、移动、合并、导入、引用修复或性能分布。

### 未验证假设

- 真实系统是否应采用 64 作为生产上限尚未验证；本任务只复用既有实验边界。
- 原始 Unicode ID 在派生前是否应归一化，以及不同 Unicode 表示是否应被视为同一身份，仍是独立产品决策，本任务不作选择。
- 新错误码、字段位置和英文消息是否适合真实调用方尚未验证；它们仅是本 Spike 的可替换诊断接口。
- 上述结果不构成对已批准 Specry 身份架构、生产 API 或迁移策略的证明。
