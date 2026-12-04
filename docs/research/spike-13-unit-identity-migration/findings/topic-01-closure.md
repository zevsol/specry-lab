# Topic 01：身份稳定性证据与迁移限制闭环

> 范围：Specry Phase-0、可替换的 Spike-13 研究总结，覆盖任务 1.1–1.17 并为任务 1.18 收尾。本文不是已批准的 Specry 架构、统一身份规范、生产 API 或迁移协议；所有新增实验输入均为本地合成数据。

## 1. 探索性结论

1. **身份稳定有明确前提。** 在原始 `unit.id` 非空且持续不变、`id_length` 固定的控制条件下，改变显示名、scope 或 alias 不会改变当前派生标识。该观察在双快照、12 步 rename/move/import 重放，以及 import → migrate → reference update → 三次 undo 序列中一致出现；它不证明真实系统能够生成、持久化或跨项目保持同一个原始 ID。
2. **ID 连续不等于引用连续。** 重命名后的唯一引用目标来自“保留旧 alias”和“显式更新已知 reference”两项额外的局部策略。删除旧 alias 后，派生 ID 仍可不变，而旧名称查询已经为空；旧路径仍有目标时也可能错指其他 unit，因此不能只检查“是否可解析”。
3. **局部冲突能够被诊断，但未被消解。** 合成 merge、历史 alias 登记和 tombstone restore 案例能按局部设计表拒绝冲突并保持既有状态；无冲突 restore 能恢复同一派生 ID 和全部 alias。这些结果只覆盖独立内存案例，不是无冲突 merge、生产事务或并发恢复证据。
4. **当前端到端可逆性只来自完整快照。** 对单个 unit、两个引用和无并发序列，逆序 undo 能精确恢复身份、alias 与引用状态。它没有验证持久化日志、增量补偿、崩溃恢复或外部副作用。
5. **归一化碰撞被显式呈现，而非静默选定身份。** NFC/NFD、大小写折叠和兼容字符案例能返回确定性的多目标结果；三种所谓平台 profile 只是字符串输入变换，不是真实操作系统或文件系统测试。

以上均为合成实验结论，不构成 Specry 生产选型或迁移治理决策。

## 2. 证据类型与来源

### 2.1 仓库观察

以下是源码和既有断言所表达的局部行为，不是本次新增生产能力：

- `spikes/unit-indexing/opaque_alias.py:11-20,37-48`：alias 归一化使用 NFKC + `casefold()`；派生标识只对原始 `unit.id` 的 UTF-8 字节计算 SHA-256，并按 `id_length` 截断。显示名、scope 和 alias 不进入派生输入。
- `spikes/unit-indexing/opaque_alias.py:51-67,83-99,130-135`：alias 索引与 assignment 分别维护；删除 alias 不会改写已经派生的 assignment，查询可以返回多个目标。
- `spikes/unit-indexing/semantic_path.py:54-70`：语义路径由 `{scope}/{display_name}` 形成，rename 或 move 可以改变路径字符串；这不是操作系统文件路径实现。
- `spikes/unit-indexing/tests/test_alias_edges.py:28-85` 与 `tests/test_semantic_edges.py:28-56`：既有合成断言分别展示保留/删除旧 alias、归一化多目标和 scope 消歧边界。它们在任务 1.14 曾单独重放，本次任务 1.18 没有把 Spike-13 的 47 项结果表述为这些其他 Spike 的全量回归。
- `docs/research/minimal-unit-study.md:231-241`：历史合成观察记录旧路径仍由另一 unit 占用时可能错指。本闭环只把它作为风险线索，本次没有重放原始生成器。

### 2.2 本 Spike 合成观察

下表的 fixture 路径均从仓库根目录开始，可直接定位；“实现与测试”路径均相对于 `spikes/spike-13-unit-identity-migration/`。2026-12-04 已逐个运行 `python -m json.tool`，七个 JSON fixture 全部解析成功。

