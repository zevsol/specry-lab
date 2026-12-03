# Topic 03 cross-spike handoff：身份和引用键交接 → Spike-03 拆解契约校验

> 本文只完成 Spike-10 任务 3.12，组合当前“身份和引用键交接”与仓库已有的 Spike-03 拆解契约校验 CLI，定义一条可替换的 Phase-0 纵向路径。场景中的选择、JSON Pointer 适配、门控和输出分栏不是已批准的 Specry 架构、生产 API、全局身份模型、共同诊断协议或跨 Spike 集成决策。

## 仓库观察：两侧契约与来源

### 上游：身份和引用键交接

- 候选输入根对象含 `handoffs` 数组；每项含 `handoff_id`、`source_path`、`source_id`、`reference_key`、`target_id` 五个必填字段。有效输出保留字段原值，按 `handoff_id` 的 Unicode 码点升序排列，且 `diagnostics == []`；处理器不生成规范 ID、映射方向或解析状态（`docs/research/spike-10-integration-evidence/topics/身份和引用键交接.md:21-43`）。
- 当前 `build_handoff_table` 只显式检查五个字段是否严格等于空字符串，以及非空 `handoff_id` 是否重复。任一已识别诊断都会使 `handoffs == []`；诊断形状为 `code`、`location`、`message`。实现不读取来源文件，不解析 `reference_key`，也不检查 `source_id` 或 `target_id` 是否存在于来源中（`spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`）。
- 现有有效夹具含一条 Spike-03 Task→Flow 记录和一条 Spike-01 Slice→Operation 记录。两条记录被整理在同一数组中不建立跨 Spike 映射；本场景只精确选择前者，不解析或验证后者（`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json:1-18`；`docs/research/spike-10-integration-evidence/topics/topic-03-ledger.md:26-35`）。

### 下游：已合并的 Spike-03 拆解契约校验 CLI

- `cli.py` 接收恰好一个 JSON 文件路径，按 UTF-8 读取并解析文件，再调用 `validate_document(document)`。标准输出为 `{"diagnostics": [...]}`；诊断含 `code`、RFC 6901 `path` 和 `message`（`spikes/spike-03-decomposer-contract/cli.py:19-47`；`docs/research/spike-03-decomposer-contract/validator.md:3-15`）。
- 当前 CLI 退出码为：可读取、可解析且无校验诊断时 `0`；有契约诊断时 `1`；参数数量错误、读取失败或 JSON 解析失败时 `2`。这些是 Spike-03 的实验契约，不是 Specry 已批准的跨进程协议（`docs/research/spike-03-decomposer-contract/cli.md:11-19,30-41`）。
- `validate_document` 会按对象集合解析 Task 的 `flowRefs` 和 `dependsOn` 等内部引用，但它只覆盖已实现的结构、引用、状态一致性和验收断言形状子集。它不是完整 JSON Schema 执行器，不解析外部技能或平台定义，不执行验收断言，也不判断跨 Spike 身份等价或证据新鲜度（`spikes/spike-03-decomposer-contract/validator.py:86-114,117-177,258-292`；`docs/research/spike-03-decomposer-contract/validator.md:33-46`）。

两侧诊断虽然都使用 `code` 和 `message` 键，但交接表使用 `location`，Spike-03 使用 RFC 6901 `path`，错误所有权也不同。相同字段名不构成共同错误 taxonomy。

## 纵向路径与责任划分

本场景精确选择 `handoff_id == "spike-03.task-to-flow"` 的记录，只对其 Spike-03 来源定义以下适配：

```text
本地交接表 JSON
  → build_handoff_table
  → 场景门控：handoff_diagnostics 必须为空，且精确 ID 选择必须恰好命中一项
  → 场景适配：读取 selected.source_path 的本地 JSON；
     将 selected.reference_key 按本例 RFC 6901 指针解析；
     派生 /tasks/0/id 并核对 source_id；
     核对引用值与 target_id 是否逐字符串相等
  → 仅当两项都相等时，调用 Spike-03 CLI(selected.source_path)
  → 分栏保留 selected_handoff、handoff_diagnostics、adapter_observation、
     validator_invoked、validator_exit_code、validator_stderr、validator_diagnostics
```

