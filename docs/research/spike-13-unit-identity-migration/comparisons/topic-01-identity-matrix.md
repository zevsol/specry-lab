# Topic 01：ID、路径与 alias 策略比较矩阵

> 范围：仅覆盖任务 1.14 的 Specry Phase-0、可替换 Spike-13 探索。本文不是已批准的 Specry 架构、统一身份规范、生产 API 或迁移决策；所有输入均为本地合成数据。比较结论是受控用例中的分析，不是策略排名。

## 1. 比较契约与口径

本文把“身份是否连续”“引用是否仍指向原 unit”“查询是否唯一”分开观察，避免用其中一项替代另一项。

| 策略 | 本比较中的局部定义 | 明确不包含的能力 |
| --- | --- | --- |
| **ID** | `spikes/unit-indexing/opaque_alias.py:15-20,37-48` 从原始 `unit.id` 的 UTF-8 字节派生 SHA-256 标识，默认保留前 12 个十六进制字符。稳定性以原始 `unit.id` 持续不变为前提。 | 不自动生成、持久化或跨项目映射原始 ID；不自动维护 alias 或 reference；不证明 12 位截断标识全局唯一。 |
| **路径** | `spikes/unit-indexing/semantic_path.py:54-70` 以 `{scope}/{display_name}` 形成语义路径；`compare_semantic_assignments` 比较改名前后的路径及未解析旧引用。 | 不是文件系统路径原型；不覆盖转义、真实文件移动、目录冲突、持久化或跨平台路径语义。 |
| **alias** | `spikes/unit-indexing/opaque_alias.py:51-135` 以 NFKC + `casefold()` 归一化显示名和显式 alias，查询返回派生 ID 元组；旧 alias 的保留、删除及冲突治理由调用方决定。 | 不因 ID 稳定而自动保留旧名称；不保证查询唯一；不自动更新 reference；不定义 alias 的永久所有权。 |

任务 1.12 的 `spikes/spike-13-unit-identity-migration/src/topic_01_identity_continuity.py:32-68` 实际让 `readme`、`roadmap` 保存**显示名 alias**，并非 opaque ID。因此，下文关于“以 ID 作为引用键可避免名称变化引起的引用改写”的内容只是结构比较，不是已运行的 ID-reference 实验。

## 2. 合成用例账本

下表区分**本次重放的合成观察**、**仓库既有合成观察**和**规则代入推演**。除特别注明外，观察均在 2026-12-03 由第 5 节命令重新执行。

