# Topic 03 failure-recovery trace：Spike-10 身份和引用键交接 → Spike-03 拆解契约校验

> 本文只完成 Spike-10 任务 3.17，记录一条覆盖 Spike-10“身份和引用键交接”和已合并 Spike-03 拆解契约校验器的可替换 Phase-0 合成恢复链路。这里的“恢复”仅指保留失败记录、停止失败阶段、显式修正本地合成输入、再有界重跑；它不是自动修复、自动重试协议、生产事务、通用错误 taxonomy、跨 Spike 身份映射或已批准的 Specry 架构。

## 范围与证据来源

本 trace 固定组合以下两个 Spike，不修改任一侧实现、夹具或测试：

| 责任层 | 当前仓库依据 | 本 trace 使用的窄契约 |
| --- | --- | --- |
| Spike-10 交接表处理器 | `spikes/spike-10-integration-evidence/src/身份和引用键交接.py:10-60`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json:1-18`；`spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json:1-18` | `build_handoff_table` 对空 `target_id` 返回 `empty_required_field` 和空交接表；有效夹具无诊断并保留 Spike-03 选中项。它不读取来源、不解析引用，也不判断目标是否存在。 |
| 场景门控与适配器 | `docs/research/spike-10-integration-evidence/scenarios/topic-03-handoff.md:21-43,45-72,101-115` | 交接表有诊断时不选择 sibling、不读取来源、不调用下游；有效后精确选择 `spike-03.task-to-flow`，只对本例 RFC 6901 指针逐字符串核对来源 ID 和引用目标。 |
| Spike-03 CLI 与校验器 | `spikes/spike-03-decomposer-contract/cli.py:19-47`；`docs/research/spike-03-decomposer-contract/validator.md:5-15,33-46` | CLI 读取并解析本地 JSON；契约诊断时退出码为 `1`，当前校验子集无诊断时为 `0`。诊断保留 `code/path/message`，不会自动修复引用或提升未决状态。 |
| 下游失败与修正版输入 | `spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json:59-67`；`spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json:59-67` | 失败输入的另一任务依赖不存在的 `task.synthetic.missing-predecessor`；修正版输入把该依赖指向现有任务。选中项的 Task→Flow 引用在两份输入中都可匹配。 |

交接表使用 `location`，Spike-03 使用 RFC 6901 `path`；适配器只用匹配布尔值停止调用，没有稳定跨层诊断码。三类结果必须分栏保留，不能因都有 `code/message` 或都能被脚本断言而合并成共同错误协议。

## 可重复步骤

在仓库根目录执行本节命令。前置条件只有当前工作树中的上述文件、Bash 和 Python 标准库；不需要网络、凭据、外部模型或付费 API。命令使用 `python -B`，避免写入字节码；只读取本地 JSON 夹具，其余失败和修正输入均为内存深复制。子进程使用空环境以减少父进程环境传递，但这不是安全沙箱或网络隔离机制。

1. **制造并停止上游失败。**读取 `身份和引用键交接-invalid.json`，调用 `build_handoff_table`。预期 `handoffs == []`，唯一诊断是 `handoffs[0].target_id` 的 `empty_required_field`。即使 Spike-01 sibling 完整，也不得选择它、读取来源或调用 Spike-03；两个局部调用计数都必须为 `0`。
2. **换用修正版交接表并恢复上游门控。**不改写无效夹具，而是改用已命名的 `身份和引用键交接-valid.json`。预期诊断为空，精确选中 `spike-03.task-to-flow`，来源为有效 `multi-phase.json`。此步只恢复交接表门控，尚不调用适配器或下游。
3. **制造适配失败。**深复制有效交接表，只把选中项 `target_id` 改为非空的 `flow.synthetic.missing-target`。交接表仍无诊断；适配器解析出来源原引用 `flow.synthetic.weekly-digest`，预期 `source_id_matches == true`、`target_id_matches == false`，因此停止且 Spike-03 调用数仍为 `0`。不得用“来源文件本身有效”掩盖记录与来源引用不一致。
4. **只修正场景持有的目标 ID 并重跑适配。**从上一步内存副本中仅把 `target_id` 恢复为有效夹具中的 `flow.synthetic.weekly-digest`，其他选中字段保持不变。重新经过交接表门控和适配后，预期两个匹配值都为 `true`。此步只证明选中引用恢复匹配，尚不调用 Spike-03，也不建立跨 Spike 身份等价。
5. **制造下游契约失败。**深复制上一步输入，只把 `source_path` 改为 `fixtures/invalid/dangling-reference.json`。交接表仍无诊断，选中引用仍匹配；只有适配门控通过后才调用 Spike-03。预期退出码为 `1`，一条 `dangling_reference` 位于 `/tasks/1/dependsOn/0`，累计下游调用数为 `1`。不得把该诊断回写为交接表或适配诊断。
6. **只替换场景持有的来源并有界重跑下游。**深复制上一步输入，只把 `source_path` 换回已命名的有效 `multi-phase.json`，其余选中字段保持不变。重新经过交接表和适配门控后调用 Spike-03；预期退出码为 `0`、诊断为 `[]`，累计适配调用数为 `4`、下游调用数为 `2`。这里的恢复是显式换用本地修正版来源，不是 Spike-03 自动修复原文件。
7. **核对输出。**命令打印按 `step` 分栏的 JSON；任一内部断言失败都会使命令非零退出，不能把后续输出解释为恢复成功。退出状态 `0` 只表示这条内联场景的预期断言全部满足，不是单元测试套件结果或通用恢复能力证明。

```sh
python -B - <<'PY'
import copy
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
from 身份和引用键交接 import build_handoff_table

