# Topic 01 闭合汇总：重复 mapping key 的拒绝与定位

本文件对应任务 1.18，汇总任务 1.1–1.18 的产物、已观察结果和未验证边界。它属于可替换的 Spike 06 Phase-0 研究，不批准 Specry 生产 API、YAML 解析器选型、key 等价规则、诊断 Schema 或长期架构。除特别说明外，路径均相对仓库根目录。

## 契约与证据口径

- `openspec/changes/spike-06-yaml-hardening/proposal.md` 将本 change 限定为探索性研究与原型；`openspec/changes/spike-06-yaml-hardening/design.md` 要求本地、确定、可复现并显式记录证据边界。
- `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md` 要求合成证据、可诊断失败、可见的结论边界、本地测试及无外部副作用；这些是本 Spike 的验收契约，不是生产实现已经满足的证明。
- 任务范围来自 `openspec/changes/spike-06-yaml-hardening/tasks.md` 的 1.1–1.18。本文件不修改该清单，也不把其他主题的未完成任务视为已完成。
- 下文“本轮实测”仅指任务 1.18 本次执行的引用路径检查和完整单元测试。1.1–1.17 的命令结果来自对应研究文件的既有实测记录；本轮同时静态复核了当前实现和测试，并通过完整套件再次执行其中的 26 项测试，但没有把每次历史运行都冒充为本轮新运行。

## 18 项任务产物与观察结果

| 任务 | 产物 | 观察结果与覆盖边界 |
| --- | --- | --- |
| 1.1 | `docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` | 建立 Evidence、Unknown、Acceptance 基线，区分重复 mapping key 与既有重复实体 ID，并给出有效对照和重复 `metadata.owner` 的可判定契约。初始仓库静态阅读本身不构成重复 key 运行证据。 |
| 1.2 | `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json`；`spikes/spike-06-yaml-hardening/README.md` | 固定两个不同普通字符串 key 的有效合成对照及 `source/yaml/expected` 关系；当前行为测试直接读取该夹具并断言接受、保留文档和空诊断。 |
| 1.3 | `spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py` | 建立预期行为测试和初始 stub。stub 与预期失败属于历史开发阶段；当前实现已被后续任务替换，本轮观察的是最终代码通过测试，而不是仍处于 stub 状态。 |
| 1.4 | `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py` | 当前原型先检测目标重复 key，有诊断时拒绝且不返回文档，无诊断时才构造文档；有效对照及目标无效案例均由测试固定。 |
| 1.5 | `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json`；`spikes/spike-06-yaml-hardening/README.md` | 固定外层 JSON 可解析、内嵌 YAML 含重复 `owner` 的无效案例，记录拒绝原因、空文档、第二次 key 的 `3:3` 位置及首次位置消息片段。永久行为测试使用等价的内联 YAML，而非直接读取此无效 JSON。 |
| 1.6 | `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py`；`docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` | 实验诊断码为 `duplicate-mapping-key`；主位置指向第二次 key，消息记录首次定义，多个重复 key 诊断按源码位置等字段稳定排序。测试精确断言码、路径、行列、完整消息和重复执行一致性。 |
| 1.7 | `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py`；`docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` | 空 value 不掩盖重复 key；一组 `café` 的 NFC/NFD 写法按 NFC 等价判重，诊断保留第二次 key 的原始写法。空值控制和 Unicode 拒绝路径均有显式测试。 |
| 1.8 | `docs/research/spike-06-yaml-hardening/comparisons/重复-mapping-key-的拒绝与定位.md` | 既有记录用五组固定输入比较 `reject_and_locate` 与本地 `yaml.safe_load()` 的 last-wins 观察，列出输入、观察、取舍、限制及完整重放命令。该比较不选择生产策略，本轮未重新执行其独立比较脚本。 |
| 1.9 | `spikes/spike-06-yaml-hardening/benchmarks/bench_重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/tests/test_bench_重复_mapping_key_的拒绝与定位.py` | 固定 10、100、1000 个重复组，输出 JSON Lines 计数、字节数、首尾位置和单次耗时；本轮完整套件执行其四项测试，确认各规模拒绝、诊断数分别等于规模、位置确定且零重复对照被接受。耗时不作为性能门槛。 |
| 1.10 | `docs/research/spike-06-yaml-hardening/findings/重复-mapping-key-的拒绝与定位.md` | 汇总任务 1.1–1.10 的支持证据、假设、未决项和复现命令，并记录当时的九项测试及规模阶梯实测；这些历史数量不被写成本轮最终结果。 |
| 1.11 | `spikes/spike-06-yaml-hardening/src/mutation_topic_01.py`；`spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json`；`spikes/spike-06-yaml-hardening/tests/test_mutation_topic_01.py` | 固定种子 `60111` 生成 12 项 corpus，覆盖精确重复、空值重复、NFC/NFD 等价重复和不同 key 对照。当前测试比较两次构建、落盘内容及逐项重放结果；固定种子证明可重放，不证明样本代表性。 |
| 1.12 | `spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py`；`spikes/spike-06-yaml-hardening/tests/test_topic_01_projection_references.py`；`docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` | 窄范围组合重复 key、operation 到 data node 引用和数据流投影。三项测试固定有效投影的五节点五边、重复 key 阻断投影及源码诊断顺序、缺失引用阻断投影及引用路径顺序。它不是 alias 或完整引用主题的提前实现。 |
| 1.13 | `spikes/spike-06-yaml-hardening/src/topic_01_boundary_combinations.py`；`spikes/spike-06-yaml-hardening/fixtures/topic-01-boundary-combinations.json`；`spikes/spike-06-yaml-hardening/tests/test_topic_01_boundary_combinations.py`；`docs/research/spike-06-yaml-hardening/findings/topic-01-boundary-combinations.md` | 固定四类缺陷的 15 个非空组合及一个九引用超限变体，共 16 个无效变体；测试确认均拒绝、诊断精确且最多八项、重复执行相等，并另测深度 2 的 alias 对照被接受。短路意味着未返回的后续缺陷不等于不存在。 |
| 1.14 | `docs/research/spike-06-yaml-hardening/comparisons/topic-01-compatibility.md` | 逐行关联两份旧基线、12 个 mutation 和 16 个边界组合及 R1/R2/R3 重放命令。比较对象是旧 fixture 中记录的期望与当前 NFC 行为，不是恢复并执行历史旧实现，因此不构成真实迁移统计。 |
| 1.15 | `spikes/spike-06-yaml-hardening/benchmarks/topic-01-scale.py`；`spikes/spike-06-yaml-hardening/tests/test_topic_01_scale.py` | 对 10、100、1000 条合成记录输出机器可读投影计数；本轮三项测试确认节点数为 10、100、1000，边数为 5、50、500，均无诊断且重复计数一致。该脚本不设耗时或吞吐量门槛。 |
| 1.16 | `spikes/spike-06-yaml-hardening/tests/test_topic_01_security.py`；`spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py`；`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py`；`docs/research/spike-06-yaml-hardening/findings/topic-01-security.md` | 本轮五项安全回归覆盖危险标签、语法错误、超过 65536 字节的输入、超长 key/anchor/ID、三级 alias 和九条引用；测试使用六个外部操作 mock guard，并断言稳定诊断及目标合成片段不回显。该范围不是通用安全证明。 |
| 1.17 | `spikes/spike-06-yaml-hardening/fixtures/topic-01-vertical.json`；`spikes/spike-06-yaml-hardening/tests/test_topic_01_vertical.py`；`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py`；`docs/research/spike-06-yaml-hardening/findings/topic-01-vertical.md` | 单一有效合成输入依次生成加载、校验、投影输出；测试固定四节点三边、两次完整输出及稳定 JSON 相等，并确认逐阶段投影与组合入口一致。它不覆盖无效输入的三阶段恢复。 |
| 1.18 | `docs/research/spike-06-yaml-hardening/findings/topic-01-closure.md`；`spikes/spike-06-yaml-hardening/tests` | 本文件闭合 18 项产物与限制。本轮从仓库根目录实际运行指定完整套件，26 项测试全部通过、`OK`、退出码 0；引用路径另由本文脚本逐项检查。 |