| Fixture | 实现与测试 | 已观察或经当前套件验证的合成结果 | 不能外推的内容 |
| --- | --- | --- | --- |
| `spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json` | `src/稳定_id_不变量.py`；`tests/test_稳定_id_不变量.py` | 原始 ID 固定为 `search` 时，改变显示名、scope 和 alias 后，两个派生 ID 均为 `241932906782`；删除旧 alias `Search` 后旧查询为空，但 assignment ID 不变。另覆盖空字符串、`id_length=64/65` 和 Unicode 原始 ID 边界。 | 不证明原始 ID 来源稳定、截断标识全局唯一、旧引用自动修复或 Unicode 身份等价。 |
| `spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json` | 同上 | `before.id="search"`、`after.id="lookup"` 被精确拒绝为 `STABLE_ID_MISMATCH@snapshots.after.id`；多缺陷输入按 `(location, code, message)` 稳定排序。 | 这是对实验控制条件的诊断，不是原始 ID 改变时的迁移策略。 |
| `spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json` | `src/稳定_id_比较.py`；`tests/test_稳定_id_比较.py` | 五个固定输入比较 `fail_fast` 与 `collect_all`：有效例和单错误例结果一致；三个多错误例分别呈现 1 对 2、1 对 2、1 对 3 个诊断，聚合结果稳定排序且命令输出可重复。 | 两个策略共享检测器，不能互相证明规则正确；多个诊断不等于多个独立根因，也没有性能排名。 |
| `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json` | `src/topic_01_mutations.py`、`src/topic_01_identity_continuity.py`；对应两个 `test_topic_01_*.py` 文件 | 固定种子 `130111` 生成 12 步序列，rename/move/import 各 4 步；四次 rename 后派生 ID 始终为 `241932906782`，两个已更新 reference 均精确命中该唯一目标，改回 `Search` 不复制目标。 | 生成器本身不执行迁移；重放中的 import 仅幂等登记当前显示名，move 仅改变合成 scope，reference 只保存显示名 alias。 |
| `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-identity-conflicts.json` | `src/topic_01_identity_continuity.py`；`tests/test_topic_01_identity_continuity.py` | 五个案例匹配局部设计表：merge alias 冲突与 restore 冲突整体拒绝；干净 restore 恢复原派生 ID 和三个 alias；跨 owner 历史 alias 登记拒绝，同 owner 登记幂等。 | 没有验证无冲突 merge、survivor 选择、合并后 reference 转移、持久化 tombstone、真实事务或并发控制。 |
| `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-unicode-collisions.json` | `src/topic_01_unicode_collisions.py`；`tests/test_topic_01_unicode_collisions.py` | 四个案例在 NFC、NFD 和混合输入三种合成 profile 下得到一致结构结果，每个 profile 呈现两个跨 unit 碰撞；同 owner 变体幂等，`Café` 与 `Cafe` 不被合并。不同 `PYTHONHASHSEED` 下输出一致。 | 没有运行真实 macOS/Windows 或文件系统，不覆盖完整 Unicode 数据、所有运行时版本或碰撞消解策略。 |
| `spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-end-to-end.json` | `src/topic_01_end_to_end.py`；`tests/test_topic_01_end_to_end.py` | import、migrate 和 reference update 后均保持同一身份；三次逆序 undo 后的完整状态分别等于迁移后、导入后和初始状态。撤销导入后 unit 为 `null`，两个引用恢复为 `Search` 且目标为空。 | 源和目标原始 ID 都固定为 `search`；不覆盖同 ID 冲突、ID 重建、部分失败、外部引用、并发 undo 或崩溃恢复。 |

详细中间证据分别见：

- `docs/research/spike-13-unit-identity-migration/findings/稳定-id-不变量.md`
- `docs/research/spike-13-unit-identity-migration/findings/topic-01-mutations.md`
- `docs/research/spike-13-unit-identity-migration/findings/topic-01-identity-continuity.md`
- `docs/research/spike-13-unit-identity-migration/findings/topic-01-end-to-end-undo.md`
- `docs/research/spike-13-unit-identity-migration/comparisons/topic-01-identity-matrix.md`

这些文档中的历史测试计数对应各自完成时点；本闭环的当前验收只采用第 4 节记录的 2026-12-04 实际命令结果。

## 3. 规模阶梯：计数观察而非性能证明

`spikes/spike-13-unit-identity-migration/benchmarks/topic-01-scale.py` 从 `fixtures/mutations/topic-01.json` 派生相互独立的单 unit 索引。2026-12-04 实际运行默认 10、100、1000 三档，机器可读结果如下：

| unit 数 | 完成迁移 unit 数 | 操作数 | 稳定 / 不稳定 ID 数 | 查询数 / 唯一且目标正确数 | miss / 多目标 / 错目标数 | 唯一派生 ID 数 / 碰撞数 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 10 | 120 | 10 / 0 | 630 / 630 | 0 / 0 / 0 | 10 / 0 |
| 100 | 100 | 1200 | 100 / 0 | 6300 / 6300 | 0 / 0 / 0 | 100 / 0 |
| 1000 | 1000 | 12000 | 1000 / 0 | 63000 / 63000 | 0 / 0 / 0 | 1000 / 0 |

每档还分别观察到 `8 × unit_count` 次 reference 更新；rename、move、import 各为 `4 × unit_count` 次。所有计数都来自该确定性生成器与局部重放器。

零碰撞只描述这批顺序构造的原始 ID 及其 12 位派生结果，不构成唯一性证明。独立单 unit 索引不模拟共享引用图、跨 unit 冲突或并发；本脚本没有提供可支持吞吐、内存、延迟或扩展性结论的性能测量。

## 4. 本次验收观察

以下命令均在 2026-12-04 从仓库根目录实际执行，只使用本地文件和 Python 标准库，未调用外部模型、付费 API 或公网服务。

### 4.1 Fixture 可定位且可解析

```bash
for fixture in \
  "spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-identity-conflicts.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-unicode-collisions.json" \
  "spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01-end-to-end.json"
do
  python -m json.tool "$fixture" >/dev/null || exit 1
done
```