INVALID = Path("spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-invalid.json")
VALID = Path("spikes/spike-10-integration-evidence/fixtures/身份和引用键交接-valid.json")
CLI = "spikes/spike-03-decomposer-contract/cli.py"
HANDOFF_ID = "spike-03.task-to-flow"
VALID_SOURCE = "spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json"
DANGLING_SOURCE = "spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json"
state = {"adapter_calls": 0, "validator_calls": 0}
steps = []

def selected_input(document):
    return next(item for item in document["handoffs"] if item["handoff_id"] == HANDOFF_ID)

def select_valid_handoff(document):
    table = build_handoff_table(document)
    assert table["diagnostics"] == []
    matches = [item for item in table["handoffs"] if item["handoff_id"] == HANDOFF_ID]
    assert len(matches) == 1
    return table, matches[0]

def resolve_pointer(document, pointer):
    current = document
    for raw_token in pointer.split("/")[1:]:
        token = raw_token.replace("~1", "/").replace("~0", "~")
        current = current[int(token)] if isinstance(current, list) else current[token]
    return current

def inspect_adapter(selected):
    state["adapter_calls"] += 1
    source_document = json.loads(Path(selected["source_path"]).read_text(encoding="utf-8"))
    source_pointer = selected["reference_key"].rsplit("/", 2)[0] + "/id"
    resolved_source_id = resolve_pointer(source_document, source_pointer)
    resolved_reference = resolve_pointer(source_document, selected["reference_key"])
    return {
        "source_pointer": source_pointer,
        "resolved_source_id": resolved_source_id,
        "source_id_matches": resolved_source_id == selected["source_id"],
        "resolved_reference": resolved_reference,
        "target_id_matches": resolved_reference == selected["target_id"],
    }

def call_validator(source_path):
    state["validator_calls"] += 1
    completed = subprocess.run(
        [sys.executable, "-B", CLI, source_path],
        capture_output=True,
        encoding="utf-8",
        check=False,
        env={},
    )
    assert completed.stderr == ""
    return {
        "exit_code": completed.returncode,
        "diagnostics": json.loads(completed.stdout)["diagnostics"],
    }