- **交接表侧责任：**整理并排序记录，提供选中项；不读取来源、不解析指针，也不把非空字段升级为目标存在或引用有效。
- **场景适配责任：**仅对本例 `/tasks/0/flowRefs/0` 使用 RFC 6901 解码；去掉末两段并追加 `/id`，得到 `/tasks/0/id`，再分别比较来源任务 ID 和引用字符串。它不是通用 JSON Pointer 库、来源扫描器、身份注册表或生产适配器。
- **Spike-03 责任：**按自己的 CLI 契约重新读取、解析并校验整个来源文档，返回自己的诊断与退出码；它不读取交接表，也不知道哪个 `handoff_id` 触发了调用。
- **输出责任：**分别保留交接表诊断、适配观察和下游结果；不把 `empty_required_field`、适配不匹配与 `dangling_reference` 合并成伪造的统一错误或总体验收结论。

这里的相等判断只核对该交接记录是否忠实描述当前 Spike-03 文件中的一条显式引用。它不表示 Task 与 Flow 是同一实体，也不建立 Spike-03 与 Spike-01 的身份映射。

## 输入

### 固定本地上游输入

有效路径使用现有命名夹具 `spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json`。本场景精确选择排序后 `handoffs[1]` 的记录，其字段为：

```json
{
  "handoff_id": "spike-03.task-to-flow",
  "source_path": "spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json",
  "source_id": "task.synthetic.collect-records",
  "reference_key": "/tasks/0/flowRefs/0",
  "target_id": "flow.synthetic.weekly-digest"
}
```

上游失败案例使用现有 `spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json`。其中选中记录的 `target_id` 为 `""`，而 Spike-01 sibling 仍保留非空字段；该布置用于观察当前整表拒绝是否阻止 sibling 被绕过门控使用。

### 显式合成的交接输入

| 案例 | 交接表输入与选中来源 | 考察点 |
| --- | --- | --- |
| `handoff-valid` | 原样使用有效交接表；来源为 `fixtures/valid/multi-phase.json` | 字段整理、来源引用核对和 Spike-03 无诊断结果的完整交接 |
| `handoff-upstream-invalid` | 原样使用无效交接表；选中记录的目标 ID 为空 | 上游诊断阻断整个交接，不能从原始输入绕过门控 |
| `handoff-target-mismatch` | 深复制有效交接表，只把选中记录的 `target_id` 改为非空的 `flow.synthetic.missing-target` | 上游无诊断不代表交接记录与来源引用一致 |
| `handoff-downstream-dangling` | 深复制有效交接表，只把选中记录的 `source_path` 改为 `spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json` | 选中引用可核对不代表整个来源满足 Spike-03 契约 |

后两个案例保留其余字段原值。目标不匹配案例中的来源文件本身仍是有效 Spike-03 夹具；悬空依赖案例中的 `/tasks/0/flowRefs/0` 仍指向 `flow.synthetic.weekly-digest`，但 `/tasks/1/dependsOn/0` 指向不存在的任务。所有输入均来自本地文件或上述确定性内存修改，不需要网络、凭据、外部模型或付费 API。

## 输出

### 本地合成观察：上游与适配结果

本次重放中，三个由有效交接表派生的案例均返回 `handoff_diagnostics == []`，`handoff_ids == ["spike-01.slice-to-operation", "spike-03.task-to-flow"]`；排序只整理记录，不验证 Spike-01 项。上游失败案例返回 `handoff_ids == []`、`selected_handoff == null`，以及一条交接表诊断：

```json
{
  "code": "empty_required_field",
  "location": "handoffs[0].target_id",
  "message": "handoffs[0].target_id: required field must not be empty."
}
```

有效与下游悬空依赖案例的适配观察均为：`source_pointer == "/tasks/0/id"`，`resolved_source_id == "task.synthetic.collect-records"`，`resolved_reference == "flow.synthetic.weekly-digest"`，两个匹配布尔值都为 `true`。目标不匹配案例仍解析出来源中的原引用 `flow.synthetic.weekly-digest`，但 `target_id_matches == false`，因此没有调用下游。

### 本地合成观察：下游输出与分栏结果

