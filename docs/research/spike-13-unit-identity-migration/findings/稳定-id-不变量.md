# 稳定 ID 不变量：支持证据与结论边界

> 范围：Specry Phase-0、可替换的 Spike-13 研究总结，覆盖任务 1.1–1.10。本文不是已批准的 Specry 架构、统一身份规范、生产 API 或迁移决策；所有实验仅使用仓库内容和本地合成数据。

## 探索性结论

在**固定 `id_length`、两个快照的原始 `unit.id` 非空且保持一致**的实验前提下，当前原型只根据原始 ID 派生标识；改变 `display_name`、`scope` 或 `aliases` 时，两个快照得到相同的确定性标识。这是对本 Spike 局部实现的观察，不是对真实系统身份连续性的证明。

别名解析是独立观察项：保留旧别名时，新旧名称可以解析到同一派生标识；删除旧别名后，旧名称不再命中，但已派生的 assignment 标识不变。因此，“ID 数值未变”不能推出“旧引用、旧路径或旧别名仍可用”。

## 支持证据：仓库观察

以下是对既有源码和测试断言的阅读观察；本次指定命令没有运行整个 `spikes/unit-indexing` 测试套件。

| 编号 | 来源 | 直接观察 |
| --- | --- | --- |
| R-01 | `spikes/unit-indexing/fixture.py:24-32` | `MockUnit` 将 `id`、`display_name`、`scope`、`aliases` 和 `related_ids` 表示为不同字段。 |
| R-02 | `spikes/unit-indexing/opaque_alias.py:15-20,37-48` | `make_opaque_id` 对原始 `unit_id` 的 UTF-8 字节计算 SHA-256 并截取指定长度；`assign_opaque_ids` 的派生输入只有 `unit.id` 与 `id_length`。 |
| R-03 | `spikes/unit-indexing/opaque_alias.py:51-67,83-99,130-135` | 别名索引由展示名称和显式别名建立；删除别名只修改索引，未修改 assignment；查询使用 NFKC 与 `casefold()`。 |
| R-04 | `spikes/unit-indexing/tests/test_opaque_alias.py:28-56` | 既有断言预期：原始 `unit.id` 不变时，展示名称、范围、别名或输入顺序变化不改变派生标识。 |
| R-05 | `spikes/unit-indexing/tests/test_alias_edges.py:56-85` | 既有断言分别覆盖保留旧别名和删除旧别名；二者都保持派生 ID，但旧名称的查询结果不同。 |
| R-06 | `docs/research/spike-13-unit-identity-migration/topics/稳定-id-不变量.md:35-51` | 基线已明确：原始 ID 的生成、持久化、跨系统稳定性以及合并后的存续规则没有由这些观察得到证明。 |

## 支持证据：本 Spike 合成观察

### 有效例、无效例与边界

实现入口为 `spikes/spike-13-unit-identity-migration/src/稳定_id_不变量.py`，行为断言位于 `spikes/spike-13-unit-identity-migration/tests/test_稳定_id_不变量.py`。

| 编号 | 本地输入与代码 | 已观察结果 | 结论边界 |
| --- | --- | --- | --- |
| S-01 | `fixtures/稳定-id-不变量-valid.json`；有效例测试 | `before` 与 `after` 的标识均为 `241932906782`；`Search`、`Lookup`、`search` 均只查询到该标识，冲突列表为空。 | 只有一个 unit、两个快照，且原始 ID 被固定为 `search`。 |
| S-02 | 同一有效夹具；删除别名断言 | 删除 `Search` 后，再次查询 `Search` 返回空列表，assignment 标识仍为 `241932906782`。 | 只证明当前索引中显式删除别名的行为，不证明引用自动修复。 |
| S-03 | `fixtures/稳定-id-不变量-invalid.json`；无效例测试 | 精确拒绝为 `STABLE_ID_MISMATCH@snapshots.after.id`，消息指出 `search` 与 `lookup` 不一致。 | 这是对实验前置条件的诊断，不是真实 ID 改变时的迁移策略。 |
| S-04 | 有效夹具的就地合成变体；边界测试 | 两快照 ID 均为空字符串时，按 `snapshots.after.id`、`snapshots.before.id` 顺序返回两个 `STABLE_ID_EMPTY`，没有额外的不一致诊断。 | 未覆盖 JSON `null`、缺失字段、非字符串或其他空白字符。 |
| S-05 | 同一测试文件；`id_length=64` 与 `65` | `64` 时两快照均返回完整 64 位 SHA-256 十六进制值；`65` 时返回唯一的 `STABLE_ID_LENGTH_OUT_OF_RANGE@id_length`。 | `64` 只是既有实验上限，不是生产长度或唯一性决策。 |
| S-06 | 同一测试文件；原始 ID 为 `搜索🔎` | 两快照均返回 UTF-8 SHA-256 的前 12 位 `ea6fd3021a98`。 | 未覆盖 NFC/NFD、大小写折叠、跨平台文件系统或 Unicode 身份等价规则。 |

上述相对路径均位于 `spikes/spike-13-unit-identity-migration/` 下，除表内另行注明外。

### 两种诊断策略的固定输入比较

固定输入为 `spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json`，实现与断言分别位于 `src/稳定_id_比较.py` 和 `tests/test_稳定_id_比较.py`，详细取舍记录于 `docs/research/spike-13-unit-identity-migration/comparisons/稳定-id-不变量.md`。

本次重放观察到：

