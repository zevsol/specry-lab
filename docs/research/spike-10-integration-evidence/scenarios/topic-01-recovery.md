# Topic 01 failure-recovery trace：Spike-10 目录 → Spike-02 路径检查

> 本文只完成 Spike-10 任务 1.17，记录一条覆盖 Spike-10“能力与证据目录”和已合并 Spike-02 路径检查器的可替换 Phase-0 合成恢复链路。这里的“恢复”仅指停止失败阶段、显式修正本地输入或场景适配值、再有界重跑；它不是自动重试协议、生产事务、通用错误 taxonomy 或已批准的 Specry 架构。

## 范围与证据来源

本 trace 固定组合以下两个 Spike，不修改任一侧实现：

| 责任层 | 当前仓库依据 | 本 trace 使用的窄契约 |
| --- | --- | --- |
| Spike-10 目录处理器 | `spikes/spike-10-integration-evidence/src/能力与证据目录.py:10-62`；`spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json:1-18`；`spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json:1-18` | `build_catalog` 对空必填字段返回 `empty_required_field`，有诊断时返回空目录；有效夹具无诊断并保留目标项。 |
| 场景门控与适配器 | `docs/research/spike-10-integration-evidence/scenarios/topic-01-handoff.md:19-37,94-104` | 目录有诊断时不选择 sibling、不调用下游；有效后精确选择 `spike-02.path-lint`，把 `source_path` 和独立合成 `identifier` 适配成 `LintEntry`。 |
| Spike-02 路径检查器 | `spikes/spike-02-path-linter/path_linter.py:17-31,59-124` | `lint_entries` 对不完全匹配 `SK-[0-9]{2}` 的标识返回 `PL001/reject`；诊断保留 `rule_id/path/explanation/outcome`。 |

`source_path` 在本例中仍指向研究文档，Spike-02 只检查内存字符串，不读取该文件。目录中的 `evidence_status: observed` 原样保留，不升级为证据新鲜、跨 Spike 兼容或集成批准。

## 可重复步骤

在仓库根目录执行本节命令。前置条件只有当前工作树中的上述文件和 Python 标准库；不需要网络、凭据、外部模型或付费 API。命令使用 `python -B`，避免写入字节码；只读取两个本地 JSON 夹具，其余输入均为内存合成值。

1. **制造并停止上游失败。**读取 `能力与证据目录-invalid.json`，调用 Spike-10 `build_catalog`。预期 `capabilities == []`，且只有 `capabilities[0].source_path` 的 `empty_required_field`。此时即使另一 sibling 完整，也不得选择它或调用 Spike-02；脚本局部计数必须仍为 `lint_call_count == 0`。
2. **修正上游输入并重跑。**不改写无效夹具，而是在本场景中改用已命名的修正版 `能力与证据目录-valid.json`，重新调用 `build_catalog`。预期目录诊断为空，精确选中 `spike-02.path-lint`，其路径为 `docs/research/spike-02-path-linter/findings.md`。只有这些门控满足后才允许适配。
3. **制造下游适配失败。**保留选中路径，先由场景显式提供合成标识 `bad`，构造 `LintEntry` 并调用 Spike-02。预期一条 `PL001`：`outcome == "reject"`，解释为 `identifier 'bad' must fully match SK-[0-9]{2}`；累计下游调用数为 1。不得把该诊断回写成目录错误，也不得修改 `capability_id` 或 `source_path` 来逃避失败。
4. **只修正责任明确的适配值并重跑下游。**把适配器拥有的标识从 `bad` 改为满足当前机械格式的独立合成值 `SK-01`，路径保持不变，再次调用 `lint_entries`。预期本次无诊断，累计下游调用数为 2。这里的恢复仅表示当前输入未触发已启用规则，不表示语义、路径存在性、安全性或证据新鲜度已经通过。
5. **核对输出。**命令打印按 `step` 分栏的 JSON；内部断言任一失败都会使命令非零退出，不能把后续输出解释为恢复成功。退出状态 `0` 只表示这条内联场景的预期断言全部满足，不是单元测试套件结果。

