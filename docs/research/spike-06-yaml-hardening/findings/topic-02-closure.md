# Topic 02 闭合汇总：alias 深度与展开上限

本文件对应任务 2.18，汇总任务 2.1–2.18 的产物、已观察结果和未验证边界。它属于可替换的 Spike 06 Phase-0 研究，不批准 Specry 生产 API、YAML 解析器选型、alias 语义、资源预算、诊断 Schema 或长期架构。除特别说明外，路径均相对仓库根目录。

## 契约与证据口径

- `openspec/changes/spike-06-yaml-hardening/proposal.md` 将本 change 限定为探索性研究与原型；`openspec/changes/spike-06-yaml-hardening/design.md` 要求本地、确定、可复现并显式记录证据边界。
- `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md` 要求合成证据、可诊断失败、可见的结论边界、本地测试及无外部副作用；这些是本 Spike 的验收契约，不是生产实现已经满足的证明。
- 任务范围来自 `openspec/changes/spike-06-yaml-hardening/tasks.md` 的 2.1–2.18。本文件不修改该清单，也不把其他主题的未完成任务视为已完成。
- 下文“本轮实测”仅指任务 2.18 本次执行的引用路径检查和完整单元测试。2.1–2.17 的独立命令结果来自对应研究文件的既有实测记录；本轮同时静态复核了当前实现和测试，但没有把历史策略比较、生成器逐字节比较或 benchmark 主程序运行冒充为本轮新运行。

## 18 项任务产物与观察结果