- 有效例被 `fail_fast` 与 `collect_all` 同时接受；单个 ID 不一致例产生相同诊断。
- 三个多错误例中，`fail_fast` 均只报告首个诊断，`collect_all` 分别报告 2、2、3 个诊断，并按 `(location, code, message)` 稳定排序。
- 聚合结果与 `run_stable_id_invariant` 在相同输入投影下的诊断逐项一致；比较测试还在同一进程中两次运行本地命令并断言标准输出逐字节一致。

这只支持“五个固定输入上，聚合策略展示更多已检测条件”的结论。两个策略共享检测器，不能互相证明验证规则正确；多个诊断也不等于多个独立根因。本实验没有据此决定真实调用方应采用哪种策略。

### 可重复规模阶梯

脚本 `spikes/spike-13-unit-identity-migration/benchmarks/bench_稳定_id_不变量.py` 从有效夹具生成确定性合成快照对。本次以默认规模 `10、100、1000` 实际运行，得到：

| `unit_count` | 快照对数 | 稳定标识数 | 不稳定标识数 | 唯一标识数 | 碰撞计数 | 删除别名后稳定数 | 精确匹配预期数 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 10 | 10 | 0 | 10 | 0 | 10 | 10 |
| 100 | 100 | 100 | 0 | 100 | 0 | 100 | 100 |
| 1000 | 1000 | 1000 | 0 | 1000 | 0 | 1000 | 1000 |

所有规模均满足：稳定数等于规模、不稳定数为 0、唯一标识数等于规模、碰撞数为 0、删除别名后稳定数及精确匹配预期数均等于规模。

这些零碰撞计数只描述本次确定性样本，不构成 SHA-256 截断的无碰撞或全局唯一性证明。脚本同时输出单次 `elapsed_seconds`，但耗时受本地环境影响，本文不设性能目标，也不作吞吐、内存或扩展性结论。`tests/test_bench_稳定_id_不变量.py` 另以 `1、2、3` 验证精确计数、非正规模拒绝及机器可读输出。

## 限制

- 本原型把 `before.id == after.id` 作为实验控制条件，因此没有验证原始 ID 改变时的身份连续性。
- `scope` 的变化只是合成移动表示；真实源文件移动、目录冲突、权限、持久化和引用修复均未覆盖。
- 有效例与规模实验使用合成数据，不能代表真实项目分布、ID 生成治理或跨项目导入行为。
- 局部校验只覆盖空字符串、两快照 ID 不一致和 `id_length` 越界；完整 schema、字段缺失、错误类型及其他异常没有统一诊断契约。
- Unicode 例只验证字节派生的确定性，不定义不同 Unicode 表示是否属于同一身份。
- 指定的 14 项测试是 Spike-13 当前全套测试，不是整个仓库或其他 Spike 的回归结果。
- 所有错误码、点分位置、英文消息、排序规则和接口均可在撤回本 Spike 时整体替换。

## 未验证假设

- A-01：真实重命名或移动流程能否持续提供同一个非空原始 `unit.id`，尚未验证；固定该字段只是实验控制条件。
- A-02：SHA-256 截断及 `1–64` 的长度范围是否适合长期身份模型，尚未验证；本原型只是复用既有实验规则。
- A-03：真实工具或调用方是否适合使用当前错误码、消息格式和稳定排序，尚未验证。
- A-04：真实调用方是否更偏好聚合诊断，以及能否区分主问题与派生问题，尚未验证。
- A-05：原始 Unicode ID 在派生前是否应归一化，尚未验证；本实验不作选择。

## 未决项

- U-01：原始 ID 由谁生成、持久化及在跨项目导入时如何保持或重建连续性？
- U-02：两个不同原始 ID 合并后哪个 ID 存续，非存续 ID 的引用、历史 alias 与 tombstone 应如何处理？
- U-03：截断派生 ID 或归一化别名发生碰撞时，采用什么命名空间、诊断和消解规则？
- U-04：重命名、移动、导入及撤销过程中，旧引用和旧别名如何更新、保留、拒绝或恢复？
- U-05：Unicode NFC/NFD、大小写折叠及跨平台组合冲突应采用什么身份等价规则？
- U-06：完整输入 schema 与更复杂错误组合需要哪些稳定、可定位且不过度报告的诊断？

这些问题保持开放；任务 1.11–1.18 的序列、冲突、矩阵和端到端场景不在本次完成范围内。

## 复现命令

在仓库根目录运行，无需网络、凭据、外部模型或付费 API。

```bash
# 1. 三个本地夹具均可解析；这些命令本身不验证行为预期。
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-valid.json
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-invalid.json
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/稳定-id-不变量-comparison.json

# 2. 当前 Spike 全套单元测试。
python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v

# 3. 重放五个固定输入的双策略 JSON。
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/稳定_id_比较.py

# 4. 重放 10、100、1000 三个规模的机器可读计数。
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/benchmarks/bench_稳定_id_不变量.py
```

## 本次验收观察（2026-12-03）

- 指定 unittest discovery 命令实际发现并通过 14 项测试：稳定 ID 行为与边界 7 项、诊断策略比较 3 项、规模脚本 4 项；结果为 `Ran 14 tests`、`OK`，无跳过或预期失败。
- 三个引用的 JSON 夹具均通过 `python -m json.tool` 解析。
- 默认规模阶梯和双策略比较均已实际重放，结果与上文一致。
- 本文引用的夹具、原型、测试及既有仓库源码路径已核验存在。
- 全程仅使用本地文件与 Python 标准库，未调用外部模型、付费 API 或公网服务。
