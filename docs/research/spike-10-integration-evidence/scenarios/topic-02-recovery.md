# Topic 02 failure-recovery trace：Spike-10 数据格式选择矩阵 → Spike-03 拆解契约校验

> 本文只完成 Spike-10 任务 2.17，记录一条覆盖 Spike-10“数据格式选择矩阵”和已合并 Spike-03 拆解契约校验器的可替换 Phase-0 合成恢复链路。这里的“恢复”仅指停止失败阶段、显式换用已命名的本地修正版输入、再有界重跑；它不是自动修复、自动重试协议、生产事务、通用错误 taxonomy 或已批准的 Specry 架构。

## 范围与证据来源

本 trace 固定组合以下两个 Spike，不修改任一侧实现、夹具或测试：

| 责任层 | 当前仓库依据 | 本 trace 使用的窄契约 |
| --- | --- | --- |
| Spike-10 矩阵处理器 | `spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json:1-16`；`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json:1-16` | `build_matrix` 对空必填字段返回 `empty_required_field`，有诊断时返回空矩阵；有效夹具无诊断并保留 `json` 项。 |
| 场景门控与适配器 | `docs/research/spike-10-integration-evidence/scenarios/topic-02-handoff.md:21-40,99-112` | 矩阵有诊断时不选择 sibling、不调用下游；有效后精确选择唯一的 `format_id == "json"`，把选中项的 `source_path` 作为 Spike-03 CLI 的唯一文件参数。 |
| Spike-03 CLI 与校验器 | `spikes/spike-03-decomposer-contract/cli.py:19-47`；`docs/research/spike-03-decomposer-contract/validator.md:5-15,33-46` | CLI 读取并解析本地 JSON；契约诊断时退出码为 `1`，当前校验子集无诊断时为 `0`。诊断保留 `code/path/message`，不会自动修复引用或提升未决状态。 |
| 下游失败与修正版输入 | `spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json:59-67`；`spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json:59-67` | 失败输入的 `task.synthetic.render-digest` 依赖不存在的 `task.synthetic.missing-predecessor`；修正版输入把该依赖指向现有的 `task.synthetic.collect-records`。 |

矩阵中的 `source_path` 在本例只是一个 opaque 文件参数。矩阵返回空诊断不证明路径安全、文件可读取、JSON 可解析、下游契约有效或自然语言摘要准确；Spike-03 也不读取或反向修正矩阵。

## 可重复步骤

在仓库根目录执行本节命令。前置条件只有当前工作树中的上述文件、Bash 和 Python 标准库；不需要网络、凭据、外部模型或付费 API。命令使用 `python -B`，避免写入字节码；只读取本地 JSON 夹具，其余派生输入均为内存深复制。子进程使用空环境，但这只是减少父进程环境传递，不是安全沙箱。

1. **制造并停止上游失败。**读取 `数据格式选择矩阵-invalid.json`，调用 Spike-10 `build_matrix`。预期 `formats == []`，且只有 `formats[0].source_path` 的 `empty_required_field`。即使另一 `json` sibling 完整，也不得选择它或调用 Spike-03；脚本局部计数必须仍为 `validator_call_count == 0`。
2. **换用修正版矩阵并重跑上游。**不改写无效夹具，而是改用已命名的 `数据格式选择矩阵-valid.json`。预期矩阵诊断为空，精确选中 `json`，其来源为 `spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json`。此步只恢复矩阵门控，仍不调用下游。
3. **制造下游契约失败。**深复制有效矩阵，只把场景持有的 `json.source_path` 改为 `fixtures/invalid/dangling-reference.json`。矩阵仍无诊断；只有门控通过后才调用 Spike-03。预期退出码为 `1`，一条 `dangling_reference` 位于 `/tasks/1/dependsOn/0`，累计下游调用数为 1。不得把该诊断回写为矩阵错误，也不得删除失败记录。
4. **只替换责任明确的来源并重跑下游。**深复制上一步的派生矩阵，只把 `json.source_path` 换回已命名的有效本地夹具，其余选中字段保持不变。重新经过矩阵门控后调用 Spike-03；预期退出码为 `0`、诊断为 `[]`，累计下游调用数为 2。这里恢复的是“使用已命名的修正版输入”，不是 Spike-03 自动修复原文件，也不证明现实调用方有权这样替换来源。
5. **核对输出。**命令打印按 `step` 分栏的 JSON；任一内部断言失败都会使命令非零退出，不能把后续输出解释为恢复成功。退出状态 `0` 只表示这条内联场景的预期断言全部满足，不是单元测试套件结果或通用恢复能力证明。