## 综合观察结果

1. 在当前原型和已测合成样本内，目标重复 mapping key 会阻断文档构造或下游投影；诊断可表达第二次 key 位置、首次定义位置、逻辑路径和稳定顺序。有效不同-key 对照仍保留全部条目。
2. 可重复性证据包括固定输入的精确期望、固定种子 corpus、生成结果与落盘文件比较、同进程重复执行比较，以及本轮 26 项测试全部通过。它们不等同于跨进程哈希随机化、跨平台或跨版本保证。
3. 组合实验把重复 key 与有限的 alias 深度、字段类型、数据引用和排序投影连接起来，并验证有限诊断返回；其适配器只覆盖本主题所需的小图，不是完整 Specry 项目加载器。
4. 安全回归在当前样本和代码路径上阻断所测危险构造、限制输入字节数、截断组合诊断并脱敏部分长标识符；六个 mock guard 未观察到调用。这是窄范围回归结果，不是形式化的无副作用或资源安全证明。
5. 两组规模脚本提供可重放计数和机器可读输出，没有建立生产性能目标。任务 1.8、1.14 的比较结论仅适用于各自固定输入与记录环境。

## 限制

- **key 语义范围**：当前判重目标主要是 `style is None` 的字符串标量 key。带引号 key、非字符串 key、merge key、复杂 key、显式标签及其交叉等价关系没有完整验证；Unicode 仅覆盖一组重音字符的 NFC/NFD，同一 key 三次及以上、空 key、空文档和多文档也未形成系统证据。
- **样本与诊断范围**：输入均为小型本地合成数据，不能代表真实项目分布。组合入口采用 alias → 重复 key → 类型 → 引用的短路顺序，多数多缺陷组合只暴露一个前序缺陷；九条引用只返回八条且没有“已截断”摘要。直接调用加载入口不具有相同的八条返回上限。
- **定位与投影范围**：缺失引用和类型诊断的合成契约允许行列缺省；这不证明所有错误均可定位。纵向场景只有一个有效输入，未验证无效输入的局部恢复、部分文档或部分投影；`project_document()` 只在文档已通过校验的前提下测试。
- **alias 与资源范围**：alias 只直接覆盖一条三级链、一个二级对照及当前实现中的循环防护，没有系统验证分叉 DAG、重复或未定义 anchor、alias 宽度炸弹和深层嵌套。65536 字节输入上限与八条诊断上限不等于 CPU、峰值内存、解析时间或扫描工作量上限。
- **安全与隐私范围**：脱敏只依据标识符长度和可打印性，短小可打印的 key、anchor、ID 及调用方提供的 `source` 仍可能进入诊断；这不是秘密识别或通用防泄漏机制。外部操作结论仅覆盖被 mock 的六个接口和当前路径，未验证其他副作用或生产部署安全性。
- **兼容与可移植性范围**：旧 fixture 比较没有执行历史旧实现；固定种子和同进程重放没有证明不同 Python/PyYAML 版本、操作系统、解析器或长期序列化兼容。其他 PyYAML 版本、真实编辑器跳转、本地化和用户可理解性均未验证。
- **规模与集成范围**：10、100、1000 规模只提供计数或单次耗时观察，未测量真实大项目、吞吐量或峰值内存。本轮没有验证或修改生产 `load_project()`，也没有完成其他主题的独立契约；组合适配器不能代替后续 alias、引用、投影或大图主题。