| 案例 | `adapter_invoked` | `validator_invoked` | `validator_exit_code` | 实际 `validator_diagnostics` | 场景解释边界 |
| --- | --- | --- | --- | --- | --- |
| `handoff-valid` | `true` | `true` | `0` | `[]` | 仅表示选中引用与记录逐字符串相等，且该文件本次通过 Spike-03 已实现的校验子集；不是全局身份解析或交付批准。 |
| `handoff-upstream-invalid` | `false` | `false` | `null` | `null` | 没有读取来源或创建下游进程；`null` 表示未调用，不能解释为下游通过。 |
| `handoff-target-mismatch` | `true` | `false` | `null` | `null` | 适配发现记录目标与来源引用不一致并停止；不能用来源文件本身可能有效来掩盖交接不一致。 |
| `handoff-downstream-dangling` | `true` | `true` | `1` | 一条 `dangling_reference`：`path: "/tasks/1/dependsOn/0"`，消息指出 `task.synthetic.render-digest` 依赖不存在的 `task.synthetic.missing-predecessor` | 保留 Spike-03 契约诊断；不改写为交接表诊断，也不否认已选中的 Task→Flow 引用确实匹配。 |

两个已启动的下游进程实际 `validator_stderr` 均为 `""`；两个未启动案例的该字段为 `null`。完整标准输出的顶层是案例名映射，每个案例保留 `handoff_ids`、`handoff_diagnostics`、`selected_handoff`、`adapter_invoked`、`adapter_observation`、`validator_invoked`、`validator_exit_code`、`validator_stderr` 和 `validator_diagnostics`。本场景不计算统一的 cross-spike verdict。

## 失败边界

| 边界 | 触发条件 | 本场景的处理与输出边界 | 证据状态 |
| --- | --- | --- | --- |
| 上游交接表存在已识别诊断 | 五个字段之一严格等于空字符串，或非空 `handoff_id` 重复 | 当前 `build_handoff_table` 返回空 `handoffs` 和交接表诊断；场景门控不得读取来源或调用 Spike-03，也不得从原始输入取 sibling 绕过门控。 | 空目标阻断为本次实际观察；重复 ID 仅引用现有代码与测试契约，本任务未重放。 |
| 精确选择未命中或不唯一 | 有效交接表中 `spike-03.task-to-flow` 不是恰好一项 | 场景必须停止，不能回退到首项或 Spike-01 项。内联重放没有为这种情况定义稳定的跨层诊断码，不能伪装成完整产品错误处理。 | 未实现的场景门控边界，本次未构造该变体。 |
| 来源无法读取或不是有效 JSON | 文件不存在、UTF-8/读取错误、JSON 解析失败 | 当前适配器在调用 CLI 前也会读取并解析来源；内联脚本没有把这些异常转成稳定场景诊断，因此不得声称它们已由本路径安全分类。Spike-03 自身的 `input_error`/`invalid_json` 和退出码 `2` 只在进入其 CLI 后适用。 | 已知场景覆盖缺口；本任务未重放这些变体。 |
| `reference_key` 不属于本例支持的指针形状 | 非 RFC 6901 字符串、缺失 token、数组越界、非 Task→Flow 位置或不同引用字段 | 当前适配只支持本例的 Spike-03 `flowRefs` 位置及来源 ID 派生；其他语法必须停止并另行定义诊断，不能回退为字符串搜索或猜测数组位置。内联脚本没有为所有异常提供稳定输出。 | 未实现的通用解析边界，本次未构造这些变体。 |
| 来源对象 ID 与 `source_id` 不一致 | 派生的 `/tasks/0/id` 值不等于选中记录的 `source_id` | 与目标不匹配共用保守门控：不得调用下游，也不得仅凭引用值匹配就宣称交接有效；当前输出以 `source_id_matches` 保留观察，没有独立稳定错误码。 | 门控由本次脚本实现，但只实际观察了目标不匹配，来源 ID 不匹配未重放。 |
| 引用值与 `target_id` 不一致 | 指针可解析，但引用字符串不等于记录目标 | 保留 `resolved_reference` 和 `target_id_matches: false`，停止在适配层；不得把上游无诊断解释为记录与来源一致。 | 本次实际观察。 |
| 来源可解析且选中引用匹配，但文档其他位置违反 Spike-03 契约 | 例如另一任务依赖不存在的 ID | 保留 Spike-03 诊断列表、RFC 6901 路径和退出码 `1`；不把诊断写回 `handoff_diagnostics`，也不把选中引用的匹配扩大为整个文档有效。 | `dangling_reference` 为本次实际观察。 |
| Spike-03 返回输入错误 | 参数、读取或 JSON 解析满足其实验 CLI 的失败条件 | 若已进入 CLI，应保留其退出码 `2` 和原诊断，不能折叠为上游空字段；但当前前置适配的未分类异常仍按上一读取/解析边界处理。 | Spike-03 已有 CLI 契约；本任务未实际重放退出码 `2`。 |
| 路径不满足现实安全约束 | 绝对路径、`..` 越界、非仓库路径或其他不受信输入 | 当前交接表、适配器和 Spike-03 CLI 没有组成仓库根目录约束或路径授权边界；本重放只使用预先审阅的仓库相对路径。现实使用前需要独立路径校验和明确所有权，不能把退出码 `0` 解释为路径安全。 | 已知缺口；未构造安全攻击变体，也未提出已批准的修复位置。 |
| 空诊断被过度解释 | 适配两项匹配且 Spike-03 返回退出码 `0`、`diagnostics: []` | 只能说明该次输入未触发当前校验器已实现的规则，并且选中引用逐字符串匹配；不能推出完整 Schema 合规、语义正确、跨 Spike 身份等价、外部技能/平台已解析或可以交付。 | 本次实际观察加上 Spike-03 已记录限制。 |
| 证据时点变化 | 来源文件、交接表、适配规则、校验器或诊断文案变化 | 当前交接没有修订、内容摘要、观察时间或过期检测；需要重新审查和重放，不能靠保留 `handoff_id` 自动续期。 | 未决的新鲜度问题，不是已实现的恢复行为。 |