invalid_document = json.loads(INVALID.read_text(encoding="utf-8"))
valid_document = json.loads(VALID.read_text(encoding="utf-8"))

invalid_table = build_handoff_table(invalid_document)
assert invalid_table["handoffs"] == []
assert [item["code"] for item in invalid_table["diagnostics"]] == ["empty_required_field"]
assert invalid_table["diagnostics"][0]["location"] == "handoffs[0].target_id"
assert state == {"adapter_calls": 0, "validator_calls": 0}
steps.append({
    "step": "01-upstream-failure",
    "fixture": INVALID.as_posix(),
    "handoff_diagnostics": invalid_table["diagnostics"],
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
    "recovery": "use the named valid handoff fixture; do not select the intact sibling",
})

valid_table, valid_selected = select_valid_handoff(valid_document)
assert valid_selected["source_path"] == VALID_SOURCE
assert state == {"adapter_calls": 0, "validator_calls": 0}
steps.append({
    "step": "02-upstream-recovered",
    "fixture": VALID.as_posix(),
    "handoff_diagnostics": valid_table["diagnostics"],
    "selected_handoff": valid_selected,
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
})

mismatch_document = copy.deepcopy(valid_document)
selected_input(mismatch_document)["target_id"] = "flow.synthetic.missing-target"
mismatch_table, mismatch_selected = select_valid_handoff(mismatch_document)
failed_adapter = inspect_adapter(mismatch_selected)
assert failed_adapter["source_id_matches"] is True
assert failed_adapter["target_id_matches"] is False
assert state["validator_calls"] == 0
steps.append({
    "step": "03-adapter-failure",
    "handoff_diagnostics": mismatch_table["diagnostics"],
    "selected_handoff": mismatch_selected,
    "adapter_observation": failed_adapter,
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
    "recovery": "restore only the scenario-held target_id from the named valid fixture",
})

adapter_recovered_document = copy.deepcopy(mismatch_document)
selected_input(adapter_recovered_document)["target_id"] = valid_selected["target_id"]
adapter_recovered_table, adapter_recovered = select_valid_handoff(adapter_recovered_document)
assert {
    key: value for key, value in adapter_recovered.items() if key != "target_id"
} == {
    key: value for key, value in mismatch_selected.items() if key != "target_id"
}
recovered_adapter = inspect_adapter(adapter_recovered)
assert recovered_adapter["source_id_matches"] is True
assert recovered_adapter["target_id_matches"] is True
assert state["validator_calls"] == 0
steps.append({
    "step": "04-adapter-recovered",
    "handoff_diagnostics": adapter_recovered_table["diagnostics"],
    "selected_handoff": adapter_recovered,
    "adapter_observation": recovered_adapter,
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
    "result": "the selected reference matches; downstream validation has not yet run",
})

dangling_document = copy.deepcopy(adapter_recovered_document)
selected_input(dangling_document)["source_path"] = DANGLING_SOURCE
dangling_table, dangling_selected = select_valid_handoff(dangling_document)
dangling_adapter = inspect_adapter(dangling_selected)
assert dangling_adapter["source_id_matches"] is True
assert dangling_adapter["target_id_matches"] is True
failed_validation = call_validator(dangling_selected["source_path"])
assert failed_validation["exit_code"] == 1
assert [item["code"] for item in failed_validation["diagnostics"]] == ["dangling_reference"]
assert failed_validation["diagnostics"][0]["path"] == "/tasks/1/dependsOn/0"
steps.append({
    "step": "05-downstream-failure",
    "handoff_diagnostics": dangling_table["diagnostics"],
    "selected_handoff": dangling_selected,
    "adapter_observation": dangling_adapter,
    "validator_exit_code": failed_validation["exit_code"],
    "validator_diagnostics": failed_validation["diagnostics"],
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
    "recovery": "replace only the scenario-owned source_path with the named valid fixture",
})