| 用例 | 证据性质 | 固定合成输入 | 结果及可支持的比较 | 来源 |
| --- | --- | --- | --- | --- |
| **S1：12 步连续性序列** | 本次重放的合成观察 | 原始 ID 固定为 `search`；初始为 `inbox/Search`；依次执行 4 个 rename、4 个 move、4 个 import。首个 rename 为 `Search → Locate`，随后 move 为 `inbox → archive`。 | 派生 ID 始终为 `241932906782`。首个 rename 后 `Search`、`Locate` 均只解析到该 ID，`readme` 与 `roadmap` 均被更新为 `Locate` 且各自只命中该 ID。move/import 步骤中 ID、已登记 alias 和 reference 的目标保持唯一。import 仅重复登记当前显示名，不是真实导入。 | `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json`；`spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py:32-105` |
| **S2：同一次 rename 的三策略对照** | 本次重放的合成观察 | 同一 unit 从 `id="search", scope="inbox", display_name="Search"` 改为 `display_name="Lookup", aliases=("Search",)`。 | opaque ID 不变；保留旧 alias 时 `Search`、`Lookup` 都解析到同一 ID；语义路径从 `inbox/Search` 变为 `inbox/Lookup`，旧路径进入 `unresolved_references`。这是三种策略最直接的同输入对照。 | `spikes/unit-indexing/tests/test_alias_edges.py:56-74` |
| **S3：同名与 scope 消歧** | 本次重放的合成观察 | `first`、`second` 都是 `inbox/Search`，`third` 是 `archive/Search`。 | 路径依次为 `inbox/Search`、`inbox/Search`、`archive/Search`；归一化碰撞只包含 `first`、`second`。scope 可区分跨范围同名，但不能消除同 scope 同名冲突。 | `spikes/unit-indexing/tests/test_semantic_edges.py:28-56` |
| **S4：删除旧 alias** | 本次重放的合成观察 | 原 unit 仍使用原始 ID `search`；删除 `Search` 并加入 `Lookup`。另一个固定快照例在同时改变显示名、scope 和 alias 后删除 `Search`。 | `Search` 查询变为空，`Lookup` 可命中，assignment 的派生 ID 仍为 `241932906782`。可见“释放旧名称占用”和“保持身份不变”可以同时发生，但旧 alias 引用不再解析。 | `spikes/unit-indexing/tests/test_alias_edges.py:76-85`；`spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json:31-53` |
| **S5：归一化 alias 歧义** | 本次重放的合成观察 | `first` 持有 `Ｓｅａｒｃｈ`，`second` 持有 `search`，二者原始 ID 不同。 | 查询 `SEARCH` 返回两个不同 ID，碰撞项同时列出 `first`、`second`；移除 `second` 的 `SEARCH` 后只剩 `first`。归一化便于匹配，但可能把不同原始写法放进同一查询命名空间。 | `spikes/unit-indexing/tests/test_alias_edges.py:28-54` |
| **S6：历史 alias 所有权** | 本次重放的合成观察 | `original` 当前名 `Locate` 并保留历史 alias `Search`；独立 `claimant` 当前名 `Finder`，尝试登记 `Search`。同 owner 对照由 `original` 再登记自己的 `Search`。 | 跨 owner 登记以 `HISTORICAL_ALIAS_COLLISION@units.claimant.claimed_alias` 整体拒绝，`Search` 仍只指向 `original`；同 owner 登记返回 `unchanged`，不复制 alias 或查询目标。 | `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-identity-conflicts.json:213-313`；`spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py:177-195` |
| **S7：merge alias 冲突** | 本次重放的合成观察 | `survivor` 为 `Alpha/Archive`，`retiring` 为 `Beta/Legacy`，独立 `independent` 为 `Gamma/Legacy`；把 `retiring` 合并到 `survivor`。 | 返回 `MERGE_ALIAS_COLLISION@units.retiring.aliases.Legacy`；不创建 tombstone、不转移 alias，`Legacy` 仍解析到 `independent` 与 `retiring`。该例证明局部预检能阻止这次部分合并，不证明无冲突 merge 的存续 ID 策略。 | 同上夹具的 `merge-collision`；`spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py:132-146` |
| **S8：restore 冲突与干净对照** | 本次重放的合成观察 | 两个独立案例都恢复原始 ID 为 `retiring`、alias 为 `Beta/Legacy/OldBeta` 的 tombstone。冲突例中活跃 `survivor` 已占用 `Legacy`；干净例未占用这些 alias。 | 冲突例返回 `TOMBSTONE_RESTORE_ALIAS_COLLISION`，整个 restore 被拒绝，连未冲突的 `Beta`、`OldBeta` 也无查询目标；干净例重新派生同一 ID，并恢复三个 alias 的唯一解析。 | 同上夹具的两个 restore 案例；`spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py:148-175` |
| **S9：改回初始名称** | 本次重放的合成观察 | S1 第 10 步执行 `Lookup → Search`，而 `Search` 已是该 unit 的历史 alias。 | alias 列表精确为 `Search/Locate/Finder/Lookup`；重复登记 `Search` 没有增加第二个目标，两个 reference 均更新为 `Search` 并唯一解析。四次 rename 后仍需保存四个名称，样本展示了兼容性与历史元数据并存。 | `spikes/spike-13-unit-identity-migration/tests/test_topic_01_identity_continuity.py:67-80` |
| **S10：旧路径错指** | **仓库既有合成观察，本任务未重放** | `personal-0001` 从 `contracts/public/状態遷移` 改名，另一个 `personal-0003` 仍占用该旧路径。 | 旧路径未解析数为 0，但旧引用会到 `personal-0003` 而非原 unit。可见“旧字符串存在”不等于“引用仍正确”，迁移检查还需核对目标身份。 | `docs/research/minimal-unit-study.md:231-241` |
| **S11：纯 move 的路径代入** | **规则代入推演，不是新增运行观察** | 取 S1 第 2 步：显示名保持 `Locate`，scope 从 `inbox` 改为 `archive`；套用路径策略公开的 `{scope}/{display_name}` 规则。 | 路径必为 `inbox/Locate → archive/Locate`，而 S1 实际观察到 ID 和 alias 查询不变。S1 没有调用 `SemanticPathImpact`，所以这里只证明按该纯函数规则推导出的字符串变化，不声称路径迁移已执行。 | S1 夹具第 2 步；`spikes/unit-indexing/semantic_path.py:62-69` |