## 本地合成观察与复现

2026-12-03 在仓库根目录实际运行以下命令，外层重放退出状态为 `0`。`python -B` 避免写入字节码；内层 Spike-03 进程也只读取本地文件。外层状态只表示四个案例完成重放，不表示故意触发下游诊断的案例“通过”。

```sh
python -B - <<'PY'
import copy
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
from 身份和引用键交接 import build_handoff_table

VALID = Path("spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json")
INVALID = Path("spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json")
CLI = "spikes/spike-03-decomposer-contract/cli.py"
HANDOFF_ID = "spike-03.task-to-flow"
valid = json.loads(VALID.read_text(encoding="utf-8"))
invalid = json.loads(INVALID.read_text(encoding="utf-8"))

def changed_handoff(**changes):
    document = copy.deepcopy(valid)
    selected = next(item for item in document["handoffs"] if item["handoff_id"] == HANDOFF_ID)
    selected.update(changes)
    return document

def resolve_pointer(document, pointer):
    current = document
    for raw_token in pointer.split("/")[1:]:
        token = raw_token.replace("~1", "/").replace("~0", "~")
        current = current[int(token)] if isinstance(current, list) else current[token]
    return current

cases = {
    "handoff-valid": valid,
    "handoff-upstream-invalid": invalid,
    "handoff-target-mismatch": changed_handoff(target_id="flow.synthetic.missing-target"),
    "handoff-downstream-dangling": changed_handoff(
        source_path="spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json"
    ),
}
results = {}
for name, document in cases.items():
    table = build_handoff_table(document)
    result = {
        "handoff_ids": [item["handoff_id"] for item in table["handoffs"]],
        "handoff_diagnostics": table["diagnostics"],
        "selected_handoff": None,
        "adapter_invoked": False,
        "adapter_observation": None,
        "validator_invoked": False,
        "validator_exit_code": None,
        "validator_stderr": None,
        "validator_diagnostics": None,
    }
    if not table["diagnostics"]:
        matches = [item for item in table["handoffs"] if item["handoff_id"] == HANDOFF_ID]
        if len(matches) == 1:
            selected = matches[0]
            result["selected_handoff"] = selected
            result["adapter_invoked"] = True
            source_document = json.loads(Path(selected["source_path"]).read_text(encoding="utf-8"))
            source_pointer = selected["reference_key"].rsplit("/", 2)[0] + "/id"
            resolved_source_id = resolve_pointer(source_document, source_pointer)
            resolved_reference = resolve_pointer(source_document, selected["reference_key"])
            observation = {
                "source_pointer": source_pointer,
                "resolved_source_id": resolved_source_id,
                "source_id_matches": resolved_source_id == selected["source_id"],
                "resolved_reference": resolved_reference,
                "target_id_matches": resolved_reference == selected["target_id"],
            }
            result["adapter_observation"] = observation
            if observation["source_id_matches"] and observation["target_id_matches"]:
                completed = subprocess.run(
                    [sys.executable, "-B", CLI, selected["source_path"]],
                    capture_output=True,
                    encoding="utf-8",
                    check=False,
                )
                result.update({
                    "validator_invoked": True,
                    "validator_exit_code": completed.returncode,
                    "validator_stderr": completed.stderr,
                    "validator_diagnostics": json.loads(completed.stdout)["diagnostics"],
                })
    results[name] = result
print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际观察到：有效案例的交接表诊断为 `[]`、两个适配匹配值均为 `true`、下游退出码为 `0` 且诊断为 `[]`；上游无效案例产生上述 `empty_required_field`，适配器和下游均未调用；目标不匹配案例保留 `target_id_matches: false` 且未调用下游；悬空依赖案例的两个适配匹配值均为 `true`，但下游返回一条 `dangling_reference` 和退出码 `1`。两个已启动的下游进程 stderr 均为空。

该命令是场景重放，不是新增的生产适配器或单元测试。任务 3.12 未要求新增或运行单元测试；本任务没有修改其他 Spike 的实现、夹具或测试，也没有把此次内联场景重放表述为既有测试套件的通过结果。

## 限制

- 本次只覆盖两个现有交接表夹具、两个内存派生变体、一个 Spike-03 有效来源和一个 Spike-03 无效来源；没有真实项目分布、真实消费者、性能、跨平台或安全结论。
- 本次直接组合现有交接表函数和 Spike-03 CLI，没有实现可复用选择器、通用 JSON Pointer 解析、路径约束、完整 Schema 校验、稳定跨层诊断、恢复协议或统一输出 envelope。
- 适配器只支持选中的 `/tasks/0/flowRefs/0` 形状，而且会在 CLI 前重复读取和解析来源；读取失败、指针失败、选择未命中、子进程无法启动及下游 stdout 异常均未形成稳定场景诊断。
- 本路径只核对 Spike-03 的一条 Task→Flow 引用并校验其来源文档；同一交接表中的 Spike-01 Slice→Operation 记录没有被读取或验证，两者没有建立映射。
- 当前逐字符串比较不处理命名空间、Unicode 规范化、改名、拆分、合并、版本或生命周期；Spike-03 的空诊断也不覆盖其已知校验缺口。
- 本场景没有裁决整表拒绝与部分保留的优劣，也没有定义失败后的自动修复、重试或回滚。
- 本任务没有调用外部模型、付费 API 或公网服务，也没有使用外部链接作为事实依据。

## 未验证假设

- **H01：**把交接表的 `source_path`、`source_id`、`reference_key` 和 `target_id` 用于核对 Spike-03 来源，是否具有超出机械接线的业务价值，尚未验证；本场景不据此建议长期耦合这些字段。
- **H02：**精确 ID 选择、诊断非空即停止、适配不匹配即停止以及禁止回退到 sibling 是否适合未来消费者，尚未验证；它们只是本场景的保守边界。
- **H03：**用 RFC 6901 解释当前 `reference_key`，以及从 `flowRefs` 指针派生来源任务 `id` 的规则是否应扩展到其他记录，尚未验证；Spike-01 的位置语法不能套用此规则。
- **H04：**来源 ID 和目标 ID 的逐字符串相等是否足以支持长期身份语义仍未验证；命名空间、Unicode、生命周期和跨 Spike 等价需要独立裁决。
- **H05：**分栏保留两侧诊断、适配观察、调用状态、退出码和 stderr 是否足以避免消费者误读，尚无真实消费者证据。
- **H06：**Spike-03 的 `0`/`1`/`2` 退出码和诊断文案是否适合长期跨 Spike 消费仍未验证；本次可重复结果不构成兼容承诺。
- **H07：**当前整表拒绝是否能降低误交接风险，或是否过度阻断无当前诊断的 sibling，仍需独立消费者场景比较；本任务不选择失败策略。

## 有边界的探索性结论

当前本地合成重放支持一个窄结论：现有交接表有效输出中的 Spike-03 记录可以在不修改两侧实现的情况下，经场景限定的指针解析和逐字符串核对后交给 Spike-03 CLI，并确定性地观察到有效、上游阻断、适配目标不一致和下游契约拒绝四类结果。该结论仅适用于上述文件、输入和当前实现，不证明通用跨 Spike 引用解析、身份等价或完整文档正确性，也不构成 Specry 架构或生产接口批准。
