# Topic 03 反例与证据缺口清单：身份和引用键交接

> 本文只完成 Spike-10 任务 3.13，是“身份和引用键交接”的可替换 Phase-0 研究增量。清单用于阻止过度解读和安排后续取证，不批准 Specry 架构、生产 API、全局身份模型、默认失败策略、引用键标准或跨 Spike 集成决策。

## 范围与标记口径

范围包括当前交接表候选契约及其实现、任务 3.11 的证据 ledger，以及任务 3.12 已记录的交接表到 Spike-03 的窄交接场景；不替其他主题建立结论。所有证据引用均为仓库相对路径，行号只用于定位当前工作树内容。

- **已知**：当前代码、既有测试/实验记录或本任务的本地合成探针可以直接支持的反例或差距。“已知”不自动意味着违反当前候选契约，也不意味着已经决定修复。
- **假设**：为解释或延长当前实验而保留、但尚无充分证据支持的主张；不得改述为仓库事实、消费者需求或身份治理决定。
- **待验证**：现有材料不足以回答的问题；每项列出解除缺口所需的新证据，而不是预先选择实现方案。

## 观察结果：已知反例与差距

K01—K06 来自本任务 2026-12-03 的本地合成探针；K07 由当前夹具、测试断言及本任务完整 Spike-10 单测共同支持；K08—K09 来自当前文件复核及既有实验记录。K08 的独立比较 CLI 和 K09 的交接场景没有在本任务重放，不冒充新的运行结果。