```sh
python -B - <<'PY'
import importlib
import json
import sys
from dataclasses import asdict
from pathlib import Path, PurePosixPath

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
sys.path.insert(0, "spikes/spike-02-path-linter")

from path_linter import LintEntry, lint_entries
catalog_module = importlib.import_module("能力与证据目录")

invalid_fixture = Path("spikes/spike-10-integration-evidence/fixtures/能力与证据目录-invalid.json")
valid_fixture = Path("spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json")
invalid_document = json.loads(invalid_fixture.read_text(encoding="utf-8"))
valid_document = json.loads(valid_fixture.read_text(encoding="utf-8"))
state = {"lint_calls": 0}
steps = []

def call_lint(entry):
    state["lint_calls"] += 1
    return [asdict(item) for item in lint_entries([entry])]

invalid_catalog = catalog_module.build_catalog(invalid_document)
assert invalid_catalog["capabilities"] == []
assert [item["code"] for item in invalid_catalog["diagnostics"]] == ["empty_required_field"]
assert state["lint_calls"] == 0
steps.append({
    "step": "01-upstream-failure",
    "fixture": invalid_fixture.as_posix(),
    "catalog_diagnostics": invalid_catalog["diagnostics"],
    "lint_call_count": state["lint_calls"],
    "recovery": "use the corrected local fixture; do not select a sibling or call lint",
})

valid_catalog = catalog_module.build_catalog(valid_document)
assert valid_catalog["diagnostics"] == []
selected = next(
    item for item in valid_catalog["capabilities"]
    if item["capability_id"] == "spike-02.path-lint"
)
assert state["lint_calls"] == 0
steps.append({
    "step": "02-upstream-recovered",
    "fixture": valid_fixture.as_posix(),
    "catalog_diagnostics": valid_catalog["diagnostics"],
    "selected_capability": selected,
    "lint_call_count": state["lint_calls"],
})

failed_entry = LintEntry(
    path=PurePosixPath(selected["source_path"]),
    identifier="bad",
)
failed_lint = call_lint(failed_entry)
assert [item["rule_id"] for item in failed_lint] == ["PL001"]
assert failed_lint[0]["outcome"] == "reject"
steps.append({
    "step": "03-downstream-failure",
    "identifier": failed_entry.identifier,
    "lint_diagnostics": failed_lint,
    "lint_call_count": state["lint_calls"],
    "recovery": "correct only the adapter-owned identifier to SK-01",
})

recovered_entry = LintEntry(path=failed_entry.path, identifier="SK-01")
recovered_lint = call_lint(recovered_entry)
assert recovered_lint == []
assert recovered_entry.path == failed_entry.path
assert state["lint_calls"] == 2
steps.append({
    "step": "04-downstream-recovered",
    "identifier": recovered_entry.identifier,
    "path": recovered_entry.path.as_posix(),
    "lint_diagnostics": recovered_lint,
    "lint_call_count": state["lint_calls"],
    "result": "no diagnostics under the currently enabled mechanical rules",
})

print(json.dumps({
    "synthetic_data": True,
    "spikes": ["spike-10-integration-evidence", "spike-02-path-linter"],
    "steps": steps,
}, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

## 责任边界

下表是本场景显式采用的责任划分，不是对长期产品所有权的裁决。

| 阶段／所有者 | 必须负责 | 明确不负责或禁止事项 | 可恢复性与停止条件 |
| --- | --- | --- | --- |
| 本地输入准备者 | 提供命名的无效、有效合成夹具；保持原文件不变；标明哪份是修正版。 | 不读取真实用户资料、仓库外路径或远程来源；不把换用有效夹具描述成原缺陷自动消失。 | 无效输入只能经人工可审查的输入替换后重跑；相同无效输入不做无变化自动重试。 |
| Spike-10 `build_catalog` | 返回当前实现的目录结果及 `code/location/message` 诊断；对本次空来源拒绝整个目录。 | 不知道 Spike-02 是否存在；不构造 `LintEntry`；不完整检查字段类型、来源存在性、路径安全、证据新鲜度或状态枚举。 | 任一目录诊断都使本场景停止；是否适合其他消费者的失败原子性仍未裁决。 |
| 场景门控 | 检查目录诊断为空，精确选择 `spike-02.path-lint`，并在失败时维持 `lint_call_count == 0`。 | 不从未有效目录抢救完整 sibling；未命中时不回退首项、不按名称猜测、不自动映射其他 ID。 | 只有重跑后的目录无诊断且精确选择命中才继续；未命中和多项歧义在本 trace 中均停止。 |
| 场景适配器 | 把选中项的 `source_path` 转为 `PurePosixPath`，显式提供本例标识；失败后只把 `bad` 修正为 `SK-01`。 | 不从 `capability_id` 推导标识，不把 `SK-01` 当成通用身份映射；下游失败时不篡改上游目录或证据状态。 | 只有 `PL001` 已由适配值修正这一窄原因在本 trace 中重试；每次重试都保留原始下游诊断。 |
| Spike-02 `lint_entries` | 对当前条目执行机械规则，返回并保留 `PL001/reject` 等自身诊断；修正标识后重新计算结果。 | 不读取来源文件、不扫描仓库、不修改目录、不自行重试，也不把无诊断提升为业务或安全批准。 | `reject` 必须保留到修正后重算；`PL004/ambiguous` 只能交人工复核，本 trace 不自动通过或拒绝。 |
| 场景恢复决定者与记录者 | 审核修正版输入和标识修正；按 `catalog_diagnostics`、`lint_diagnostics`、调用计数分栏记录；仅在原因已处理时重跑对应阶段。 | 不把两套诊断静默合并，不删除失败历史，不把重试次数当成成功率或可靠性指标。 | 出现未知异常、持续诊断、精确选择失败或需改变路径政策时停止并升级人工审查，不盲目扩大重试。 |

下游 `PL003` 长度拒绝不在本次恢复样本内；若以后遇到，应由明确的路径政策所有者决定修正路径还是调整配置，不能套用本例的标识修复，更不能自动放宽上限。

## 观察结果

2026-12-03 在仓库根目录实际运行上述内联命令，退出状态为 `0`，所有断言满足，观察到：

| 步骤 | 实际观察 | 恢复边界 |
| --- | --- | --- |
| `01-upstream-failure` | 目录项为 `[]`；唯一诊断是 `empty_required_field`，位置为 `capabilities[0].source_path`；`lint_call_count == 0`。 | 没有使用有效 sibling 绕过整目录失败，也没有发生下游调用。 |
| `02-upstream-recovered` | 换用有效夹具后目录诊断为 `[]`；精确选中 `spike-02.path-lint`；路径与五个输入字段原值保留；下游仍未调用。 | 恢复来自显式替换本地输入，不是修改无效夹具或自动续期 `observed`。 |
| `03-downstream-failure` | `bad` 产生一条 `PL001/reject`，路径仍为 `docs/research/spike-02-path-linter/findings.md`，解释为 `identifier 'bad' must fully match SK-[0-9]{2}`；累计调用数为 1。 | 诊断留在 Spike-02 命名空间，没有回写为目录诊断。 |
| `04-downstream-recovered` | 仅把标识改为 `SK-01` 后，同一路径的 lint 结果为 `[]`；累计调用数为 2。 | 只证明当前单项、当前配置下无机械诊断，不证明语义、身份映射、路径安全或跨 Spike 兼容。 |

本任务未要求新增或运行单元测试；上述结果是本地场景重放，不是测试套件通过声明。未调用外部模型、付费 API 或公网服务，也没有写入其他 Spike 的文件。

## 限制

- 本 trace 只覆盖两个 Spike、两份现有小夹具、一个选中项、一个上游空来源失败和一个下游标识失败。它未实验 `PL002` 重复、`PL003` 长度、`PL004` 人工复核、选择未命中、缺失字段异常、重跑仍失败或多次恢复。
- 脚本中的门控、适配、调用计数和恢复决定只是内联场景代码，没有形成可复用恢复器、稳定跨层诊断码、持久化状态、幂等键、回滚、超时、并发或失败原子性协议。
- `lint_call_count` 只统计本脚本经 `call_lint` 发起的调用，不是全局审计或产品遥测。退出状态 `0` 也只覆盖脚本中的断言。
- 当前 `build_catalog` 不是完整 Schema、引用完整性或路径安全校验器；有效夹具和最终无诊断均不证明来源内容真实、新鲜、完整或准确支持目录描述。
- 本场景没有真实项目分布、真实消费者、性能、可靠性、安全、跨平台或恢复收益证据，也没有裁决上游整目录拒绝是否应成为长期默认策略。
- 修正版夹具和 `SK-01` 都是已命名的合成恢复输入；现实使用中由谁批准替换、如何保存审计历史以及如何分配标识仍未解决。

## 未验证假设

- **H01：换用有效夹具代表现实恢复。**假设真实调用方能提供语义正确且获准使用的修正版，而不是仅让校验变绿；当前没有来源内容、审批或新鲜度证据。
- **H02：标识由场景适配器所有。**假设 `bad` → `SK-01` 是正确责任归属且修正值指向同一能力；通用分配、持久化、改名和跨 Spike 映射均未验证。
- **H03：当前门控适合未来消费者。**假设“目录任一诊断即停止、精确 ID 未命中即停止、禁止 sibling 绕过”能减少误交付；没有消费者契约或误读风险测量支持。
- **H04：一次修正后重跑足以定义恢复。**假设保留失败记录并只重跑失败阶段适合其他失败；本 trace 没有验证状态污染、部分提交、瞬态故障、重试预算或恢复后再次失败。
- **H05：分栏诊断足以维持责任边界。**假设目录与 Spike-02 诊断分栏及局部调用计数能避免误读；尚无真实消费者证据，也不构成统一错误格式决策。

## 有边界的探索性结论

这条可重复合成 trace 表明：在当前函数和固定输入下，可以先在 Spike-10 目录失败处停止并确保未调用 Spike-02，再经显式输入修正恢复上游；随后把 Spike-02 的 `PL001/reject` 保留为下游责任，只修正场景标识后重跑并得到当前规则下的无诊断结果。它支持审阅“在哪里停止、由谁修正、何时允许重跑”，但不证明通用恢复能力、生产可靠性或跨 Spike 兼容性，也不批准任何 Specry 架构、生产 API 或长期责任所有权。