recovered_document = copy.deepcopy(dangling_document)
selected_input(recovered_document)["source_path"] = VALID_SOURCE
recovered_table, recovered_selected = select_valid_handoff(recovered_document)
assert {
    key: value for key, value in recovered_selected.items() if key != "source_path"
} == {
    key: value for key, value in dangling_selected.items() if key != "source_path"
}
recovered_downstream_adapter = inspect_adapter(recovered_selected)
assert recovered_downstream_adapter["source_id_matches"] is True
assert recovered_downstream_adapter["target_id_matches"] is True
recovered_validation = call_validator(recovered_selected["source_path"])
assert recovered_validation == {"exit_code": 0, "diagnostics": []}
assert state == {"adapter_calls": 4, "validator_calls": 2}
steps.append({
    "step": "06-downstream-recovered",
    "handoff_diagnostics": recovered_table["diagnostics"],
    "selected_handoff": recovered_selected,
    "adapter_observation": recovered_downstream_adapter,
    "validator_exit_code": recovered_validation["exit_code"],
    "validator_diagnostics": recovered_validation["diagnostics"],
    "adapter_call_count": state["adapter_calls"],
    "validator_call_count": state["validator_calls"],
    "result": "no diagnostics under the currently implemented validator subset",
})

print(json.dumps({
    "synthetic_data": True,
    "spikes": ["spike-10-integration-evidence", "spike-03-decomposer-contract"],
    "steps": steps,
}, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

## 责任边界

下表是本场景显式采用的责任划分，不是对长期产品所有权的裁决。

| 阶段／所有者 | 必须负责 | 明确不负责或禁止事项 | 可恢复性与停止条件 |
| --- | --- | --- | --- |
| 本地输入准备者 | 提供命名的无效、有效交接表及下游失败、修正版合成夹具；保持原文件不变；标明哪份是修正版。 | 不读取真实用户资料、仓库外路径或远程来源；不把换用有效夹具描述成原缺陷自动消失。 | 只有人工可审查的修正版已准备好时才允许重跑；相同无效输入不做无变化自动重试。 |
| Spike-10 `build_handoff_table` | 返回当前实现的交接表及 `code/location/message` 诊断；对本次空目标拒绝整个交接表。 | 不读取来源、不解析指针、不检查目标存在性，也不知道 Spike-03 是否存在；不完整检查字段存在性/类型、路径安全或证据新鲜度。 | 任一交接表诊断都使本场景停止；是否适合其他消费者的失败原子性仍未裁决。 |
| 场景门控 | 检查交接表诊断为空，精确选择唯一的 `spike-03.task-to-flow`，并在上游失败时维持两个调用计数为 `0`。 | 不从未有效交接表抢救完整 sibling；未命中时不回退首项或 Spike-01 项，不按名称猜测或建立跨 Spike 映射。 | 只有重跑后的交接表无诊断且精确选择恰好一项才继续；未命中、多项歧义或断言失败均停止。 |
| 场景适配器 | 只读取预审的选中来源，按本例指针解析来源 ID 和引用值，逐字符串比较并保留两个匹配布尔值；目标不匹配时停止下游。 | 不生成规范 ID、不搜索替代目标、不修改来源或交接表、不自行重试，也不把字符串相等升级为身份等价。 | 只有修正后的两个匹配值都为 `true` 才允许下游调用；读取/解析异常、非支持指针和其他不匹配不套用本例恢复。 |
| 场景恢复决定者 | 审核修正版输入；本例只修正内存副本中的 `target_id` 或 `source_path`，保留原失败历史，并对每类失败至多进行一次已定义修正后重跑。 | 不把适配器或 Spike-03 诊断回写为交接表诊断，不自动编辑来源引用或任务依赖，不把修正值选择当成通用身份/来源政策。 | 持续诊断、未知异常、精确选择失败、需改变路径政策或恢复后再次失败时停止并升级人工审查，不扩大重试。 |
| Spike-03 CLI／`validate_document` | 按自身契约读取、解析和校验当前输入，返回并保留 `dangling_reference` 等自身诊断及退出码；对修正版重新计算结果。 | 不读取交接表、不理解 `handoff_id`、不自动修复引用或状态、不自行重试，也不把无诊断提升为语义、证据或交付批准。 | 当前失败必须由输入准备和场景恢复决定者处理；读取／解析失败、其他契约诊断或多次失败不套用本例恢复。 |
| 场景记录者 | 按步骤分别记录交接表诊断、适配观察、下游退出码和诊断、调用计数及修正动作；保留失败历史。 | 不静默合并三类结果，不删除失败步骤，不把调用数当成成功率、可靠性指标或全局审计。 | 任一预期不符即非零退出；不得根据部分 stdout 宣布成功，也不得为追求通过而扩大重试。 |

本 trace 不处理缺失字段、来源读取失败、JSON 解析失败、不可解析指针、Spike-03 退出码 `2` 或其他契约诊断。这些失败需要各自明确的责任所有者和修正输入，不能统一套用“换到有效夹具”，更不能自动放宽校验规则。

## 观察结果

2026-12-03 在仓库根目录实际运行上述内联命令，退出状态为 `0`，所有断言满足，观察到：

| 步骤 | 实际观察 | 恢复边界 |
| --- | --- | --- |
| `01-upstream-failure` | 交接表项为 `[]`；唯一诊断是 `empty_required_field`，位置为 `handoffs[0].target_id`；适配器和下游调用数均为 `0`。 | 没有使用完整 Spike-01 sibling 绕过整表失败，也没有读取来源或启动下游。 |
| `02-upstream-recovered` | 换用有效夹具后交接表诊断为 `[]`；精确选中 `spike-03.task-to-flow`，来源为有效 `multi-phase.json`；两个调用计数仍为 `0`。 | 恢复来自显式替换本地交接表输入，不是修改无效夹具或证明目标身份已解析。 |
| `03-adapter-failure` | 交接表诊断仍为 `[]`；来源 ID 匹配为 `true`，但解析出的引用为 `flow.synthetic.weekly-digest`，与合成目标 `flow.synthetic.missing-target` 不符；适配调用数为 `1`，下游调用数为 `0`。 | 失败停在适配层，没有被上游空诊断或来源文件可能有效所掩盖。 |
| `04-adapter-recovered` | 仅恢复 `target_id` 后，选中项其他字段保持不变，两个匹配值都为 `true`；适配调用数为 `2`，下游调用数仍为 `0`。 | 只恢复选中引用的逐字符串匹配；此时尚未执行 Spike-03，不能宣称整个来源有效。 |
| `05-downstream-failure` | 换用悬空依赖来源后两个适配匹配值仍为 `true`，但 Spike-03 返回退出码 `1` 和一条 `dangling_reference`；路径为 `/tasks/1/dependsOn/0`，累计适配调用数为 `3`、下游调用数为 `1`。 | 诊断留在 Spike-03 分栏；选中引用匹配不能掩盖文档其他位置的契约失败。 |
| `06-downstream-recovered` | 仅把场景来源换回有效 `multi-phase.json` 后，选中项其他字段保持不变；适配两个匹配值均为 `true`，下游退出码为 `0`、诊断为 `[]`；累计适配调用数为 `4`、下游调用数为 `2`。 | 只证明修正版输入未触发当前校验子集，不证明跨 Spike 身份等价、语义正确、路径安全或交付验收通过。 |

两个已启动的 Spike-03 子进程实际 stderr 均为 `""`。本任务未要求新增或运行单元测试；上述结果是本地场景重放，不是测试套件通过声明。未调用外部模型、付费 API 或公网服务，也没有写入其他 Spike 的文件。

## 限制

- 本 trace 只覆盖两个 Spike、两份交接表夹具、两份下游来源、一个上游空目标失败、一个适配目标不匹配和一个下游悬空依赖失败。它未实验重复 ID、来源 ID 不匹配、选择未命中、读取/解析失败、其他契约诊断、重跑仍失败或多次恢复。
- 脚本中的门控、适配、调用计数和恢复决定只是内联场景代码，没有形成可复用恢复器、稳定跨层诊断码、持久化状态、幂等键、回滚、超时、并发、重试预算或失败原子性协议。
- `adapter_call_count` 和 `validator_call_count` 只统计本脚本经对应辅助函数发起的调用，不是全局审计或产品遥测。退出状态 `0` 也只覆盖脚本中的断言。
- 修正版交接表、目标 ID 和来源都由场景显式选择；当前实现没有验证这些修正获得授权、保持现实业务身份或仍指向调用方预期证据。换用整份有效来源不是对原悬空依赖的最小自动修复。
- 当前交接表、适配器和 Spike-03 CLI 没有共同组成仓库根目录约束或路径授权边界；本重放只使用预先审阅的仓库相对路径。空子进程环境也不是完整隔离或网络阻断机制。
- 选中引用匹配和 Spike-03 空诊断都不执行验收断言、不验证证据新鲜度、不建立跨 Spike 身份等价。适配只支持本例 `/tasks/0/flowRefs/0` 及派生 `/tasks/0/id`，不是通用 JSON Pointer 或身份解析器。
- 本场景没有真实项目分布、真实消费者、性能、可靠性、安全、跨平台或恢复收益证据，也没有裁决整表拒绝是否应成为长期默认策略。

## 未验证假设

- **H01：换用修正版夹具代表现实恢复。**假设真实调用方能提供语义正确且获准使用的修正版，而不是仅让校验变绿；当前没有来源内容、审批、新鲜度或真实流程证据。
- **H02：场景恢复决定者可以修正目标 ID 和来源。**假设本例的 `target_id` 与 `source_path` 修正指向同一预期交接且获得授权；通用身份分配、来源选择、改名、持久化和跨 Spike 映射均未验证。
- **H03：当前门控适合未来消费者。**假设“交接表任一诊断即停止、精确 ID 未命中即停止、适配不匹配即停止、禁止 sibling 绕过”能减少误交付；没有消费者契约或误读风险测量支持。
- **H04：一次修正后重跑足以定义恢复。**假设保留失败记录并只重跑失败阶段适合其他失败；本 trace 没有验证状态污染、部分提交、瞬态故障、重试预算或恢复后再次失败。
- **H05：分栏结果足以维持责任边界。**假设交接表诊断、适配布尔观察、Spike-03 诊断和局部调用计数能避免误读；尚无真实消费者证据，也不构成统一错误格式决策。
- **H06：修正后的逐字符串匹配具有身份意义。**假设相同字符串足以支持本例机械交接；命名空间、Unicode、版本、生命周期以及 Task/Flow 与其他 Spike 对象的等价关系均未验证。

## 有边界的探索性结论

这条可重复合成 trace 表明：在当前函数、CLI 和固定输入下，可以先在 Spike-10 交接表失败处停止并确保未调用适配器或 Spike-03，再经显式输入替换恢复上游；随后把目标不匹配保留为适配层停止条件，只修正场景持有的目标 ID 后恢复选中引用匹配；最后把 Spike-03 的 `dangling_reference` 保留为下游责任，只替换场景持有的来源并有界重跑，得到当前校验子集下的无诊断结果。它支持审阅“在哪里停止、由谁修正、何时允许重跑”，但不证明自动修复、通用恢复能力、生产可靠性或跨 Spike 身份兼容性，也不批准任何 Specry 架构、生产 API、全局身份模型或长期责任所有权。