| ID | 标记 | 反例或证据缺口 | 观察、来源与结论边界 |
| --- | --- | --- | --- |
| K01 | **已知** | **非空 `source_path` 不等于可定位的仓库相对文件。**候选契约要求路径指向现有文件，但处理器只拒绝 `""`。 | 本次探针把 Spike-03 项来源分别改为一个故意不存在的仓库内路径和合成绝对路径 `/synthetic/outside.json`，两次均返回 2 个交接项且 `diagnostics == []`。这是“路径存在性/相对性已验证”的反例；没有读取合成目标文件。依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:28-34`；`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:14-24`。 |
| K02 | **已知** | **缺少非 ID 必填字段仍可能返回不完整交接项。** | 本次探针从 Spike-03 项删除 `source_id`，处理器返回 2 个交接项且诊断为空，输出中的该项仍缺少 `source_id`。原因是 `.get(field) == ""` 不会把缺失值识别为空字符串。依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:25-34`；`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:14-24,59-60`。这不证明所有缺失字段都有相同行为，K04 是相反结果。 |
| K03 | **已知** | **字段类型约束未被完整执行。** | 本次探针把单项 `handoff_id` 改为数字 `7`，结果仍返回该项、保留数字 ID 且无诊断，反驳“非空检查同时保证字符串类型”的解释。依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:28-34`；`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:14-30,59-60`。单项结果不能外推混合类型多项排序的行为。 |
| K04 | **已知** | **缺失 `handoff_id` 不是稳定诊断，而是未捕获的 `KeyError`。** | 本次探针删除单项 `handoff_id` 后，排序阶段的 `item["handoff_id"]` 抛出 `KeyError('handoff_id')`。依据：`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:26-30,56-60`。该反例说明 K02 不能推广到所有字段，也说明当前失败行为尚未满足统一、可定位诊断的目标；目标来源：`openspec/changes/spike-10-integration-evidence/specs/evidence-based-integration-contracts/spec.md:18-25`。 |
| K05 | **已知** | **稳定诊断排序不等于数组索引的自然数顺序。** | 本次探针在 11 个条目中的索引 2 和 10 制造空来源，实际顺序为 `handoffs[10].source_path`、`handoffs[2].source_path`。依据：`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:49-55`；既有边界说明见 `docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:46-50`。这是当前字符串字典序的已知限制，不伪报为违反该字典序实现；是否需要自然数顺序留待 V04。 |
| K06 | **已知** | **非空 `source_id`、`reference_key` 和 `target_id` 不证明来源对象、引用位置或目标已经解析。** | 本次探针分别把 Spike-03 项的来源 ID 改为不存在的合成 ID、引用键改为 `/tasks/99/flowRefs/0`、目标 ID 改为 `flow.synthetic.missing-target`；三个案例均返回 2 项且诊断为空。处理器没有读取来源或解析字段；任务 3.12 的既有重放则显示目标不匹配要由额外适配层发现。依据：`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`；`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:23-43,76-99`。这反驳的是“交接表无诊断即完成解析”，不是任务 3.12 已记录的适配门控行为。 |
| K07 | **已知** | **原始字符串唯一性不等于规范化后或跨 Spike 的身份唯一性。** | 现有 Unicode 夹具同时包含预组字符 `é` 和组合序列 `é`，当前测试期望两者独立保留并按码点排序；本任务完整 Spike-10 单测中该用例为 `ok`。当前证据：`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-boundary-unicode.json:1-25`；`spikes/spike-10-integration-evidence/tests/test_身份和引用键交接.py:121-162`。这是“当前数组内无重复即可推出全局规范身份”的反例，不是对尚未决定的 Unicode 或跨 Spike 身份政策的否决。 |
| K08 | **已知** | **同一无效输入的两种候选策略会给出不同可用交接表，不能把任一输出单独当作完整事实。** | 既有固定夹具实验记录：整表拒绝会抑制无当前诊断的 sibling；保留无当前诊断记录的策略会返回部分交接表和同一组诊断，但没有独立的完整性标记。当前实现依据：`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:49-60`；`spikes/spike-10-integration-evidence/src/compare_身份和引用键交接.py:17-32`；历史观察：`docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:32-57`。本任务未单独重放比较 CLI，也不据此判定哪种策略更优。 |
| K09 | **已知** | **交接表无诊断、选中引用逐字符串匹配，也不证明整个下游文档有效。** | 任务 3.12 的既有重放中，`handoff-downstream-dangling` 的来源 ID 与目标 ID 核对均为 `true`，但 Spike-03 对另一任务的悬空依赖返回退出码 `1` 和 `dangling_reference`。依据：`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:76-99,101-115`。本任务未重放该场景；它反驳“选中引用匹配即可代表文档整体有效”，不否认已选中的 Task→Flow 引用确实匹配。 |

## 未验证假设

以下条目是明确保留的假设，不是上一节观察结果，也不是已批准需求。

| ID | 标记 | 假设及反证风险 | 当前依据与解除假设所需证据 |
| --- | --- | --- | --- |
| H01 | **假设** | **五字段交接表足以支持证据索引和后续身份交接。**K01、K02、K06 已说明字段存在或非空不能提供路径、完整性或解析保证；即使校验补齐，也仍缺少命名空间、目标类型、修订和生命周期证据。 | 假设来源：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:58-61`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:88-94`。需要 V01—V03、V06—V07 的来源核验、映射和生命周期证据；在此之前不得把字段保留升级为身份兼容。 |
| H02 | **假设** | **把 `reference_key` 作为不透明字符串可以推迟位置语法统一，同时支持后续改名、失效追踪和跨格式交接。**K06 只证明当前处理器不解析，不证明推迟统一没有代价。 | 依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:32-34,58-61`；`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:224-232`。需要 V02 的跨语法、来源变化和迁移案例，不能由字段原值保留推断。 |
| H03 | **假设** | **整表拒绝能避免消费者误读，或保留无当前诊断 sibling 能提高审查效率。**K08 只证明输出不同，不证明任何一种消费者收益或风险。 | 依据：`docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:32-57`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:63-67`。需要 V05 的消费者契约、误读案例和恢复语义，不能由合成输出差异推断。 |
| H04 | **假设** | **接受空交接表、区分 NFC 等价 ID、原始码点排序和诊断位置字符串排序适合长期身份需求。**K05、K07 是当前行为证据，不是跨 Spike 身份或显示规则验证。 | 依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:157-188`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:55-64`。需要 V04、V06 的边界、作用域、改名、拆分/合并及独立裁决。 |
| H05 | **假设** | **来源 ID 和目标 ID 的逐字符串相等足以支持长期身份语义。**任务 3.12 的窄适配只核对当前文件中的一条显式引用，不处理命名空间、Unicode、版本或生命周期。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:38-43,214-231`；`docs/research/spike-05-integration-map/evidence-inventory.md:214-228`。需要 V01、V06 的同名不同实体、异名同实体、规范化及生命周期证据。 |
| H06 | **假设** | **精确 ID 选择、诊断非空即停止、适配不匹配即停止和禁止回退到 sibling 适合未来消费者，且该机械接线具有业务价值。**这些只是任务 3.12 的保守边界。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:21-43,224-232`。需要 V09 的选择失败、消费者判断点、独立处理基线和跨层失败案例；当前任务不执行该扩展实验。 |
| H07 | **假设** | **分栏保留两侧诊断、适配观察、调用状态、退出码和 stderr 足以避免误读，且 Spike-03 的 `0`/`1`/`2` 退出码适合长期跨 Spike 消费。**当前场景没有真实消费者或兼容承诺。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:90-115,224-236`。需要 V09 的跨层失败、消费者解读和独立契约评审；一次成功调用不能建立共同错误 taxonomy。 |
| H08 | **假设** | **固定规模阶梯、逆序输入和统一字段模板足以指导后续规模或性能实验。**既有计数不代表真实分布、最坏情况或性能目标。 | 依据：`spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:11-59`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:30,51-52,64`。需要 V08 先定义测量问题、环境和有依据的数据分布，不能从计数可重复推出性能结论。 |

## 待验证的证据缺口

| ID | 标记 | 缺口 | 解除缺口所需证据与仓库定位 |
| --- | --- | --- | --- |
| V01 | **待验证** | **跨 Spike 身份等价、映射与生命周期。**不同 Spike 中同值或不同值 ID 何时表示同一实体，Flow/Task 与切片/操作是否映射、映射方向和基数，以及 ID 生成、持久化、改名、拆分、合并和迁移规则，尚未裁决。 | 需要双向引用、同名不同实体、异名同实体、改名和拆分/合并等本地合成案例，以及独立身份治理裁决；当前排序和字段保留不能代替。现有线索：`docs/research/spike-05-integration-map/evidence-inventory.md:214-228`；`docs/research/spike-05-integration-map/integration-map.md:176-189`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:39-42`。 |
| V02 | **待验证** | **引用键语义、跨格式位置与目标解析。**`reference_key` 是否需要统一位置语法、目标类型、来源版本或解析状态，JSON Pointer 与数组下标等形式如何互操作，以及技能/平台等外部字符串引用如何解析，尚未确定。 | 需要可定位与不可定位引用、跨格式位置、缺失目标、外部目标和来源变化案例，并明确解析责任与诊断；当前不透明字符串保留和单例 RFC 6901 适配不能代替。依据：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:32-34,58-61`；`spikes/spike-03-decomposer-contract/validator.py:258-292`；`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:38-43,106-115`。 |
| V03 | **待验证** | **来源校验的范围、新鲜度、所有权和安全边界。**K01 只证明当前处理器没有检查；文件存在、仓库相对性、绝对路径、越界路径、内容摘要、行号范围、来源修订和过期状态应由谁检查仍未回答。 | 需要先明确交接处理器、适配器与独立检查流程的责任、诊断位置及失败边界，再用存在、缺失、绝对、越界、来源变化及重跑等本地合成案例验证。依据：`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:43,51-55`；`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:107,113,115`。 |
| V04 | **待验证** | **完整无效输入与诊断排序契约。**K02—K05 展示了缺失字段、错误类型、异常和位置顺序问题，但尚未定义根级错误、空白、全部类型错误、跨记录错误、来源/目标失败的稳定诊断，也未裁决自然数索引顺序。 | 需要逐类输入边界、诊断码/位置/消息、异常是否转换为诊断以及多项排序的精确测试。现有范围：`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:44-53,66-74`；当前实现：`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`。本清单不预选具体修复。 |
| V05 | **待验证** | **失败原子性、部分结果完整性及消费规则。**没有证据决定任一诊断是否阻断整份交接表，也没有定义部分结果如何标记、被谁消费、如何防止被当成完整快照以及如何恢复。 | 需要同一无效输入下的消费者契约、误读风险、完整性标记、根级/跨记录诊断过滤规则和停止/恢复步骤。依据：`docs/research/spike-10-integration-evidence/comparisons/身份和引用键交接.md:32-57`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:63-67`。 |
| V06 | **待验证** | **身份作用域、唯一性与 Unicode 规则。**`handoff_id`、`source_id`、`target_id` 各自的作用域、唯一性边界、大小写、Unicode 规范化、等价 ID 冲突处理及显示排序规则尚未确定；不同 Spike 的局部查重作用域也不一致。 | 需要同/跨作用域同名、NFC 等价、大小写、改名和拆分/合并的本地合成案例，以及身份所有权和映射决策。依据：`spikes/spike-01-yaml-projector/loader.py:128-187`；`spikes/spike-02-path-linter/path_linter.py:59-90`；`spikes/spike-03-decomposer-contract/validator.py:86-114`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:69-79`。 |
| V07 | **待验证** | **来源内容对交接记录的实际支持。**即使路径存在且下游无诊断，也尚无逐条证据证明 `source_id`、`reference_key` 和 `target_id` 准确描述当前来源内容，而非过时、错位、张冠李戴或与来源语义不符。 | 需要对每条交接记录保存并复核精确来源片段/位置、对应夹具和实际解析结果，并构造来源内容变化但路径不变、来源 ID 不匹配、指针移位及目标字符串相同但实体不同的本地合成反例。现有限制：`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:51-61`；`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:76-115,214-220`。该项与 V02 的语法解析、V03 的元数据和新鲜度相关但不等同。 |
| V08 | **待验证** | **规模、分布与性能证据。**既有阶梯只覆盖 1、10、100、1000 条字段完整、ID 唯一且逆序的有效合成交接表；没有耗时、吞吐量、内存、无效大输入、引用解析成本或代表性分布证据。 | 若后续问题确需性能结论，应先定义本地测量环境、指标、原始输出和有依据的合成/获准样本分布，再分别测量整理、校验和解析；不得把 1000 当作上限。依据：`spikes/spike-10-integration-evidence/benchmarks/bench_身份和引用键交接.py:11-59`；`docs/research/spike-10-integration-evidence/findings/身份和引用键交接.md:30,51-52`。本任务未单独重跑或扩展该基准 CLI。 |
| V09 | **待验证** | **交接失败的可诊断性、下游覆盖与责任边界。**精确 ID 未命中或不唯一、读取/解析失败、非支持指针、子进程无法启动、下游 stdout 异常、共同错误 taxonomy 及消费者停止/恢复规则均未形成已验证协议；Spike-03 空诊断也不覆盖完整 Schema、外部技能/平台或跨 Spike 身份。 | 需要选择未命中/不唯一、非法路径、读取失败、指针失败、下游拒绝和进程异常等本地合成案例，记录各层诊断、是否调用下游及责任所有者，并独立界定下游成功/失败的可消费含义。当前只重放了有效上游、上游空目标、目标不匹配和下游悬空依赖：`docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:76-115,214-231`；下游限制见 `docs/research/spike-03-decomposer-contract/validator.md:33-46`。 |

## 本次本地合成探针与复现

2026-12-03 在仓库根目录实际运行以下命令，shell 退出状态为 `0`。脚本只构造内存数据、读取现有有效夹具并调用当前函数；`python -B` 避免新增字节码。脚本捕获并记录单例异常，因此退出状态 `0` 不表示所有输入有效，也不表示测试套件通过。

```sh
python -B - <<'PY'
import copy
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
module = importlib.import_module("身份和引用键交接")
document = json.loads(Path("spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json").read_text(encoding="utf-8"))
handoff_id = "spike-03.task-to-flow"
base = next(item for item in document["handoffs"] if item["handoff_id"] == handoff_id)