| 任务 | 产物 | 观察结果与覆盖边界 |
| --- | --- | --- |
| 2.1 | `docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` | 建立 Evidence、Unknown、Acceptance 基线，给出显式双预算、深度与展开计数契约，以及上限内、深度超限和展开超限三个可判定案例。循环与共享子图语义被保留为未知项，初始静态阅读不作为运行证据。 |
| 2.2 | `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json`；`spikes/spike-06-yaml-hardening/README.md` | 固定三级无环 alias 链、显式双上限 `3/6`、完整期望文档和空诊断；README 解释 `source/yaml/limits/expected` 及计数关系。当前行为测试直接读取该夹具并断言接受、完整文档和重复执行相等。 |
| 2.3 | `spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py` | 建立预期行为测试和初始 stub。stub 与预期失败属于历史开发阶段；当前实现已由后续任务补全，本轮观察的是最终代码通过测试，而不是仍处于 stub 状态或重新执行了最初的红测。 |
| 2.4 | `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py` | 当前原型先遍历 YAML 事件并记录 anchor 指标，有预算诊断时拒绝且不构造文档，无诊断时才以局部 SafeLoader 子类构造结果。有效对照固定深度和展开恰好到限时仍接受。 |
| 2.5 | `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json`；`spikes/spike-06-yaml-hardening/README.md` | 固定同一 YAML 在深度上限降为 `2` 时的无效组合，期望 `document=null`、路径 `root`、位置 `6:7` 及深度原因。永久深度测试读取有效夹具后自行降低上限，并未直接读取此无效 JSON；任务 2.10 的直接重放是既有记录。 |
| 2.6 | `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py`；`docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` | 实验码为 `alias-depth-exceeded` 与 `alias-expansion-exceeded`；测试精确断言路径、1 基坐标、完整消息和格式化文本。两个深度诊断按源码位置依次为 `zeta`、`alpha`，而非路径字母序；重复执行结果一致。 |
| 2.7 | `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-boundaries.json`；`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py` | 空 scalar 目标及一组中文 key、anchor/alias 和值均在双上限 `1/1` 下接受并保留构造值。局部 Loader 以 `str.isalnum()` 扩展名称扫描，但当前没有 anchor 名称的 NFC/NFD 规范化；两个案例均不覆盖超限路径。 |
| 2.8 | `docs/research/spike-06-yaml-hardening/comparisons/alias-深度与展开上限.md` | 既有记录用六组固定输入比较 `preflight_limits` 与 `construct_only`：前者接受三个上限内对照，并以 1、1、2 项诊断拒绝三个超限案例；后者六例都返回文档且不执行预算检查。该比较不选择生产策略，本轮未重新执行其独立六例脚本。 |
| 2.9 | `spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/tests/test_bench_alias_深度与展开上限.py`；`docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md` | 固定 4、16、64 链长，结构推导展开计数分别为 10、136、2080，输出 JSON Lines 和单次耗时。完整套件中的四项测试检查接受结果、计数、最小规模、去耗时重复一致性及机器可读输出；结构计数不是内部资源仪表，耗时不作为门槛。 |
| 2.10 | `docs/research/spike-06-yaml-hardening/findings/alias-深度与展开上限.md` | 汇总任务 2.1–2.10 的支持证据、假设、未决项和复现命令，并记录当时三份夹具的直接重放及 36 项测试通过。历史测试数量和结果不替代本文件末尾的本轮验收。 |
| 2.11 | `spikes/spike-06-yaml-hardening/src/mutation_topic_02.py`；`spikes/spike-06-yaml-hardening/fixtures/mutations/topic-02.json`；`spikes/spike-06-yaml-hardening/tests/test_mutation_topic_02.py` | 固定种子 `60211` 生成 12 项 corpus，四类算子各三项。当前测试比较两次独立构建、落盘内容和逐项双重放结果；既有记录另有连续两次生成逐字节相同的结果。固定种子证明当前生成器可重放，不证明语料代表性。 |
| 2.12 | `spikes/spike-06-yaml-hardening/tests/test_topic_02_projection_references.py`；`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py` | 三项独立回归把 alias 加载与既有校验、投影组合：上限内别名输入产生四节点三边；深度拒绝阻断校验和投影并保持源码诊断顺序；缺失数据引用的诊断保持输入顺序。它复用 Topic 01 的小图辅助函数，不是完整项目加载器。 |
| 2.13 | `spikes/spike-06-yaml-hardening/src/topic_02_boundary_combinations.py`；`spikes/spike-06-yaml-hardening/fixtures/topic-02-boundary-combinations.json`；`spikes/spike-06-yaml-hardening/tests/test_topic_02_boundary_combinations.py`；`docs/research/spike-06-yaml-hardening/findings/topic-02-boundary-combinations.md` | 固定四类缺陷的 15 个非空组合及一个九引用超限变体，共 16 个无效变体；测试确认均拒绝、无投影、诊断精确且为 1–8 项、重复执行相等，并另测深度 2 对照被接受。短路意味着未返回的后续缺陷不等于不存在。 |
| 2.14 | `docs/research/spike-06-yaml-hardening/comparisons/topic-02-compatibility.md` | 逐行关联两份旧基线、两个边界案例、12 个 mutation 和 16 个组合变体及 R1/R2/R3 重放命令。比较对象是旧 fixture 中记录的期望与当前行为，不是恢复并执行历史旧实现；本轮未单独重跑 R1/R2，因此不构成新的迁移统计。 |
| 2.15 | `spikes/spike-06-yaml-hardening/benchmarks/topic-02-scale.py`；`spikes/spike-06-yaml-hardening/tests/test_topic_02_scale.py` | 对 10、100、1000 条普通合成记录输出机器可读投影计数；三项测试确认节点数为 10、100、1000，边数为 5、50、500，均无诊断且重复计数一致。生成输入不含 anchor 或 alias，因此它是组合投影规模检查，不是 alias 深度、展开或资源压力实验。 |
| 2.16 | `spikes/spike-06-yaml-hardening/tests/test_topic_02_security.py`；`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`；`spikes/spike-06-yaml-hardening/src/topic_02_boundary_combinations.py`；`docs/research/spike-06-yaml-hardening/findings/topic-02-security.md` | 四项安全回归覆盖危险标签、语法错误、超过 65536 字节的输入、超长路径与 anchor，以及深度和展开超限；测试使用六个外部操作 mock guard，并断言稳定诊断及目标合成片段不回显。该范围不是通用安全、隐私或资源上限证明。 |
| 2.17 | `spikes/spike-06-yaml-hardening/fixtures/topic-02-vertical.json`；`spikes/spike-06-yaml-hardening/tests/test_topic_02_vertical.py`；`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py`；`docs/research/spike-06-yaml-hardening/findings/topic-02-vertical.md` | 单一有效合成输入依次生成加载、校验、投影输出；三个 scalar alias 在双上限 `1/3` 下接受，投影为四节点三边，两次完整输出及稳定 JSON 相等。它不覆盖无效输入的三阶段恢复，也不证明不同预算配置等价。 |
| 2.18 | `docs/research/spike-06-yaml-hardening/findings/topic-02-closure.md`；`spikes/spike-06-yaml-hardening/tests` | 本文件闭合 18 项产物与限制。本轮从仓库根目录实际运行指定完整套件，52 项测试全部通过、`OK`、退出码 0；引用路径另由本文脚本逐项检查。 |