## 3. 取舍矩阵

“收益”和“代价”都是对上述局部规则及用例的比较解释，不是额外测试观察。每一行都给出至少一个可定位合成用例；没有用例支持的性能、规模化或真实项目优劣不作结论。

| 编号 | 策略与决策点 | 用例内收益 | 代价或失败边界 | 合成支持 |
| --- | --- | --- | --- | --- |
| **T01** | **ID：rename/move 时的连续身份** | 显示名与 scope 不进入派生输入，因此 S1 的 12 步内 ID 保持不变。 | 稳定性完全依赖调用方持续提供原始 `unit.id="search"`；ID 不变不保证旧名称仍可查。S4 中 ID 同样不变，但删除旧 alias 后 `Search` 已为空。 | S1、S4 |
| **T02** | **ID：不透明键与位置/名称解耦** | S2 中名称和路径均变而 ID 不变；若未来引用直接保存该 ID，结构上无需因名称或 scope 字符串变化而改写引用键。 | ID 字符串本身不暴露 `inbox` 或 `Lookup`，仍需 alias、路径或其他元数据完成人类可读的查询与定位。本任务没有运行 ID-reference 对照，不能宣称已验证“零引用迁移”。 | S1、S2、S11 |
| **T03** | **ID：merge 时的身份选择** | 每个输入 unit 可以独立携带派生 ID，合并预检无需把显示名当作唯一身份。 | ID 本身没有决定哪个 ID 存续、旧 ID 如何 tombstone、reference 如何转移；S7 仍需显式 `survivor_unit_id`、`retiring_unit_id`，并因 alias 冲突拒绝操作。 | S7 |
| **T04** | **ID：tombstone restore 后的连续性** | S8 干净例能从保存的原始 `retiring` 重新派生同一 ID，不必另造身份。 | 前提是 tombstone 保留原始 ID 和完整 alias 快照；冲突例还表明仅有 ID 不足以恢复解析关系，局部策略会整体拒绝恢复。 | S8 |
| **T05** | **路径：可读名称与 rename 连续性** | `inbox/Lookup` 直接展示 scope 和当前显示名，路径变化可由输入直接解释。 | S2 中同一次 rename 令旧路径 `inbox/Search` 孤立；若路径同时充当引用键，就必须另做引用改写、重定向或旧路径映射，不能从路径可读性推出连续性。 | S2 |
| **T06** | **路径：move 是否改变身份/引用键** | scope 能表达 unit 所在位置；S11 的移动结果 `archive/Locate` 可直接读出目标位置。 | 纯 move 也改变路径键，而同一 S1 步骤中 ID 与 alias 查询不变。选择路径作为身份键会把位置变化纳入身份连续性成本；选择它只做定位信息则是另一种职责划分，本任务未实现后者。 | S1、S11 |
| **T07** | **路径：scope 消歧与同范围冲突** | S3 中 `archive/Search` 与 `inbox/Search` 可区分，scope 提供了名称之外的上下文。 | `first`、`second` 仍共享完全相同的 `inbox/Search`，并形成归一化碰撞；路径不是天然全局唯一键，还需拒绝、命名空间或消歧规则。 | S3 |
| **T08** | **路径：迁移校验只检查旧路径是否存在** | 在 S2，旧路径确实无人占用，存在性检查能把 `inbox/Search` 列为未解析，从而发现这类明显断链。 | S10 中旧路径仍由 `personal-0003` 占用，同类检查得到未解析数 0，却漏掉旧引用错指；迁移校验还必须比对预期目标身份。 | S2、S10 |
| **T09** | **alias：保留历史名称与后续复用** | S2 的旧 `Search` 和新 `Lookup` 都能命中同一 ID；S9 改回 `Search` 时同 owner 重复登记幂等，不产生第二个目标。 | 历史名称继续占用查询命名空间：S6 中独立 `claimant` 不能取得 `Search`；S9 四次 rename 后保留四个名称。保留多久、何时释放或转让仍未决定。 | S2、S6、S9 |
| **T10** | **alias：删除历史名称** | S4 可撤销旧 `Search` 的占用，同时保持派生 ID 不变，为显式生命周期治理提供局部手段。 | 旧 alias 查询立即变为空；仍保存 `Search` 的外部引用不会仅凭稳定 ID 自动修复。本用例没有验证把该名称转给另一个 unit 后的端到端结果。 | S4 |
| **T11** | **alias：归一化匹配与歧义** | S5 中不同大小写和兼容写法可进入统一查询路径，调用方不必逐一枚举这些字符串变体。 | 同一归一化词可返回多个 ID；`SEARCH` 的二目标结果不能被称为唯一引用。归一化提高匹配覆盖的同时也要求显式碰撞呈现或消解。 | S5 |
| **T12** | **alias：保留旧词与主动更新 reference** | S1 同时保留旧 alias 并把 `readme`、`roadmap` 更新为当前名，因此旧名称可查、引用也指向当前显示名且结果唯一。 | 两件事需要分别执行：S2 只证明 alias 查询可保留，S1 的 reference 更新来自额外遍历。稳定 ID 或保留 alias 都不会自动发现并重写外部引用；本任务也没有比较批量、延迟或不可重写引用的方案。 | S1、S2 |
| **T13** | **alias：merge 冲突时整体拒绝** | S7 中预检阻止了 alias 的部分转移，保留诊断位置，既有 `Legacy` 目标集合也未被静默改写。 | 代价是本次 merge 不可用，且拒绝本身没有决定后续应由改名、显式转让还是人工处理来解除冲突；该例不覆盖无冲突 merge。 | S7 |
| **T14** | **alias：restore 的全量恢复与冲突拒绝** | S8 干净例一次恢复全部历史 alias；冲突例不产生部分恢复状态，诊断可定位到 `Legacy`。 | 全有或全无的局部策略意味着一个 `Legacy` 冲突也阻止可用的 `Beta`、`OldBeta` 恢复；这提高了一致性但降低该操作的可用性，且未验证真实事务或并发隔离。 | S8 |