def selected(candidate):
    return next(item for item in candidate["handoffs"] if item["handoff_id"] == handoff_id)

def summarize(result):
    return {
        "returned_handoff_count": len(result["handoffs"]),
        "diagnostics": result["diagnostics"],
    }

cases = {}
for name, source_path in {
    "missing_source_file": "docs/research/spike-10-integration-evidence/__synthetic_missing__.md",
    "absolute_source_path": "/synthetic/outside.json",
}.items():
    candidate = copy.deepcopy(document)
    selected(candidate)["source_path"] = source_path
    cases[name] = summarize(module.build_handoff_table(candidate))

candidate = copy.deepcopy(document)
selected(candidate).pop("source_id")
result = module.build_handoff_table(candidate)
cases["missing_required_field"] = {
    **summarize(result),
    "source_id_present": "source_id" in next(item for item in result["handoffs"] if item["handoff_id"] == handoff_id),
}

candidate = copy.deepcopy(base)
candidate["handoff_id"] = 7
result = module.build_handoff_table({"handoffs": [candidate]})
cases["non_string_handoff_id"] = {
    **summarize(result),
    "returned_handoff_id": result["handoffs"][0]["handoff_id"],
}

candidate = copy.deepcopy(base)
candidate.pop("handoff_id")
try:
    module.build_handoff_table({"handoffs": [candidate]})
    cases["missing_handoff_id"] = {"returned": True}