实际结果：七个文件均存在且解析成功，检查命令随后输出 `JSON fixtures parsed: 7`。JSON 解析只证明语法有效；行为预期由单元测试验证。

### 4.2 当前 Spike 全套单元测试

```bash
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover \
  -s spikes/spike-13-unit-identity-migration/tests -v
```

实际结果：`Ran 47 tests in 0.250s`、`OK`，47/47 通过，无失败、错误、跳过或预期失败。单次耗时仅如实记录，不是性能目标；该命令是 OpenSpec 指定的 Spike-13 全套测试，不代表整个仓库或其他 Spike 的回归结果。

### 4.3 默认规模阶梯

```bash
PYTHONDONTWRITEBYTECODE=1 python \
  spikes/spike-13-unit-identity-migration/benchmarks/topic-01-scale.py
```

实际结果：成功输出 `topic-01-scale` JSON，`data_source="deterministic_local_synthetic"`，三档精确计数与第 3 节一致。

## 5. 迁移限制

- **原始 ID 生命周期未闭环。** 多数场景把 `before.id == after.id` 或源/目标 ID 相同作为控制条件；ID 的生成、持久化、跨项目映射、重复导入、拆分与真正改 ID 的迁移均未验证。
- **派生标识不是全局身份保证。** 默认 12 个十六进制字符及 1–64 的长度范围都是可替换实验参数；碰撞计数和重复检测没有提供命名空间、扩容、截断变更或碰撞消解规则。
- **move 与 path 仅是最小表示。** scope 变化不等于真实源文件移动；目录冲突、路径转义、权限、符号链接、大小写敏感文件系统和外部路径引用没有覆盖。语义路径的存在性检查也不能替代目标身份核对。
- **import 与 merge 覆盖不对称。** 端到端例只在同一原始 ID 下创建、迁移并删除一个合成 unit；merge 只验证已有 alias 多目标状态下的冲突预检，没有验证干净 merge、存续 ID 选择或旧 ID reference 转移。
- **alias/reference 策略是人为固定的。** 保留全部历史 alias 会占用查询命名空间；删除旧 alias 会使旧名称失效。当前只更新两个已知显示名引用，没有覆盖 opaque-ID-only、路径、外部不可改写或批量更新失败的引用。
- **冲突检测不等于恢复协议。** 整体拒绝可避免这些内存案例中的部分修改，但不证明生产原子性；碰撞呈现也没有决定应拒绝、改名、转让、隔离还是人工处理。
- **tombstone 与 undo 都是进程内快照。** restore 假设原始 ID 和完整 alias 快照仍在；undo 采用逆序完整状态恢复。二者都没有持久化、并发、崩溃恢复、跨设备或外部副作用语义。
- **Unicode 与平台结论受运行时约束。** 四个手工案例和三种输入 profile 不是完整 Unicode 或跨平台验证；NFKC + `casefold()` 的结果可能依赖 Python/Unicode 数据版本，且没有定义原始 ID 是否应归一化。
- **诊断与样本范围有限。** 稳定 ID 校验只统一覆盖空字符串、ID 不一致和长度越界；完整 schema、缺失字段、错误类型及复杂根因归因未覆盖。少量手工 fixture 和确定性规模生成器不能代表真实项目分布。
- **研究产物可整体替换。** 当前字段、错误码、点分位置、英文消息、排序方式、快照日志和重放器均不是长期 Specry 契约。

## 6. 未验证假设

- A-01：真实 rename/move/import 能持续提供相同且非空的原始 `unit.id`；当前实验只是固定该变量。
- A-02：真实引用可以从旧显示名确定性改写为新显示名，并且保留旧 alias、随后更新 reference 的顺序适合调用方。
- A-03：tombstone 能保留恢复所需的原始 ID 与完整 alias，执行前完整快照也足以表达所有需要 undo 的状态。
- A-04：当前本地运行时观察到的排序和字节确定性可迁移到目标工具链；其他 Python、Unicode、操作系统和文件系统组合尚未验证。
- A-05：独立单 unit 索引上的计数能够作为后续实验控制基线；它没有被假设为真实引用图或生产负载模型。

## 7. 未决产品与架构问题

- U-01：原始 ID 由谁生成和持久化，跨项目导入如何保持、映射或重建身份，同 ID 与重复导入如何处理？
- U-02：不同原始 ID 合并后哪个 ID 存续，非存续 ID 的 reference、历史 alias 和 tombstone 如何迁移、恢复或撤销？
- U-03：alias 应保留多久，是否允许过期、释放、转让或按 scope 重用，归一化多目标应如何拒绝或消解？
- U-04：路径应承担身份、定位还是展示职责；旧路径错指其他 unit 时，应拒绝、重定向还是要求调用方核对目标 ID？
- U-05：真实迁移需要怎样的事务、持久化日志、部分失败补偿、并发 undo 和崩溃恢复语义？
- U-06：长期 ID schema、派生长度、Unicode 归一化、诊断格式及版本升级规则是否需要独立契约？

这些问题必须经独立产品与技术评审；本闭环不预选答案，也不把探索性原型描述为已批准的 Specry 架构。