## 综合观察结果

1. 在当前原型和已测合成样本内，深度由 alias 目标指标加一，展开计数包含目标内部展开并累加到全文档预算；三级链在 `3/6` 下接受，降低深度或展开预算的已测输入得到可区分诊断。计数是实验算法，不是实测 CPU、内存或构造对象数量。
2. 可重复性证据包括固定输入的精确期望、固定种子 corpus、生成结果与落盘文件比较、同进程重复执行比较，以及本轮完整套件结果。它们不等同于跨进程哈希随机化、跨平台、跨 Python/PyYAML 版本或跨解析器保证。
3. 相邻组合实验把 alias 预算与数据引用、类型校验和排序投影连接起来，并验证有限诊断返回；其共享适配器只覆盖本 Spike 所需的小图，不是完整 Specry 项目加载器。
4. 安全回归在当前样本和代码路径上阻断所测危险构造、限制输入字节数并脱敏部分长标识符；六个 mock guard 未观察到调用。这是窄范围回归结果，不是形式化的无副作用、防泄漏或资源安全证明。
5. 两组规模脚本提供可重放计数和机器可读输出，没有建立生产性能目标。任务 2.8、2.14 的比较结论仅适用于各自固定输入与记录环境，且任务 2.15 不增加 alias 拓扑覆盖。

## 限制

- **alias 语义与样本范围**：实测主要是小型、单文档、无环且 anchor 已定义并唯一的本地合成 YAML，不能代表真实项目分布。循环、前向或未定义 alias、重复 anchor、分叉 DAG、共享子图宽度、alias 宽度炸弹、多文档和跨文档行为均未形成系统证据。
- **预算与资源范围**：深度和展开计数是工作量代理，不是经过验证的 CPU、解析时间、峰值内存、唯一节点或构造对象预算。零、负数、非整数等限制参数没有系统测试；4、16、64 阶梯的计数来自生成结构推导，10、100、1000 阶梯又完全不含 alias，均不能用于选择生产阈值。
- **诊断与恢复范围**：稳定排序只直接覆盖两个同码、不同位置的深度诊断；混合码、相同坐标、跨进程顺序和诊断洪泛未验证。直接 alias 入口没有已验证的全局诊断数量上限；组合入口的八条上限只限制返回数量且没有截断摘要。超限即不返回文档、阶段短路和不做部分投影只是当前行为，不是错误恢复证明。
- **夹具与兼容范围**：永久深度行为测试没有直接读取无效 JSON 夹具；任务 2.10 的直接重放不等于新增永久回归。兼容比较没有执行历史旧实现，旧 `invalid` 只约束部分消息片段；mutation 只降低预算或追加普通 scalar，不能证明真实迁移兼容或长期 fixture Schema。
- **Unicode 与解析器范围**：空值和 Unicode 各只有窄案例；没有验证 NFC/NFD、兼容等价、Unicode 标点、非 BMP 字符、非法名称或 Unicode 超限诊断。局部 SafeLoader 子类及 `str.isalnum()` 选择未证明完整 YAML anchor 语法、其他 PyYAML 版本或其他解析器兼容性。
- **安全与隐私范围**：脱敏只覆盖所测超长标识符等规则，短小可打印的 key、anchor、ID 及调用方提供的 `source` 仍可能进入诊断；指定合成片段不回显不是通用秘密识别。外部操作结论仅覆盖被 mock 的六个接口和当前路径，65536 字节上限也不限制所有扫描、校验或构造工作量。
- **投影、纵向与集成范围**：纵向场景只有一个有效输入，未验证加载或校验失败后的恢复、部分文档或部分投影；`project_document()` 只在文档已通过校验的前提下测试。规模实验不测量真实大项目、吞吐量或峰值内存，本轮也没有验证或修改生产 `load_project()`。