## 4. 探索性比较结论

- **S2 不支持三选一的架构结论。** 在同一 rename 中，ID 保持身份、路径暴露旧引用断链、保留 alias 维持旧名称查询，三者回答的是不同问题。可以把它们组合使用，但本任务没有实现或验证某种组合已成为 Specry 架构。
- **稳定 ID 不是引用治理的替代品。** S4 显示 ID 稳定与旧 alias 失效可以并存；S7、S8 又显示 merge/restore 需要独立的冲突和生命周期规则。
- **路径可读性以可变性为代价。** S2、S11 分别覆盖 rename 与纯 move；S3、S10 进一步表明“路径唯一”和“旧路径仍可解析”都不等于“引用指向正确”。
- **alias 的兼容性与命名空间占用相伴。** S2、S9 支持旧名称连续性；实际占用代价由 S6 的跨 owner 拒绝和 S9 的四名称快照体现。S5 则说明即使保留历史名称，也必须单独处理多目标查询。

以上结论仅适用于列出的合成输入和 Spike 局部规则，不构成生产选型、事务语义或迁移协议。

## 5. 本地复现与实际结果

本任务只新增本文，没有新增原型或测试。以下命令重放既有合成证据，均在仓库根目录执行，无需网络、凭据、外部模型或付费 API：

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover \
  -s spikes/spike-13-unit-identity-migration/tests -v