## 未验证假设

1. “发现任一目标重复 key 就拒绝整个文档且不返回部分文档”只是实验策略；一律拒绝、first-wins、last-wins、迁移或恢复模式之间的产品选择仍未决定。
2. 采用 NFC 等价判重、同时保留第二次 key 原始 Unicode 写法，是任务 1.7 的可替换选择；长期 YAML key 等价语义、迁移兼容性和显示效果尚未验证。
3. `duplicate-mapping-key` 等诊断码、点分/索引路径、完整消息措辞、1 基坐标、排序键、逻辑 `source` 和 `<redacted>` 文案均是实验形状，尚未验证为稳定诊断 API，也未通过真实用户修复流程评估。
4. alias 深度上限 2、组合诊断上限 8、输入上限 65536 字节、诊断标识符上限 64，以及短路优先级都是可替换参数，不是已批准的资源预算或产品语义。
5. 重复 key 或缺失引用出现时阻断整个投影、引用诊断按路径排序、加载/校验/投影三阶段划分及当前精简数据流投影形状，均需独立产品与兼容性决策。
6. fixture 字段形状、四种 mutation 算子、固定规模、以 fixture `expected` 作为兼容基线，以及保留未知 `metadata` 字段，均未证明足以代表生产输入或长期 Schema。
7. 严格拒绝是否改善真实修复体验、last-wins 的信息丢失是否可接受、当前诊断是否足以支持编辑器跳转，以及保留短小可打印标识符是否符合长期隐私要求，都没有真实项目或用户研究证据。

## 复现与本轮验收

以下命令均从仓库根目录执行，只读取本地代码和合成数据，不调用外部模型、付费 API 或公网服务。

### 完整 Spike 单元测试

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本轮于 2026-12-03 实际执行，输出包含 `Ran 26 tests` 和 `OK`，退出码为 0。命令耗时只是当前环境的一次观察，不是性能指标；该结果也不保证未来工作树或其他 Spike 持续通过。

### 引用路径存在性检查

```sh
python - <<'PY'
from pathlib import Path
import re

closure = Path("docs/research/spike-06-yaml-hardening/findings/topic-01-closure.md")
text = closure.read_text(encoding="utf-8")
references = sorted(set(re.findall(
    r"`((?:docs|spikes|openspec)/[^`\n]+)`",
    text,
)))
assert references, "no repository references found"
missing = [name for name in references if not Path(name).exists()]
assert not missing, f"missing references: {missing}"
print(f"verified {len(references)} referenced paths")
PY
```

本轮实际执行该脚本，输出 `verified 33 referenced paths`，退出码为 0。脚本检查本文反引号内所有以 `docs/`、`spikes/` 或 `openspec/` 开头的仓库路径，包含文件和测试目录；它不验证路径内容是否正确，内容正确性由上述任务产物、静态复核和单元测试分别支持。

## 闭合结论

任务 1.1–1.18 已形成从证据基线、合成夹具、行为与边界测试、策略比较、规模计数到安全和纵向场景的闭合材料；本轮指定完整套件实际为 26 项全部通过。结论严格限于上述可替换原型和合成证据，所有限制与未验证假设仍需独立研究或产品决策，不应被描述为已批准的 Specry 架构。
