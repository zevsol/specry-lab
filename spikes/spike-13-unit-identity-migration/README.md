# Spike 13：Unit 身份与迁移

本目录是可替换的 Phase-0 研究原型区，不是已批准的 Specry 架构、统一身份规范或生产 API。当前只记录任务 1.2 的本地有效合成夹具；`expected` 是后续测试的待验证预期，不表示原型行为已经通过验证。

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

## 观察结果

- 既有 `spikes/unit-indexing/opaque_alias.py` 仅根据原始 `unit.id` 和 `id_length` 派生标识，并根据展示名称及显式别名建立可修改索引。
- 本夹具中的标识值和查询结果来自上述源码及任务 1.1 的验收定义；它们在本任务中是待执行预期，不是新增原型的测试观察。

## 限制

- 本例只有一个 unit、两个快照，不覆盖真实项目分布、ID 生成与持久化、跨项目导入、合并、拆分或引用自动迁移。
- 12 个十六进制字符只是既有实验参数，不构成全局唯一性或无碰撞保证。
- JSON 语法验收不能证明任何 `expected` 行为；行为验证属于后续测试与实现任务。

## 未验证假设

- 真实重命名或移动流程能否持续提供同一个原始 `unit.id` 尚未验证；本例固定该字段只是实验控制条件。
- 后续原型能否按本文件约定读取快照并满足全部 `expected` 尚未验证，不能据此认定 Specry 已采用该身份模型。