PYTHONDONTWRITEBYTECODE=1 python -m unittest discover \
  -s spikes/unit-indexing/tests -p 'test_alias_edges.py' -v

PYTHONDONTWRITEBYTECODE=1 python -m unittest discover \
  -s spikes/unit-indexing/tests -p 'test_semantic_edges.py' -v
```

2026-12-03 的实际结果：

1. Spike-13 全套测试：`Ran 30 tests in 0.149s`、`OK`；覆盖 S1、S4 的当前 Spike 部分以及 S6–S9。
2. `test_alias_edges.py`：`Ran 4 tests in 0.001s`、`OK`；覆盖 S2、S4、S5。
3. `test_semantic_edges.py`：`Ran 3 tests in 0.000s`、`OK`；覆盖 S2 的语义路径断言和 S3。
4. S10 仅引用仓库既有合成观察，本次未重放；S11 是按公开规则对 S1 的代入推演，不属于上述测试新增结果。
5. 单次耗时只用于如实记录命令输出，不是性能比较或性能目标。

## 6. 限制

- 样本是少量手工构造 unit 和固定 12 步序列，不能代表真实项目分布、查询频率、引用图规模、并发更新或失败恢复；本任务没有执行规模阶梯。
- S1 的 import 只在同一原始 ID 下重复登记当前显示名，没有模拟真实跨项目导入、来源 ID 重建、同 ID 冲突、持久化或重复导入治理，因此不能据此比较真实导入策略。
- S11 只是确定性字符串代入；现有 Spike-13 重放器没有执行语义路径迁移。S10 是历史研究中的合成结果，本次没有重跑其原始生成器。
- 路径仅指 `{scope}/{display_name}` 语义路径，不是操作系统文件路径。分隔符转义、绝对路径、符号链接、文件系统大小写规则和真实目录移动均未验证。
- 任务 1.12 的 reference 保存 alias，不是 opaque ID。本文没有测量 ID 引用、路径引用和 alias 引用在同一迁移器中的端到端 A/B 结果。
- S7 的 merge 在操作前已存在 `Legacy` 多目标状态，只验证冲突预检不静默转移；没有验证无冲突 merge、存续 ID 选择或合并后的引用修复。
- S8 的 tombstone 是进程内合成快照；整体拒绝不等于已证明生产原子事务，未覆盖崩溃恢复、并发占用或跨设备恢复。
- S5 只覆盖既有 NFKC + `casefold()` 示例，不替代任务 1.16 的 Unicode、NFC/NFD 和平台组合安全测试。
- 本任务没有覆盖 undo、端到端导入/迁移/引用更新，也没有测量耗时、内存、吞吐或用户可用性，不能从这些用例推导性能或易用性排名。

## 7. 未验证假设与未决问题

- 假设真实 rename/move/import 能持续提供同一个原始 `unit.id`；其生成、持久化、跨项目来源映射和碰撞治理尚未验证。
- “直接保存 opaque ID 的引用可少受名称和位置变化影响”是结构假设，仍需任务 1.17 一类的端到端 sequence 验证引用写入、解析、迁移和 undo；本文不把它写成已观察结果。
- 真实调用方更看重不透明 ID 的连续性、路径的可读性还是 alias 的旧名称兼容性，没有用户研究或产品决策支持。
- alias 应保留多久、是否允许过期/释放/转让、是否按 scope 隔离，以及 merge/restore 冲突应拒绝、改名还是显式转让，仍未决定。
- 旧路径已经指向其他 unit 时应该重定向、拒绝还是要求调用方确认目标 ID，仍需独立设计；S10 只证明“非空解析”不足以判对。
- 是否把 ID、路径和 alias 组合为长期 Specry 身份模型，以及各自承担身份、定位或查询中的哪项职责，必须经过独立产品与技术评审；本比较不预选答案。
