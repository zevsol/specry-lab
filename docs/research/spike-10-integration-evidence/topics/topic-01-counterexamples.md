# Topic 01 反例与证据缺口清单：能力与证据目录

> 本文只完成 Spike-10 任务 1.13，是“能力与证据目录”的可替换 Phase-0 研究增量。清单用于阻止过度解读和安排后续取证，不批准 Specry 架构、生产 API、跨 Spike 身份规则、失败策略或集成决策。

## 范围与标记口径

范围包括当前目录候选契约及其实现，以及任务 1.12 已记录的目录到 Spike-02 的窄交接场景；不替其他主题建立结论。所有引用均为仓库相对路径，行号只用于定位当前工作树内容。

- **已知**：当前代码、既有测试/实验记录或本任务的本地合成探针可以直接支持的反例或差距。“已知”不自动意味着违反当前候选契约，也不意味着已经决定修复。
- **假设**：为解释或延长当前实验而保留、但尚无充分证据支持的主张；不得改述为仓库事实或消费者需求。
- **待验证**：现有材料不足以回答的问题；每项列出解除缺口所需的新证据，而不是预先选择实现方案。

## 观察结果：已知反例与差距

K01—K06 来自本任务 2026-12-03 的本地合成探针；K07—K08 来自当前文件复核及既有测试/实验记录，本任务没有把这些历史记录冒充为新的测试通过结果。

| ID | 标记 | 反例或证据缺口 | 观察、来源与结论边界 |
| --- | --- | --- | --- |
| K01 | **已知** | **非空 `source_path` 不等于可定位的仓库相对文件。**候选契约要求路径指向存在的仓库相对文件，但处理器只拒绝 `""`。 | 本次探针把单项来源分别改为一个故意不存在的仓库内路径和合成绝对路径 `/synthetic/outside.md`，两次均返回 1 个目录项且 `diagnostics == []`。这是“路径存在性/相对性已验证”的反例；没有读取合成目标文件。依据：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:27-31`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24,56-62`。 |
| K02 | **已知** | **非法 `evidence_status` 可以无诊断通过。** | 本次探针使用 `evidence_status: "stale"`，结果保留该目录项且诊断为空，反驳“当前实现已经执行 `observed`/`proposed` 枚举约束”的解释。契约与实现来源：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:32-34`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24`。长期应拒绝还是扩展枚举仍属 V03，不由该反例裁决。 |
| K03 | **已知** | **缺少非 ID 必填字段仍可能返回目录项。** | 本次探针从单项中删除 `input_contract`，处理器返回该不完整项且 `diagnostics == []`。原因是 `.get(field) == ""` 不会把缺失值识别为空字符串。依据：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:24-34`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24,59-62`。这不证明所有缺失字段都有相同行为，K05 是相反结果。 |
| K04 | **已知** | **字段类型约束未被完整执行。** | 本次探针把单项 `capability_id` 改为数字 `7`，结果仍返回 1 个目录项且无诊断，反驳“非空检查同时保证字符串类型”的解释。依据：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:27-34`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-24,26-30,59-62`。单项结果不能外推多项混合类型排序的行为。 |
| K05 | **已知** | **缺失 `capability_id` 不是稳定诊断，而是未捕获的 `KeyError`。** | 本次探针删除单项 `capability_id` 后，排序阶段的 `capability["capability_id"]` 抛出 `KeyError('capability_id')`。依据：`spikes/spike-10-integration-evidence/src/能力与证据目录.py:26-30,59-61`。该反例说明 K03 不能推广到所有字段，也说明当前失败行为尚未满足统一、可定位诊断的目标；目标来源：`openspec/changes/spike-10-integration-evidence/specs/evidence-based-integration-contracts/spec.md:18-25`。 |
| K06 | **已知** | **稳定诊断排序不等于数组索引的自然数顺序。** | 本次探针在 11 个条目中的索引 2 和 10 制造空来源，实际顺序为 `capabilities[10].source_path`、`capabilities[2].source_path`。依据：`spikes/spike-10-integration-evidence/src/能力与证据目录.py:49-55`；既有边界说明见 `docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:46-49`。这是当前明确采用字符串字典序的已知限制，不伪报为违反该字典序契约；是否需要自然数顺序留待 V03。 |
| K07 | **已知** | **原始字符串唯一性不等于规范化后或跨 Spike 的身份唯一性。** | 现有 Unicode 夹具同时包含预组字符 `é` 和组合序列 `é`，当前测试期望两者独立保留并按码点排序；既有结果记录见 `docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:28`。当前证据：`spikes/spike-10-integration-evidence/fixtures/能力与证据目录-boundary-unicode.json:3-22`；`spikes/spike-10-integration-evidence/tests/test_能力与证据目录.py:114-155`。这是“当前数组内无重复即可推出全局规范身份”的反例，不是对尚未决定的 Unicode 政策的否决。 |
| K08 | **已知** | **同一无效输入的两种候选策略会给出不同可用目录，不能把任一输出单独当作完整事实。** | 既有固定夹具实验记录：整目录拒绝会抑制有效 sibling；保留无诊断条目的策略会返回部分目录和同一组诊断，但没有独立的完整性标记。当前实现依据：`spikes/spike-10-integration-evidence/src/能力与证据目录.py:56-62`；`spikes/spike-10-integration-evidence/src/compare_能力与证据目录.py:17-32`；历史观察：`docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:32-43`。本任务未重跑该实验，也不据此判定哪种策略更优。 |