```sh
python -B - <<'PY'
import copy
import importlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
matrix_module = importlib.import_module("数据格式选择矩阵")

INVALID_MATRIX = Path("spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json")
VALID_MATRIX = Path("spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json")
DANGLING_SOURCE = "spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json"
VALID_SOURCE = "spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json"
CLI = "spikes/spike-03-decomposer-contract/cli.py"
state = {"validator_calls": 0}
steps = []

def select_json(matrix):
    matches = [item for item in matrix["formats"] if item["format_id"] == "json"]
    assert len(matches) == 1
    return matches[0]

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

invalid_document = json.loads(INVALID_MATRIX.read_text(encoding="utf-8"))
valid_document = json.loads(VALID_MATRIX.read_text(encoding="utf-8"))

invalid_matrix = matrix_module.build_matrix(invalid_document)
assert invalid_matrix["formats"] == []
assert [item["code"] for item in invalid_matrix["diagnostics"]] == ["empty_required_field"]
assert invalid_matrix["diagnostics"][0]["location"] == "formats[0].source_path"
assert state["validator_calls"] == 0
steps.append({
    "step": "01-upstream-failure",
    "fixture": INVALID_MATRIX.as_posix(),
    "matrix_diagnostics": invalid_matrix["diagnostics"],
    "validator_call_count": state["validator_calls"],
    "recovery": "use the named corrected matrix fixture; do not select the valid JSON sibling",
})

valid_matrix = matrix_module.build_matrix(valid_document)
assert valid_matrix["diagnostics"] == []
valid_selected = select_json(valid_matrix)
assert valid_selected["source_path"] == VALID_SOURCE
assert state["validator_calls"] == 0
steps.append({
    "step": "02-upstream-recovered",
    "fixture": VALID_MATRIX.as_posix(),
    "matrix_diagnostics": valid_matrix["diagnostics"],
    "selected_format": valid_selected,
    "validator_call_count": state["validator_calls"],
})

dangling_document = copy.deepcopy(valid_document)
dangling_selected_input = next(
    item for item in dangling_document["formats"] if item["format_id"] == "json"
)
dangling_selected_input["source_path"] = DANGLING_SOURCE
dangling_matrix = matrix_module.build_matrix(dangling_document)
assert dangling_matrix["diagnostics"] == []
dangling_selected = select_json(dangling_matrix)
failed_validation = call_validator(dangling_selected["source_path"])
assert failed_validation["exit_code"] == 1
assert [item["code"] for item in failed_validation["diagnostics"]] == ["dangling_reference"]
assert failed_validation["diagnostics"][0]["path"] == "/tasks/1/dependsOn/0"
assert state["validator_calls"] == 1
steps.append({
    "step": "03-downstream-failure",
    "source_path": dangling_selected["source_path"],
    "validator_exit_code": failed_validation["exit_code"],
    "validator_diagnostics": failed_validation["diagnostics"],
    "validator_call_count": state["validator_calls"],
    "recovery": "replace only the scenario-owned source path with the named valid local fixture",
})

recovered_document = copy.deepcopy(dangling_document)
recovered_selected_input = next(
    item for item in recovered_document["formats"] if item["format_id"] == "json"
)
recovered_selected_input["source_path"] = VALID_SOURCE
recovered_matrix = matrix_module.build_matrix(recovered_document)
assert recovered_matrix["diagnostics"] == []
recovered_selected = select_json(recovered_matrix)
assert {
    key: value for key, value in recovered_selected.items() if key != "source_path"
} == {
    key: value for key, value in dangling_selected.items() if key != "source_path"
}
recovered_validation = call_validator(recovered_selected["source_path"])
assert recovered_validation == {"exit_code": 0, "diagnostics": []}
assert state["validator_calls"] == 2
steps.append({
    "step": "04-downstream-recovered",
    "source_path": recovered_selected["source_path"],
    "validator_exit_code": recovered_validation["exit_code"],
    "validator_diagnostics": recovered_validation["diagnostics"],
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
| 本地输入准备者 | 提供命名的无效、有效矩阵及下游失败、修正版合成夹具；保持原文件不变；标明哪份是修正版。 | 不读取真实用户资料、仓库外路径或远程来源；不把换用有效夹具描述成原缺陷自动消失。 | 只有人工可审查的修正版已准备好时才允许重跑；相同无效输入不做无变化自动重试。 |
| Spike-10 `build_matrix` | 返回当前实现的矩阵结果及 `code/location/message` 诊断；对本次空来源拒绝整个矩阵。 | 不读取来源文件，不知道 Spike-03 是否存在，不修复依赖，也不完整检查字段类型、路径安全、来源存在性、证据新鲜度或摘要语义。 | 任一矩阵诊断都使本场景停止；是否适合其他消费者的失败原子性仍未裁决。 |
| 场景门控 | 检查矩阵诊断为空，精确选择唯一的 `json`，并在上游失败时维持 `validator_call_count == 0`。 | 不从未有效矩阵抢救完整 sibling；未命中时不回退首项或 `yaml`，不按扩展名猜测，不自动映射其他格式。 | 只有重跑后的矩阵无诊断且精确选择恰好一项才继续；未命中、多项歧义或断言失败均停止。 |
| 场景适配与恢复决定者 | 在内存副本中显式提供下游路径；保留原始下游诊断；本例只把失败来源替换为已审阅的有效夹具，再有界重跑一次。 | 不修改两个 Spike 的文件，不把 `source_path` 替换当成通用修复策略，不把下游诊断回写为矩阵诊断，也不自动编辑任务依赖。 | 只有本例已命名的修正版可用于这次重跑；持续诊断、未知退出码、stderr 非空或需改变路径政策时停止并升级人工审查。 |
| Spike-03 CLI／`validate_document` | 按自身契约读取、解析和校验当前输入，返回并保留 `dangling_reference` 等自身诊断及退出码；对修正版重新计算结果。 | 不读取矩阵、不理解 `format_id`、不自动修复引用或状态、不自行重试，也不把无诊断提升为语义、证据或交付批准。 | 当前失败必须由输入准备和场景决定者处理；读取／解析失败、其他契约诊断或多次失败不套用本例恢复。 |
| 场景记录者 | 按步骤分别记录矩阵诊断、下游退出码和诊断、调用计数及修正动作；保留失败历史。 | 不把两套诊断静默合并，不删除失败步骤，不把调用数当成成功率、可靠性指标或全局审计。 | 任一预期不符即非零退出；不得根据部分 stdout 宣布成功，也不得为追求通过而扩大重试。 |

本 trace 不处理 Spike-03 的 `invalid_json`、`input_error` 或其他契约诊断。这些失败需要各自明确的责任所有者和修正输入，不能统一套用“换到有效夹具”，更不能自动放宽校验规则。

## 观察结果

2026-12-03 在仓库根目录实际运行上述内联命令，退出状态为 `0`，所有断言满足，观察到：

| 步骤 | 实际观察 | 恢复边界 |
| --- | --- | --- |
| `01-upstream-failure` | 矩阵项为 `[]`；唯一诊断是 `empty_required_field`，位置为 `formats[0].source_path`；`validator_call_count == 0`。 | 没有使用有效 `json` sibling 绕过整矩阵失败，也没有发生下游调用。 |
| `02-upstream-recovered` | 换用有效矩阵后诊断为 `[]`；精确选中 `json`，来源为有效 `multi-phase.json`；下游仍未调用。 | 恢复来自显式替换本地矩阵输入，不是修改无效夹具或证明矩阵摘要已经验证。 |
| `03-downstream-failure` | 悬空依赖来源产生退出码 `1` 和一条 `dangling_reference`；路径为 `/tasks/1/dependsOn/0`，消息指出 `task.synthetic.render-digest` 依赖不存在的 `task.synthetic.missing-predecessor`；累计调用数为 1。 | 诊断留在 Spike-03 分栏，没有回写为矩阵诊断；矩阵其余字段不能使下游失败消失。 |
| `04-downstream-recovered` | 仅把场景来源替换为有效 `multi-phase.json` 后，选中项其他字段保持不变；下游退出码为 `0`、诊断为 `[]`，累计调用数为 2。 | 只证明修正版输入未触发当前校验子集，不证明语义正确、验收断言已执行、路径安全或跨 Spike 兼容。 |

本任务未要求新增单元测试；上述结果是本地场景重放，不是测试套件通过声明。未调用外部模型、付费 API 或公网服务，也没有写入其他 Spike 的文件。

## 限制

- 本 trace 只覆盖两个 Spike、两份矩阵夹具、两份下游来源、一个上游空来源失败和一个下游悬空依赖失败。它未实验 JSON 解析失败、读取失败、其他契约诊断、选择未命中、重跑仍失败或多次恢复。
- 脚本中的门控、适配、调用计数和恢复决定只是内联场景代码，没有形成可复用恢复器、稳定跨层诊断码、持久化状态、幂等键、回滚、超时、并发、重试预算或失败原子性协议。
- `validator_call_count` 只统计本脚本经 `call_validator` 发起的调用，不是全局审计或产品遥测。退出状态 `0` 也只覆盖脚本中的断言。
- 修正版输入由场景显式选择，Spike-03 没有比较两份文档或验证这次替换在现实流程中获得授权。当前有效夹具无诊断不证明输入输出摘要、任务语义、外部技能／平台引用或未决事项已经解决。
- 当前矩阵与 CLI 没有共同组成仓库根目录约束或路径授权边界；本重放只使用预先审阅的仓库相对路径。空子进程环境也不是完整隔离或网络阻断机制。
- 本场景没有真实项目分布、真实消费者、性能、可靠性、安全、跨平台或恢复收益证据，也没有裁决整矩阵拒绝是否应成为长期默认策略。

## 未验证假设

- **H01：换用修正版夹具代表现实恢复。**假设真实调用方能提供语义正确且获准使用的修正版，而不是仅让校验变绿；当前没有来源审批、新鲜度或真实流程证据。
- **H02：来源替换由场景适配与恢复决定者所有。**假设失败后可由该层选择有效来源且仍指向调用方预期使用的证据；通用来源分配、授权、改名、持久化和跨 Spike 映射均未验证。
- **H03：当前门控适合未来消费者。**假设“矩阵任一诊断即停止、精确 ID 未命中即停止、禁止 sibling 绕过”能减少误交付；没有消费者契约或误读风险测量支持。
- **H04：一次修正后重跑足以定义恢复。**假设保留失败记录并只重跑失败阶段适合其他失败；本 trace 没有验证状态污染、部分提交、瞬态故障、重试预算或恢复后再次失败。
- **H05：分栏诊断足以维持责任边界。**假设矩阵与 Spike-03 诊断分栏及局部调用计数能避免误读；尚无真实消费者证据，也不构成统一错误格式决策。

## 有边界的探索性结论

这条可重复合成 trace 表明：在当前函数、CLI 和固定输入下，可以先在 Spike-10 矩阵失败处停止并确保未调用 Spike-03，再经显式输入替换恢复上游；随后把 Spike-03 的 `dangling_reference` 保留为下游责任，只替换场景持有的来源并有界重跑，得到当前校验子集下的无诊断结果。它支持审阅“在哪里停止、由谁修正、何时允许重跑”，但不证明自动修复、通用恢复能力、生产可靠性或跨 Spike 兼容性，也不批准任何 Specry 架构、生产 API、默认格式或长期责任所有权。
