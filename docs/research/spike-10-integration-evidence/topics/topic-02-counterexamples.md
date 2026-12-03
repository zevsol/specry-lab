# Topic 02 反例与证据缺口清单：数据格式选择矩阵

> 本文只完成 Spike-10 任务 2.13，是“数据格式选择矩阵”的可替换 Phase-0 研究增量。清单用于阻止过度解读和安排后续取证，不选择默认数据格式，也不批准 Specry 架构、生产 API、失败策略、跨 Spike 身份规则或集成决策。

## 范围与标记口径

范围包括当前矩阵候选契约及其实现、任务 2.11 的证据 ledger，以及任务 2.12 已记录的矩阵到 Spike-03 的窄交接场景；不替其他主题建立结论。所有证据引用均为仓库相对路径，行号只用于定位当前工作树内容。

- **已知**：当前代码、既有测试/实验记录或本任务的本地合成探针可以直接支持的反例或差距。“已知”不自动意味着违反当前候选契约，也不意味着已经决定修复。
- **假设**：为解释或延长当前实验而保留、但尚无充分证据支持的主张；不得改述为仓库事实、消费者需求或格式选择决定。
- **待验证**：现有材料不足以回答的问题；每项列出解除缺口所需的新证据，而不是预先选择实现方案。

## 观察结果：已知反例与差距

K01—K05 来自本任务 2026-12-03 的本地合成探针；K06—K08 来自当前文件复核及既有测试/实验记录，本任务没有把这些历史记录冒充为新的测试通过结果。

| ID | 标记 | 反例或证据缺口 | 观察、来源与结论边界 |
| --- | --- | --- | --- |
| K01 | **已知** | **非空 `source_path` 不等于可定位的仓库相对文件。**候选契约要求路径指向存在的仓库相对文件，但处理器只拒绝 `""`。 | 本次探针把 `json` 项来源分别改为一个故意不存在的仓库内路径和合成绝对路径 `/synthetic/outside.json`，两次均返回 2 个格式项且 `diagnostics == []`。这是“路径存在性/相对性已验证”的反例；没有读取合成目标文件。依据：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:27-32`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:13-23`。 |
| K02 | **已知** | **缺少非 ID 必填字段仍可能返回不完整格式项。** | 本次探针从 `json` 项删除 `input_contract`，处理器返回 2 个格式项且诊断为空，输出中的该项仍缺少 `input_contract`。原因是 `.get(field) == ""` 不会把缺失值识别为空字符串。依据：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:24-32`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:13-23,58-59`。这不证明所有缺失字段都有相同行为，K04 是相反结果。 |
| K03 | **已知** | **字段类型约束未被完整执行。** | 本次探针把单项 `format_id` 改为数字 `7`，结果仍返回该项、保留数字 ID 且无诊断，反驳“非空检查同时保证字符串类型”的解释。依据：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:27-32`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:13-30,58-59`。单项结果不能外推混合类型多项排序的行为。 |
| K04 | **已知** | **缺失 `format_id` 不是稳定诊断，而是未捕获的 `KeyError`。** | 本次探针删除单项 `format_id` 后，排序阶段的 `item["format_id"]` 抛出 `KeyError('format_id')`。依据：`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:25-30,55-59`。该反例说明 K02 不能推广到所有字段，也说明当前失败行为尚未满足统一、可定位诊断的目标；目标来源：`openspec/changes/spike-10-integration-evidence/specs/evidence-based-integration-contracts/spec.md:18-25`。 |
| K05 | **已知** | **稳定诊断排序不等于数组索引的自然数顺序。** | 本次探针在 11 个条目中的索引 2 和 10 制造空来源，实际顺序为 `formats[10].source_path`、`formats[2].source_path`。依据：`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:48-54`；既有边界说明见 `docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:47-50`。这是当前字符串字典序的已知限制，不伪报为违反该字典序实现；是否需要自然数顺序留待 V03。 |
| K06 | **已知** | **原始字符串唯一性不等于规范化后或跨 Spike 的格式身份唯一性。** | 现有 Unicode 夹具同时包含预组字符 `é` 和组合序列 `é`，当前测试期望两者独立保留并按码点排序。当前证据：`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-boundary-unicode.json:1-22`；`spikes/spike-10-integration-evidence/tests/test_数据格式选择矩阵.py:121-159`。这是“当前数组内无重复即可推出全局规范身份”的反例，不是对尚未决定的 Unicode 或格式版本政策的否决。 |
| K07 | **已知** | **同一无效输入的两种候选策略会给出不同可用矩阵，不能把任一输出单独当作完整事实。** | 既有固定夹具实验记录：整矩阵拒绝会抑制有效 sibling；保留无诊断条目的策略会返回部分矩阵和同一组诊断，但没有独立的完整性标记。当前实现依据：`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:48-59`；`spikes/spike-10-integration-evidence/src/compare_数据格式选择矩阵.py:17-32`；历史观察：`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:32-56`。本任务未重跑该实验，也不据此判定哪种策略更优。 |
| K08 | **已知** | **矩阵无诊断不证明来源内容满足下游契约，也不证明自然语言输入输出摘要成立。** | 任务 2.12 的既有重放记录中，两个由有效矩阵派生的案例保持矩阵诊断为空和原摘要不变，但 Spike-03 分别因悬空引用返回退出码 `1`、因 malformed JSON 返回退出码 `2`；有效案例的 CLI 输出也只有诊断，不包含用于验证 `output_contract` 的拆解文档。依据：`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:59-68,74-97,106-112`；`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`。本任务未重跑这些交接案例；它们反驳的是“矩阵通过即可证明内容或摘要”，不是 Spike-03 自身的已记录诊断行为。 |

