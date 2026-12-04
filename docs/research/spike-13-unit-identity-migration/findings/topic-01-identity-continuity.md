# Topic 01：alias/reference 更新与身份连续性

> 范围：仅覆盖任务 1.12 与 1.13 的 Specry Phase-0、可替换 Spike-13 实验。本文不是已批准的 Specry 架构、身份规范、生产 API 或迁移策略；所有输入均为本地合成数据。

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

### 任务 1.13：局部冲突设计表

OpenSpec 的 `design.md` 只规定确定性合成实验和可诊断失败，没有给出 merge collision、tombstone restore 或历史 alias 冲突的具体结果表。为不修改 OpenSpec 产物，下表是本任务新增的可替换实验契约；机器可读输入与预期位于 `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-identity-conflicts.json`，不构成已批准的产品决策。

| `case_id` | 合成操作与冲突条件 | 局部设计预期 |
| --- | --- | --- |
| `merge-collision` | 将 `retiring` 合并到 `survivor`；`retiring` 的历史 alias `Legacy` 同时仍解析到独立活跃 unit `independent`。 | 返回 `MERGE_ALIAS_COLLISION`；不创建 tombstone、不转移任何 alias，`Legacy` 的既有目标集合保持为 `independent` 与 `retiring`。 |
| `tombstone-restore-collision` | 恢复 `retiring`；其 `Legacy` 已由活跃 `survivor` 持有，而 `OldBeta` 当前可用。 | 返回 `TOMBSTONE_RESTORE_ALIAS_COLLISION`；整个 restore 拒绝，`retiring` 保持 tombstone，可用的 `OldBeta` 也不得部分恢复。 |
| `tombstone-restore-clean` | 恢复别名均未被活跃 unit 占用的 `retiring`。 | 恢复原始派生标识；`Beta`、`Legacy`、`OldBeta` 均只解析到 `retiring`，`survivor` 的 `Retained` 不变。 |
| `historical-alias-collision` | `original` 当前名为 `Locate`，保留历史 alias `Search`；`claimant` 尝试登记 `Search`。 | 返回 `HISTORICAL_ALIAS_COLLISION`；`Search` 仍只归 `original`，`claimant` 的 alias 列表不变。 |
| `historical-alias-same-owner` | `original` 再次登记自己保留的 `Search`。 | 幂等返回 `unchanged`，不新增诊断、不复制 alias 或查询目标。 |

冲突结果中的 `active_aliases` 保留登记顺序，unit ID、诊断和碰撞项按稳定顺序输出。拒绝语义只适用于这些独立合成案例；本实验没有实现真实合并、持久化 tombstone、事务或并发控制。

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
6. 任务 1.12 完成时，在仓库根目录运行指定命令 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际发现并通过 23 项测试，结果为 `Ran 23 tests`、`OK`，无跳过或预期失败；其中 18 项为当时既有测试，5 项为该任务新增测试。这是 1.12 完成时点的历史计数，1.13 的最新结果见下节。

## 任务 1.13：合成观察结果

以下是 2026-12-03 在当前本地环境实际运行原型与测试得到的观察，不是产品架构结论：

