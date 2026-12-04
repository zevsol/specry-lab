# Topic 01：导入、迁移、引用更新与撤销

> 范围：仅覆盖任务 1.17 的 Specry Phase-0、可替换 Spike-13 实验。本文不是已批准的 Specry 架构、身份规范、生产 API 或撤销协议；所有输入均为本地合成数据。

## 实验契约与产物

- 合成夹具：`spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-end-to-end.json`。
- 重放器：`spikes/spike-13-unit-identity-migration/src/topic_01_end_to_end.py`。
- 单元测试：`spikes/spike-13-unit-identity-migration/tests/test_topic_01_end_to_end.py`。
- 夹具的 `expected.states` 依次记录初始态和六个操作后的完整目标 unit 与引用状态；重放器不读取这些预期来生成结果。

本实验使用一个合成源 unit `search`，初始为 `inbox/Search`。目标侧最初没有该 unit，但 `readme`、`roadmap` 两个合成引用已保存目标原始 ID `search` 和 alias `Search`，因此初始查询目标为空。这是为了在全量撤销后能分别检查“导入身份被移除”和“原引用字段被恢复”，不是对真实导入前置状态的假设。

| 序号 | 操作 | 局部预期 |
| --- | --- | --- |
| 0 | 初始状态 | 目标 unit 不存在；两个引用仍为 `Search`，目标列表为空。 |
| 1 | `import` | 从 `synthetic-source` 复制到 `spike-13-local`；目标原始 ID 为 `search`，派生标识为 `241932906782`；两个引用唯一解析到该标识。 |
| 2 | `migrate` | 显示名与范围变为 `Lookup`、`archive`；保留旧 alias `Search` 并加入 `Lookup`；原始 ID 与派生标识不变，引用字段尚未改写。 |
| 3 | `reference_update` | 两个引用的 alias 从 `Search` 改为 `Lookup`，仍分别唯一解析到同一标识。 |
| 4 | `undo`，撤销序号 3 | 引用恢复为 `Search`；unit 仍是迁移后的 `archive/Lookup`，新旧 alias 均保留。 |
| 5 | `undo`，撤销序号 2 | unit 恢复为导入后的 `inbox/Search`，只保留 `Search`；派生标识仍为 `241932906782`。 |
| 6 | `undo`，撤销序号 1 | 导入的 unit 被移除；两个引用及其空目标列表精确回到初始状态。 |

重放器对每个非 undo 操作在执行前保存独立的内存深拷贝。undo 只接受撤销最近一个尚未撤销的已应用序号，并恢复对应快照；引用解析复用既有实验的原始 ID 派生与 alias 归一化函数。

## 仓库观察

- `spikes/unit-indexing/opaque_alias.py:15-20` 的派生标识只依赖原始 unit ID；`normalize_alias` 在 `spikes/unit-indexing/opaque_alias.py:11-12` 使用 NFKC 和 `casefold()`。这些既有函数本身不维护引用或撤销日志。
- 任务 1.12 的 `spikes/spike-13-unit-identity-migration/src/topic_01_identity_continuity.py:32-68` 只重放既有 rename/move/import 序列，没有撤销；其中 import 只是幂等登记 alias。
- 本任务新增的 import 会在目标状态中实际创建合成 unit，migrate 同时改变显示名和 scope；这些行为属于新重放器，不能倒写为任务 1.11 或 1.12 已经具备的能力。

## 合成观察结果

以下是 2026-12-04 在当前本地环境实际执行的结果：

1. 专项命令发现并通过 5 项测试，输出为 `Ran 5 tests`、`OK`。操作种类与撤销顺序、七个状态快照、导入/迁移/引用更新时的唯一身份、逐层 undo 以及输入不变性均通过断言。
2. 第 4、5、6 步后的状态分别与第 2、1、0 步完整相等。特别是撤销迁移后派生标识仍为 `241932906782`，撤销导入后 `unit=null`，`readme` 与 `roadmap` 都恢复为 `unit_id="search"`、`alias="Search"`、`targets=[]`。
3. 对同一夹具独立重放两次的结果相等，输入夹具未被修改。
4. `python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-end-to-end.json` 成功解析夹具。
5. 指定完整命令 `python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v` 实际发现并通过 40 项测试，输出为 `Ran 40 tests in 0.158s`、`OK`，无失败、错误、跳过或预期失败；其中 35 项为既有基线测试，5 项为本任务新增测试。单次耗时只如实记录，不是性能目标。
6. 全程仅使用仓库文件、合成数据和 Python 标准库，未调用外部模型、付费 API 或公网服务。

## 限制

- 样本只有一个 unit、两个 alias 引用和六个操作，不能代表真实项目分布、引用图、操作频率、冲突、并发或失败恢复。
- 源与目标原始 ID 都固定为 `search`，只隔离验证目标侧状态变化；没有验证跨项目 ID 重建、映射、同 ID 冲突、重复导入或源端删除。
- undo 使用进程内完整状态深拷贝，只证明该合成序列可逆；没有实现持久化日志、增量补偿、事务、崩溃恢复、并发撤销或跨设备恢复。
- 初始 dangling references 是人为控制条件。引用只保存原始 ID 与显示名 alias，不覆盖 opaque-ID-only 引用、路径引用、外部不可改写引用或批量更新失败。
- migrate 固定保留旧 alias，reference update 固定改写两个已知引用；这些局部策略不构成 alias 生命周期或引用治理决策。
- 本任务不覆盖 merge/tombstone 冲突、NFC/NFD、大小写折叠组合或跨平台碰撞，也不证明截断 SHA-256 标识全局唯一。
- JSON 解析只证明夹具语法有效；行为证据仅来自上述本地单元测试。

## 未验证假设

- 假设真实导入和迁移能持续提供同一个原始 `unit.id`；其生成、持久化与跨项目稳定性尚未验证。
- 假设执行前快照足以表达需要恢复的身份、alias 和引用字段；真实系统是否允许或适合完整快照撤销尚未验证。
- 假设迁移时保留旧 alias、随后显式更新引用是可接受的局部顺序；真实产品是否要求原子更新、延迟更新或删除旧 alias 仍未决定。
- 假设逆序撤销适用于这个无并发、无外部副作用的序列；真实依赖关系、部分失败和后续操作对 undo 的影响尚未验证。
- 当前结果不支持把该重放器、字段结构、快照日志或撤销语义描述为已批准的 Specry 架构；任何产品化都需要独立评审。

## 复现命令

在仓库根目录运行，无需网络、凭据、外部模型或付费 API：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-end-to-end.json > /dev/null

python -m unittest discover \
  -s spikes/spike-13-unit-identity-migration/tests \
  -p test_topic_01_end_to_end.py -v

python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```