## 未验证假设

1. `limits.max_alias_depth`、`limits.max_alias_expansions`、按引用及目标内部指标累计、深度恢复和达到上限仍接受，均是可替换实验选择；长期字段命名、默认值、共享节点计数和兼容策略尚未决定。
2. `alias-depth-exceeded`、`alias-expansion-exceeded`、英文消息、点分/索引路径、1 基坐标、诊断排序键及最外层或下一次 alias 定位策略，尚未验证为稳定诊断 API，也未通过真实用户修复流程评估。
3. 任一预算诊断即拒绝整个文档、继续收集诊断、组合阶段短路、最多返回八项且无截断摘要，是否适合迁移、编辑器和错误恢复场景仍未验证。
4. 事件预检与仅构造的取舍、局部 Unicode anchor 扫描及继续使用 SafeLoader，只是当前实验实现；长期解析器选型、安全边界、Unicode 规范化和跨版本兼容策略未获批准。
5. 每次引用分别计数是否足以约束共享子图，是否还需唯一节点、构造对象、CPU 或内存预算，以及这些指标如何映射到可接受延迟，均未验证。
6. 加载、校验、投影三阶段划分、引用诊断顺序、节点与边排序及当前精简数据流投影形状，都是需要独立产品与兼容性决策的实验契约。
7. fixture 字段形状、四种 mutation 算子、固定种子、固定规模和以 fixture `expected` 作为兼容基线，均未证明足以代表生产输入、真实缺陷分布或长期 Schema。
8. 65536 字节输入上限、64 字符诊断标识符上限、`<redacted>` 文案、通用 `invalid-yaml` 消息和保留短小可打印标识符，是否符合长期安全、隐私及可操作性要求仍待验证。

## 复现与本轮验收

以下命令均从仓库根目录执行，只读取本地代码和合成数据，不调用外部模型、付费 API 或公网服务。

### 完整 Spike 单元测试

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本轮于 2026-12-03 实际执行，输出包含 `Ran 52 tests in 1.090s` 和 `OK`，退出码为 0，即 52 项测试全部通过。命令耗时只是当前环境的一次观察，不是性能指标；该结果也不保证未来工作树或其他 Spike 持续通过。

### 引用路径存在性检查

```sh
python - <<'PY'
from pathlib import Path
import re

closure = Path("docs/research/spike-06-yaml-hardening/findings/topic-02-closure.md")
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

本轮实际执行该脚本，输出 `verified 34 referenced paths`，退出码为 0。脚本检查本文反引号内所有以 `docs/`、`spikes/` 或 `openspec/` 开头的仓库路径，包含文件和测试目录；它不验证路径内容是否正确，内容正确性由上述任务产物、静态复核和单元测试分别支持。

## 闭合结论

任务 2.1–2.18 已形成从证据基线、合成夹具、行为与边界测试、策略比较、规模计数到安全和纵向场景的闭合材料。结论严格限于上述可替换原型和合成证据，所有限制与未验证假设仍需独立研究或产品决策，不应被描述为已批准的 Specry 架构。