except Exception as error:
    cases["missing_handoff_id"] = {"exception": type(error).__name__, "message": str(error)}

for name, changes in {
    "source_id_mismatch": {"source_id": "task.synthetic.missing-source"},
    "unresolvable_reference_key": {"reference_key": "/tasks/99/flowRefs/0"},
    "target_id_mismatch": {"target_id": "flow.synthetic.missing-target"},
}.items():
    candidate = copy.deepcopy(document)
    selected(candidate).update(changes)
    cases[name] = summarize(module.build_handoff_table(candidate))

entries = []
for index in range(11):
    item = copy.deepcopy(base)
    item["handoff_id"] = f"synthetic.handoff.{index:02d}"
    if index in (2, 10):
        item["source_path"] = ""
    entries.append(item)
result = module.build_handoff_table({"handoffs": entries})
cases["diagnostic_location_order"] = [diagnostic["location"] for diagnostic in result["diagnostics"]]
print(json.dumps(cases, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际输出支持 K01—K06：不存在来源和绝对路径案例均为 `returned_handoff_count: 2`、`diagnostics: []`；缺失 `source_id` 案例返回 2 项、诊断为空且 `source_id_present: false`；数字 ID 案例返回 1 项、`returned_handoff_id: 7` 且诊断为空；`missing_handoff_id` 记录为 `KeyError`；三个来源/引用/目标变体均返回 2 项且无诊断；顺序案例的两个位置依次为索引 10、索引 2。该输出没有证明其他输入会安全接受或拒绝，也没有让处理器读取来源文件。

## 本次完整单测观察

本任务另在仓库根目录实际运行：

```sh
python -B -m unittest discover -s spikes/spike-10-integration-evidence/tests -v
```

实际结果为 `Ran 53 tests in 0.489s`、`OK`，53 项测试全部通过，命令退出状态为 `0`。该结果只说明当前 Spike-10 测试断言通过，不表示 K01—K09 的反例或 V01—V09 的缺口已解决；报告耗时也不是交接处理性能指标。测试只使用本地合成数据，未调用外部模型、付费 API 或公网服务。

## 限制

- 本任务只新增本清单，没有新增或修改原型、夹具或单元测试；没有重跑 Spike-01 至 Spike-05 的测试，也没有单独重放任务 3.8 的比较 CLI、任务 3.9 的基准 CLI或任务 3.12 的跨 Spike 场景。既有实验结果均保留其历史记录身份。
- 探针以单项或双项输入为主，顺序案例只有 11 项；Unicode 和策略差异来自既有小型夹具与记录。它们不能代表真实项目分布、误报率、诊断易用性、性能、安全性、身份解析能力或长期兼容性。
- “已知”只表示对应窄行为或差距可定位。K05、K07、K08、K09 包含当前明确选择、有意并存的实验行为或已记录的下游边界，不能一概称为实现错误；是否改变行为分别留在 V04—V06、V05 和 V09。
- 本清单没有建立自动引用完整性检查、内容摘要或过期检测。文件可定位不证明内容真实、新鲜、完整或支持交接记录中的全部描述；这些检查属于后续独立任务，不在此预先宣称完成。
- 全部新增运行输入均为本地合成数据；未调用外部模型、付费 API 或公网服务，未读取探针中故意不存在或仓库外的合成路径。

## 有边界的探索性结论

当前材料足以反驳五类过度解释：把现有处理器当作完整契约校验器、把非空 ID/引用字段当作来源或目标解析证明、把原始 ID 唯一或确定性排序当作跨 Spike 身份兼容证明、把选中引用匹配或一次下游 `pass` 当作完整文档正确性证明、把任一失败呈现策略当作已验证的消费者最佳方案。它们不足以决定全局身份模型、引用键标准、校验应落在哪一层、选择哪种失败策略或共同错误协议，也不构成 Specry 架构批准；V01—V09 均保持未决，只有对应新证据和独立评审出现后才能更新状态。