## 未验证假设

以下条目是明确保留的假设，不是上一节观察结果，也不是已批准需求。

| ID | 标记 | 假设及反证风险 | 当前依据与解除假设所需证据 |
| --- | --- | --- | --- |
| H01 | **假设** | **仅凭来源路径、自然语言输入输出摘要和排序后的 `format_id` 足以支持格式选择。**K01、K02、K08 已说明字段存在或矩阵无诊断不能提供路径、完整性或内容语义保证；即使校验补齐，也仍缺少跨格式与新鲜度证据。 | 假设来源：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-49`；`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:80-85`。需要 V01、V06、V07 的往返、重跑和来源核验证据；在此之前不得把矩阵项升级为格式推荐。 |
| H02 | **假设** | **整矩阵拒绝能避免消费者误读，或保留有效 sibling 能提高审查效率。**K07 只证明输出不同，不证明任何一种消费者收益或风险。 | 依据：`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:41-56`；`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:198-205`。需要 V04 的消费者契约、误读案例和恢复语义，不能由合成输出差异推断。 |
| H03 | **假设** | **接受空矩阵、区分 NFC 等价 ID、原始码点排序和诊断位置字符串排序适合长期需求。**K05、K06 是当前行为证据，不是跨 Spike 身份或诊断规则验证。 | 依据：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:113-144`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:54-63`。需要 V03、V05 的边界、作用域、版本、改名及独立裁决。 |
| H04 | **假设** | **把矩阵 `source_path` 直接适配为 Spike-03 文件参数具有超出机械接线的业务价值，且精确选择 `format_id == "json"`、诊断非空即停止和禁止回退适合未来消费者。**这些只是当前场景的保守边界。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:21-40,198-205`。需要有边界的本地目标任务、独立处理基线、选择失败案例和消费者判断点；当前任务不执行该扩展实验。 |
| H05 | **假设** | **分栏保留矩阵与 Spike-03 诊断、调用状态、退出码和 stderr 足以避免误读，且 Spike-03 的 `0`/`1`/`2` 退出码适合长期跨 Spike 消费。**当前场景没有真实消费者或兼容承诺。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:86-112,198-205`。需要 V09 的跨层失败、消费者解读和独立契约评审；一次成功调用不能建立共同错误 taxonomy。 |
| H06 | **假设** | **固定规模阶梯、逆序输入和统一字段模板足以指导后续规模或性能实验。**既有计数不代表真实分布、最坏情况或性能目标。 | 依据：`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:76-99`；`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:80-85`。需要 V08 先定义测量问题、环境和有依据的数据分布，不能从计数可重复推出性能结论。 |

## 待验证的证据缺口

| ID | 标记 | 缺口 | 解除缺口所需证据与仓库定位 |
| --- | --- | --- | --- |
| V01 | **待验证** | **默认格式与跨格式往返语义。**是否需要默认交换格式，以及同一语义载荷跨 JSON、YAML 或纯数据边界时必须保留哪些字段、注释、键顺序、显式 ID、未决状态、Unicode、数值精度和诊断位置，尚未确定。 | 需要同一语义载荷的本地合成往返对照、明确保留规则和独立格式决策；当前排序结果不能代替。现有线索：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-49`；`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:65-73`。 |
| V02 | **待验证** | **来源校验的范围、所有权和安全边界。**K01 只证明当前处理器没有检查；文件存在、仓库相对性、绝对路径、越界路径、行号范围和内容摘要应由谁检查仍未回答。 | 需要先明确矩阵处理器与独立检查流程的责任、诊断位置及失败边界，再用存在、缺失、绝对、越界和行号越界的本地合成案例验证。依据：`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:39-44,49-59`；`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:99-112`。 |
| V03 | **待验证** | **完整无效输入与排序契约。**K02—K05 展示了缺失字段、错误类型、异常和位置顺序问题，但尚未定义根级错误、空白、全部类型错误、跨项错误的稳定诊断，也未裁决自然数索引顺序。 | 需要逐类输入边界、诊断码/位置/消息、异常是否转换为诊断以及多项排序的精确测试。现有范围：`docs/research/spike-10-integration-evidence/findings/数据格式选择矩阵.md:45-50,65-73`；当前实现：`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`。本清单不预选具体修复。 |
| V04 | **待验证** | **失败原子性、部分结果完整性及消费规则。**没有证据决定任一诊断是否阻断整份矩阵，也没有定义部分结果如何标记、被谁消费以及如何恢复。 | 需要同一无效输入下的消费者契约、误读风险、完整性标记、停止/恢复步骤和责任边界。依据：`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:32-56`；`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:99-112,198-205`。 |
| V05 | **待验证** | **跨作用域格式身份、版本与生命周期。**当前矩阵唯一性不能回答同名、大小写、Unicode 规范化、格式版本、改名、拆分/合并及持久化问题。 | 需要同/跨作用域同名、NFC 等价、版本、改名和拆分/合并的本地合成案例，以及身份所有权和映射决策。依据：`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:39-45,67-71`；`docs/research/spike-05-integration-map/findings.md:138-140,160-168`。 |
| V06 | **待验证** | **证据新鲜度与过期规则。**无法从现有矩阵项判断来源修订、观察时间、精确命令、退出状态、重跑结果及来源变化后的过期状态。 | 需要会过期、重跑成功、重跑失败的本地合成案例，以及字段所有权和升级门槛的独立裁决。现有线索：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:43-56`；`docs/research/spike-05-integration-map/findings.md:146-158`；复现上下文要求见 `openspec/changes/spike-10-integration-evidence/specs/evidence-based-integration-contracts/spec.md:9-16`。 |
| V07 | **待验证** | **来源内容对格式描述的实际支持。**即使文件路径存在且下游无诊断，也尚无逐条证据证明 `input_contract`、`output_contract` 和 `format_id` 准确摘述来源内容及处理能力，而非过时、过宽或与来源语义不符。 | 需要对每个矩阵项保存并复核精确来源片段/行号、对应夹具和实际命令结果，并构造来源内容变化但路径不变、元数据与内容不符的本地合成反例。现有限制：`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:51-56`；`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:74-97,106-112`。该项与 V01 的跨格式语义、V06 的元数据缺口相关但不等同。 |
| V08 | **待验证** | **规模、分布与性能证据。**既有阶梯只覆盖 1、10、100、1000 条字段完整、ID 唯一且逆序的有效合成矩阵；没有耗时、吞吐量、内存、无效大输入或代表性分布证据。 | 若后续问题确需性能结论，应先定义本地测量环境、指标、原始输出和有依据的合成/获准样本分布，再分别测量有效与无效输入；不得把 1000 当作上限。依据：`spikes/spike-10-integration-evidence/benchmarks/bench_数据格式选择矩阵.py:11-55`；`docs/research/spike-10-integration-evidence/comparisons/数据格式选择矩阵.md:76-99`。本任务未重跑或扩展该基准。 |
| V09 | **待验证** | **交接失败的可诊断性、格式选择与责任边界。**精确 ID 未命中或不唯一时没有稳定场景诊断；YAML 误投、读取失败、子进程无法启动、下游 stdout 异常、共同错误 taxonomy 及消费者停止/恢复规则均未形成已验证协议。 | 需要选择未命中/不唯一、非法路径、YAML 误投、读取失败、下游拒绝和进程异常等本地合成案例，记录各层诊断、是否调用下游及责任所有者；是否需要恢复流程应另行裁决。当前只重放了有效上游、上游空来源及两种下游内容失败：`docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:59-68,99-112,185-205`。 |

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
module = importlib.import_module("数据格式选择矩阵")
document = json.loads(Path("spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json").read_text(encoding="utf-8"))
base = next(item for item in document["formats"] if item["format_id"] == "json")

cases = {}
for name, source_path in {
    "missing_source_file": "docs/research/spike-10-integration-evidence/__synthetic_missing__.md",
    "absolute_source_path": "/synthetic/outside.json",
}.items():
    candidate = copy.deepcopy(document)
    selected = next(item for item in candidate["formats"] if item["format_id"] == "json")
    selected["source_path"] = source_path
    result = module.build_matrix(candidate)
    cases[name] = {
        "returned_format_count": len(result["formats"]),
        "diagnostics": result["diagnostics"],
    }

candidate = copy.deepcopy(document)
selected = next(item for item in candidate["formats"] if item["format_id"] == "json")
selected.pop("input_contract")
result = module.build_matrix(candidate)
cases["missing_required_field"] = {
    "returned_format_count": len(result["formats"]),
    "diagnostics": result["diagnostics"],
    "input_contract_preserved": "input_contract" in result["formats"][0],
}

candidate = copy.deepcopy(base)
candidate["format_id"] = 7
result = module.build_matrix({"formats": [candidate]})
cases["non_string_format_id"] = {
    "returned_format_count": len(result["formats"]),
    "returned_format_id": result["formats"][0]["format_id"],
    "diagnostics": result["diagnostics"],
}

candidate = copy.deepcopy(base)
candidate.pop("format_id")
try:
    module.build_matrix({"formats": [candidate]})
    cases["missing_format_id"] = {"returned": True}
except Exception as error:
    cases["missing_format_id"] = {"exception": type(error).__name__, "message": str(error)}

entries = []
for index in range(11):
    item = copy.deepcopy(base)
    item["format_id"] = f"synthetic.format.{index:02d}"
    if index in (2, 10):
        item["source_path"] = ""
    entries.append(item)
result = module.build_matrix({"formats": entries})
cases["diagnostic_location_order"] = [d["location"] for d in result["diagnostics"]]
print(json.dumps(cases, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际输出支持 K01—K05：不存在来源和绝对路径案例均为 `returned_format_count: 2`、`diagnostics: []`；缺失 `input_contract` 案例返回 2 项、诊断为空且 `input_contract_preserved: false`；数字 ID 案例返回 1 项、`returned_format_id: 7` 且诊断为空；`missing_format_id` 记录为 `KeyError`；顺序案例的两个位置依次为索引 10、索引 2。该输出没有证明其他输入会安全接受或拒绝。

## 限制

- 本任务只做当前工作树复核和上述本地合成探针，没有新增或修改原型、夹具、单元测试，也没有重跑 Spike-01 至 Spike-05、任务 2.8 的比较、任务 2.9 的基准、任务 2.12 的交接或 Spike-10 单元测试。既有实验结果均保留其历史记录身份。
- 探针以单项或双项输入为主，顺序案例只有 11 项；Unicode、策略差异和交接结果来自既有小型夹具与记录。它们不能代表真实项目分布、误报率、诊断易用性、性能、安全性、格式转换能力或长期兼容性。
- “已知”只表示对应窄行为或差距可定位。K05、K06、K07、K08 包含当前明确选择、有意并存的实验行为或已记录的下游边界，不能一概称为实现错误；是否改变行为分别留在 V03、V05、V04、V07 和 V09。
- 本清单没有自动引用完整性检查、内容摘要或过期检测。文件可定位不证明内容真实、新鲜、完整或支持矩阵中的全部描述。
- 全部新增运行输入均为本地合成数据；未调用外部模型、付费 API 或公网服务，未读取探针中故意不存在或仓库外的合成路径。

## 有边界的探索性结论

当前材料足以反驳四类过度解释：把现有处理器当作完整契约校验器、把原始 ID 唯一或确定性排序当作跨 Spike 身份/格式选择证明、把矩阵无诊断或一次交接 `pass` 当作来源内容与摘要成立证明、把任一失败呈现策略当作已验证的消费者最佳方案。它们不足以决定默认格式、校验应落在哪一层、选择哪种身份或失败策略，也不构成 Specry 架构批准；V01—V09 均保持未决，只有对应新证据和独立评审出现后才能更新状态。