## 未验证假设

以下条目是明确保留的假设，不是上一节观察结果，也不是已批准需求。

| ID | 标记 | 假设及反证风险 | 当前依据与解除假设所需证据 |
| --- | --- | --- | --- |
| H01 | **假设** | **仅凭 `source_path` 和 `evidence_status` 足以支持集成判断。**K01、K02 已说明字段存在或非空不能提供路径/状态保证；即使校验补齐，也仍缺少新鲜度和内容适用性证据。 | 假设来源：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:43-56`；`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:77-81`。需要 V01、V02 的修订、重跑和来源核验证据；在此之前不得把 `observed` 升级为“当前有效”。 |
| H02 | **假设** | **整目录拒绝能避免消费者误读，或保留有效 sibling 能提高审查效率。**K08 只证明输出不同，不证明任何一种消费者收益或风险。 | 依据：`docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:45-56`；`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:77-81`。需要 V04 的消费者契约、误读案例和恢复语义，不能由合成输出差异推断。 |
| H03 | **假设** | **接受 NFC 等价 ID、原始码点排序和当前数组内唯一性适合长期身份需求。**K07 是当前行为证据，不是跨 Spike 身份规则的验证。 | 依据：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:177-183`；`docs/research/spike-05-integration-map/evidence-inventory.md:214-228`。需要 V05 的作用域、改名、拆分/合并和 Unicode 案例及独立裁决。 |
| H04 | **假设** | **把目录 `source_path` 适配为 Spike-02 `LintEntry.path` 具有超出机械接线的业务价值。**当前场景的路径实际指向研究文档，机械 `pass` 不证明该命名检查对能力目录有语义价值。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:19-37,152-166`。需要有边界的本地目标任务、独立处理基线和人工判断点；当前任务不执行该扩展实验。 |
| H05 | **假设** | **分栏保留目录与 Spike-02 诊断足以避免误读，且“诊断非空即停止、精确 ID 未命中即停止”适合未来消费者。**这些只是当前场景的保守边界。 | 依据：`docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:94-104,160-166`。需要 V06 的未命中、跨层失败和消费者解读案例；不得从一次成功调用推断长期门控或错误 taxonomy。 |

## 待验证的证据缺口

| ID | 标记 | 缺口 | 解除缺口所需证据与仓库定位 |
| --- | --- | --- | --- |
| V01 | **待验证** | **证据新鲜度与过期规则。**无法从现有目录项判断来源修订、观察时间、精确命令、退出状态、重跑结果及来源变化后的过期状态。 | 需要会过期、重跑成功、重跑失败的本地合成案例，以及字段所有权和升级门槛的独立裁决。现有线索：`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:34-42`；`docs/research/spike-05-integration-map/findings.md:146-158`；复现上下文要求见 `openspec/changes/spike-10-integration-evidence/specs/evidence-based-integration-contracts/spec.md:9-16`。 |
| V02 | **待验证** | **来源校验的范围、所有权和安全边界。**K01 只证明当前处理器没有检查；文件存在、仓库相对性、绝对路径、越界路径、行号范围和内容摘要应由谁检查仍未回答。 | 需要先明确目录处理器与独立检查流程的责任、诊断位置及失败边界，再用存在、缺失、绝对、越界和行号越界的本地合成案例验证。依据：`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:38-42,46-50`；`docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:94-104`。 |
| V03 | **待验证** | **完整无效输入与排序契约。**K02—K06 展示了非法枚举、缺失字段、错误类型、异常和位置顺序问题，但尚未定义根级错误、空白、全部类型错误、跨项错误的稳定诊断，也未裁决自然数索引顺序。 | 需要逐类输入边界、诊断码/位置/消息、异常是否转换为诊断以及多项排序的精确测试。现有范围：`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-51,64-71`；当前实现：`spikes/spike-10-integration-evidence/src/能力与证据目录.py:10-62`。本清单不预选具体修复。 |
| V04 | **待验证** | **失败原子性、部分结果完整性及消费规则。**没有证据决定任一诊断是否阻断整份目录，也没有定义部分结果如何标记、被谁消费以及如何恢复。 | 需要同一无效输入下的消费者契约、误读风险、完整性标记、停止/恢复步骤和责任边界。依据：`docs/research/spike-10-integration-evidence/comparisons/能力与证据目录.md:32-56`；`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:58-62`。 |
| V05 | **待验证** | **跨作用域身份与生命周期。**当前目录唯一性不能回答同名、大小写、Unicode 规范化、改名、拆分/合并、持久化及目录 ID 到 Spike-02 `identifier` 的映射。 | 需要同/跨作用域同名、NFC 等价、改名和拆分/合并的本地合成案例，以及身份所有权和映射决策。依据：`docs/research/spike-05-integration-map/findings.md:138-140,160-168`；`docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:160-166`。 |
| V06 | **待验证** | **交接失败的可诊断性与责任边界。**精确 ID 未命中时没有稳定场景诊断；独立合成的 `SK-01` 没有通用身份来源；下游拒绝、人工复核与上游证据状态之间也没有已验证的恢复或聚合协议。 | 需要未命中、非法路径、下游 `reject`/`ambiguous` 和重试/停止案例，记录各层诊断、是否调用下游及责任所有者。当前只重放了有效上游和三种下游配置：`docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:76-104,106-170`。 |
| V07 | **待验证** | **来源内容对目录描述的实际支持。**即使文件路径存在，也尚无逐条证据证明 `input_contract`、`output_contract` 和 `evidence_status` 仍准确摘述来源，而非过时、过宽或与来源语义不符。 | 需要对每个目录项保存并复核精确来源片段/行号、对应夹具和实际命令结果，并构造来源内容变化但路径不变的本地合成反例。现有限制：`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:51-56`；`docs/research/spike-10-integration-evidence/findings/能力与证据目录.md:44-50`。该项与 V01 的元数据缺口、V02 的路径缺口相关但不等同。 |
| V08 | **待验证** | **规模、分布与性能证据。**既有阶梯只覆盖 1、10、100、1000 条字段完整、ID 唯一且逆序的有效合成目录；没有耗时、吞吐量、内存、无效大输入或代表性分布证据。 | 若后续问题确需性能结论，应先定义本地测量环境、指标、原始输出和有依据的合成/获准样本分布，再分别测量有效与无效输入；不得把 1000 当作上限。依据：`spikes/spike-10-integration-evidence/benchmarks/bench_能力与证据目录.py:11-60`；`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:202-226`。本任务未重跑或扩展该基准。 |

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
module = importlib.import_module("能力与证据目录")
base = json.loads(Path("spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json").read_text(encoding="utf-8"))["capabilities"][0]

cases = {}
for name, mutate in {
    "missing_source_file": lambda item: item.update(source_path="docs/research/spike-10-integration-evidence/__synthetic_missing__.md"),
    "absolute_source_path": lambda item: item.update(source_path="/synthetic/outside.md"),
    "illegal_evidence_status": lambda item: item.update(evidence_status="stale"),
    "missing_required_field": lambda item: item.pop("input_contract"),
    "non_string_capability_id": lambda item: item.update(capability_id=7),
}.items():
    item = copy.deepcopy(base)
    mutate(item)
    try:
        result = module.build_catalog({"capabilities": [item]})
        cases[name] = {
            "returned_capability_count": len(result["capabilities"]),
            "diagnostics": result["diagnostics"],
        }
    except Exception as error:
        cases[name] = {"exception": type(error).__name__, "message": str(error)}

item = copy.deepcopy(base)
item.pop("capability_id")
try:
    module.build_catalog({"capabilities": [item]})
    cases["missing_capability_id"] = {"returned": True}
except Exception as error:
    cases["missing_capability_id"] = {"exception": type(error).__name__, "message": str(error)}

entries = []
for index in range(11):
    item = copy.deepcopy(base)
    item["capability_id"] = f"synthetic.{index:02d}"
    if index in (2, 10):
        item["source_path"] = ""
    entries.append(item)
result = module.build_catalog({"capabilities": entries})
cases["diagnostic_location_order"] = [d["location"] for d in result["diagnostics"]]
print(json.dumps(cases, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际输出支持 K01—K06：除 `missing_capability_id` 记录为 `KeyError` 外，其余五个单项案例均为 `returned_capability_count: 1` 和 `diagnostics: []`；顺序案例的两个位置依次为索引 10、索引 2。该输出没有证明其他输入会安全接受或拒绝。

## 限制

- 本任务只做当前工作树复核和上述本地合成探针，没有新增或修改原型、夹具、单元测试，也没有重跑 Spike-01 至 Spike-05、任务 1.8 的比较、任务 1.9 的基准或 Spike-10 单元测试。既有实验结果均保留其历史记录身份。
- 探针以单项输入为主，顺序案例只有 11 项；Unicode 和策略差异来自既有小型夹具。它们不能代表真实项目分布、误报率、诊断易用性、性能、安全性或长期兼容性。
- “已知”只表示对应窄行为或差距可定位。K06、K07、K08 包含当前明确选择或有意并存的实验行为，不能一概称为实现错误；是否改变行为分别留在 V03、V05、V04。
- 本清单没有自动引用完整性检查、内容摘要或过期检测。文件可定位不证明内容真实、新鲜、完整或支持目录中的全部描述。
- 全部新增运行输入均为本地合成数据；未调用外部模型、付费 API 或公网服务，未读取探针中故意不存在或仓库外的合成路径。

## 有边界的探索性结论

当前材料足以反驳三类过度解释：把现有处理器当作完整契约校验器、把原始 ID 唯一或一次交接 `pass` 当作跨 Spike 身份/兼容性证明、把任一失败呈现策略当作已验证的消费者最佳方案。它们不足以决定校验应落在哪一层、选择哪种身份或失败策略，也不构成 Specry 架构批准；V01—V08 均保持未决，只有对应新证据和独立评审出现后才能更新状态。