1. `merge-collision` 精确返回一条 `MERGE_ALIAS_COLLISION`，位置为 `units.retiring.aliases.Legacy`。`retiring` 仍为活跃 unit，没有新增 tombstone，`survivor` 的 alias 未变化，`Legacy` 仍解析到 `independent` 与 `retiring`。
2. `tombstone-restore-collision` 精确返回一条 `TOMBSTONE_RESTORE_ALIAS_COLLISION`，位置为 `tombstones.retiring.aliases.Legacy`。`retiring` 保持 tombstone；冲突的 `Legacy` 仍只指向 `survivor`，未占用的 `OldBeta` 和当前名 `Beta` 也都没有恢复目标。
3. `tombstone-restore-clean` 没有诊断，`retiring` 回到活跃集合；其标识等于独立计算的 `sha256(b"retiring")` 前 12 个十六进制字符。`Beta`、`Legacy`、`OldBeta` 的原始 ID 与派生 ID 查询均只返回该恢复 unit，`Retained` 仍只指向 `survivor`。
4. `historical-alias-collision` 精确返回一条 `HISTORICAL_ALIAS_COLLISION`，位置为 `units.claimant.claimed_alias`；`Search` 仍只指向 `original`，`claimant` 仍只有当前名 `Finder`。同 owner 对照例返回 `unchanged`，没有新增诊断、重复 alias 或第二个查询目标。
5. 五个 `case_id` 的顺序及每个案例中设计表列出的 `outcome`、诊断、活跃与 tombstone 集合、alias 列表、查询和碰撞结果均与 `topic-01-identity-conflicts.json` 的 `expected` 精确相等。独立重放两次的结果相同，输入夹具未被修改。
6. 专项命令实际得到 `Ran 12 tests`、`OK`，其中原有 5 项和新增 7 项全部通过。完整命令 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v` 实际得到 `Ran 30 tests in 0.144s`、`OK`，无失败、错误、跳过或预期失败。本次 shell 先设置 `PYTHONDONTWRITEBYTECODE=1`，以避免在允许目录外新增字节码；测试模块与 discovery 参数未改变。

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
- import 在 1.12 中只做当前显示名的幂等 alias 登记，没有执行持久化、跨项目 ID 重建、来源冲突检测、重复导入治理或合并。
- 1.12 的单 unit 序列本身不覆盖冲突；1.13 新增的五个独立案例只覆盖本设计表列出的 merge collision、tombstone restore 和历史 alias 冲突，不覆盖 undo、NFC/NFD 或大小写折叠组合边界。
- merge 冲突例在操作前已存在 `Legacy` 的多目标状态，用来验证合并预检不会静默转移或部分消解冲突；它没有验证无冲突 merge 的存续 ID 选择、引用迁移或冲突由合并首次引入的场景。
- tombstone 是同一进程中的合成快照，restore 只重建局部 alias 索引；没有验证持久化、崩溃恢复、并发占用、跨设备恢复或真实事务隔离。顺序预检加内存修改不能被描述为生产原子事务。
- 历史 alias 所有权只来自当前局部索引，不包含时间、来源项目、命名空间或显式转让记录；merge/restore 后的外部 reference 修复也未验证。
- 测试确定性只针对当前本地 Python 环境和固定合成输入，不构成跨平台或真实系统兼容性证明。

## 未验证假设

- 假设真实 rename/move/import 流程能持续提供同一个原始 `unit.id`；其生成、持久化和跨系统稳定性尚未验证。
- 假设 reference 可以从旧显示名确定性地重写为新显示名；真实引用可能使用路径、opaque ID、多个名称片段或外部存储，其更新方式尚未验证。
- 旧 alias 应保留多久、是否允许改回历史名称、更新 alias 与 reference 是否必须原子化，仍是独立产品与技术决策。
- 当前结果不支持把本重放器、局部字段或解析规则描述为已批准的 Specry 架构；任何产品化都需要另行评审。
- 1.13 假设恢复时仍能取得 tombstone 的原始 `unit.id` 和完整 alias 快照，因此可重新派生同一标识；真实 tombstone 是否保存这些字段及其完整性尚未验证。
- 假设检测到冲突时整体拒绝且不产生部分修改是合适的局部策略；真实产品可能选择显式转让、重命名、命名空间隔离或带补偿的恢复流程，本实验没有比较这些方案。
- 假设保留历史 alias 的 unit 对后续跨 unit 登记拥有优先权；alias 是否可过期、释放、转让或在不同 scope 重用仍未决定。
- tombstone restore 与 merge 撤销是否应是同一操作、恢复前是否必须先从 survivor 释放 alias，仍是未决设计问题。

## 探索性结论边界

在这组受控合成输入和上述局部策略下，重命名后的 alias 与已更新 reference 都能继续解析到同一个且仅一个目标，稳定标识在 12 步内未变化。该结论只回答任务 1.12 的合成验收，不证明真实迁移、冲突治理或生产身份模型已经成立。

任务 1.13 的五个独立案例进一步表明，本局部原型能够按设计表拒绝三类冲突、阻止部分状态变更，并在无冲突 restore 与同 owner 对照中保持确定性结果。该观察不外推为真实 merge/restore 语义、并发安全性或已批准的 Specry 架构。
