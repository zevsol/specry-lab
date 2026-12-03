# Topic 01：alias/reference 更新与身份连续性

> 范围：仅覆盖任务 1.12 的 Specry Phase-0、可替换 Spike-13 实验。本文不是已批准的 Specry 架构、身份规范、生产 API 或迁移策略；所有输入均为本地合成数据。

## 实验契约与产物

- 固定输入：`spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json`，即任务 1.11 的 12 步 `rename/move/import` 序列。
- 重放器：`spikes/spike-13-unit-identity-migration/src/topic_01_identity_continuity.py`。
- 专项测试：`spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py`。
- 重放器复用 `spikes/unit-indexing/opaque_alias.py` 的派生标识与别名索引，不新建全局抽象。
- 测试添加两个合成引用 `readme` 和 `roadmap`，初始都指向显示名 `Search`。每次重命名后，两者的引用别名都更新为新显示名，并记录独立的解析结果元组。

本实验采用以下 Spike 局部规则，只用于形成可判定验收：

1. 原始 `unit.id="search"` 保持不变，派生标识应始终为 `241932906782`。
2. 重命名保留旧 alias、加入新 alias；引用显示名从 `from_display_name` 更新为 `to_display_name`。保留旧 alias 与更新 reference 是两个同时执行的局部策略，不由稳定 ID 自动推出。
3. 移动只更新合成 `scope`，不改变 alias 或 reference；导入步骤只重复登记当前目标显示名，不创建第二个 assignment，也不模拟真实跨项目导入。
4. 每步记录所有已登记 alias 的查询结果及每个 reference 的查询结果。唯一目标的判定是结果精确等于单元组 `("241932906782",)`，而不只是“非空”或“能找到”。

## 仓库观察

- `spikes/unit-indexing/opaque_alias.py` 的派生标识只依赖原始 ID；`OpaqueAliasIndex` 独立维护 alias 查询。稳定标识本身不会自动更新 alias 或 reference。
- 既有 `spikes/unit-indexing/tests/test_alias_edges.py` 分别覆盖“保留旧别名后新旧名称命中同一 ID”和“删除旧别名后旧名称不再命中”，说明旧别名是否保留是独立策略。
- 任务 1.11 的固定夹具只描述 rename/move/import，没有执行引用迁移；本任务新增的连续性结果来自下述局部重放器，不能倒写为既有生成器已经具备的能力。

## 合成观察结果

以下是 2026-12-03 在当前本地环境实际运行测试得到的结果：

1. 序列第 1、4、7、10 步的四次重命名依次采用 `Locate`、`Finder`、`Lookup`、`Search`。每次更新后，`readme` 与 `roadmap` 都指向当前显示名，且每个引用都精确解析到唯一标识 `241932906782`。
2. 第一次 `Search → Locate` 后，`Search` 和 `Locate` 都分别只解析到该标识，两个引用的显示名均更新为 `Locate`。
3. 第 10 步 `Lookup → Search` 改回初始名称时，alias 列表精确为 `Search`、`Locate`、`Finder`、`Lookup`；重复登记 `Search` 没有增加重复目标，`Search` 的解析结果仍为单元组。
4. 四个 move 与四个 import 步骤中，派生标识、已登记 alias 的查询结果和两个 reference 的查询结果均保持上述唯一目标。
5. 对同一夹具独立重放两次的结果相等，输入夹具未被重放器修改。
6. 在仓库根目录运行指定命令 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际发现并通过 23 项测试，结果为 `Ran 23 tests`、`OK`，无跳过或预期失败；其中 18 项为既有测试，5 项为本任务新增测试。

## 复现命令

在仓库根目录运行，无需网络、凭据、外部模型或付费 API：

```bash
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

若只需定位本任务测试，可运行：

```bash
python -m unittest discover \
  -s spikes/spike-13-unit-identity-migration/tests \
  -p test_topic_01_identity_continuity.py -v
```

## 限制

- “唯一”只指当前单 unit、局部 alias 索引中的查询结果元组长度为 1，不证明 SHA-256 截断标识的全局唯一性，也不覆盖多 unit 同名、alias 冲突或派生 ID 碰撞。
- 样本只有一个原始 ID、12 个操作和两个合成引用，不能代表真实项目分布、引用图规模、并发更新或失败恢复。
- 保留全部历史 alias 并在 rename 时立即更新 reference 是本实验人为选择的策略；未比较删除旧 alias、延迟更新、批量更新或事务回滚。
- move 仅改变合成 `scope`，reference 只保存显示名 alias；没有验证文件路径、语义路径或包含 scope 的引用。
- import 只做当前显示名的幂等 alias 登记，没有执行持久化、跨项目 ID 重建、来源冲突检测、重复导入治理或合并。
- 本任务不覆盖 merge collision、tombstone restore、历史 alias 冲突、undo、NFC/NFD 或大小写折叠组合边界；这些边界不能由当前 ASCII 单 unit 用例推定。
- 测试确定性只针对当前本地 Python 环境和固定合成输入，不构成跨平台或真实系统兼容性证明。

## 未验证假设

- 假设真实 rename/move/import 流程能持续提供同一个原始 `unit.id`；其生成、持久化和跨系统稳定性尚未验证。
- 假设 reference 可以从旧显示名确定性地重写为新显示名；真实引用可能使用路径、opaque ID、多个名称片段或外部存储，其更新方式尚未验证。
- 旧 alias 应保留多久、是否允许改回历史名称、更新 alias 与 reference 是否必须原子化，仍是独立产品与技术决策。
- 当前结果不支持把本重放器、局部字段或解析规则描述为已批准的 Specry 架构；任何产品化都需要另行评审。

## 探索性结论边界

在这组受控合成输入和上述局部策略下，重命名后的 alias 与已更新 reference 都能继续解析到同一个且仅一个目标，稳定标识在 12 步内未变化。该结论只回答任务 1.12 的合成验收，不证明真实迁移、冲突治理或生产身份模型已经成立。
