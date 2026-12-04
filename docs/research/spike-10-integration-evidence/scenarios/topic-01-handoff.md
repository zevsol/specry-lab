# Topic 01 cross-spike handoff：能力与证据目录 → Spike-02 路径检查

> 本文只完成 Spike-10 任务 1.12，组合当前“能力与证据目录”与仓库已有的 Spike-02 路径检查契约，定义一条可替换的 Phase-0 纵向路径。场景级选择、适配和停止规则不是已批准的 Specry 架构、生产 API、共同身份规则或跨 Spike 错误 taxonomy。

## 仓库观察：两侧契约与来源

### 上游：能力与证据目录

- 输入根对象包含 `capabilities`；每项有 `capability_id`、`source_path`、`input_contract`、`output_contract`、`evidence_status` 五个字段。候选契约要求 `source_path` 是定位现有文件的仓库相对路径，但当前实现只显式检查空字符串和重复的非空 ID，并未实现文件存在性或路径安全检查（`docs/research/spike-10-integration-evidence/topics/能力与证据目录.md:20-41`；`spikes/spike-10-integration-evidence/src/能力与证据目录.py:10-62`）。
- 有效结果的目录项按 `capability_id` 排序且 `diagnostics == []`；任一已识别诊断都会使 `capabilities == []`。目录诊断形状为 `code`、`location`、`message`（`spikes/spike-10-integration-evidence/src/能力与证据目录.py:14-62`）。
- `evidence_status: observed` 只表示来源记录了本地合成观察，不表示证据新鲜、当前有效或跨 Spike 兼容（`docs/research/spike-10-integration-evidence/topics/topic-01-ledger.md:29-42`）。

### 下游：已合并的 Spike-02 路径检查器

- `lint_entries` 接收内存中的 `LintEntry(path: PurePosixPath, identifier: str)`，以及可选的 `max_path_length` 和 `ambiguous_names`；它不接收目录对象，也不会从 `capability_id` 推导标识（`spikes/spike-02-path-linter/path_linter.py:25-31,59-64`）。
- 当前实现始终执行 `PL001` 标识格式和 `PL002` 直接父目录作用域查重；提供相应配置时还执行 `PL003` 路径码点长度和 `PL004` 人工语义复核。返回诊断含 `rule_id`、`path`、`explanation`、`outcome`，其中 `outcome` 为 `reject` 或 `ambiguous`（`spikes/spike-02-path-linter/path_linter.py:67-124`）。
- Spike-02 把无诊断称为当前检查口径下的 `pass`，把 `ambiguous` 保持为人工复核而非通过或拒绝；机械结果不判断名称含义、证据新鲜度或业务正确性（`docs/research/spike-02-path-linter/findings.md:14-19,35-45`）。

## 纵向路径与责任划分

本场景选择 `capability_id == "spike-02.path-lint"` 的目录项，并只把其 `source_path` 当作一个 opaque 相对 POSIX 字符串交给 Spike-02。具体路径如下：

```text
本地目录 JSON
  → build_catalog
  → 场景门控：catalog.diagnostics 必须为空，且精确 ID 选择必须命中
  → 显式适配：LintEntry(PurePosixPath(selected.source_path), identifier="SK-01")
  → lint_entries
  → 分栏保留 selected_capability、catalog_diagnostics、lint diagnostics
```

- **目录侧责任：**生成确定性目录结果并提供选中项；不把 `observed` 升级为新鲜度或兼容性结论。
- **场景适配责任：**只在本例中提供独立合成标识 `SK-01` 和逐案规则配置；它不是从目录字段到 Spike-02 标识的通用映射。
- **Spike-02 责任：**对适配后的内存条目执行已配置机械规则并返回自身诊断；不读取目录文件、不检查来源内容、不扫描仓库。
- **输出责任：**保留两侧原始字段与诊断命名空间，不把 `code/location/message` 和 `rule_id/path/explanation/outcome` 静默合并成一种错误格式。

这里的 `source_path` 实际指向研究证据文件，不是 Spike-02 的能力目录条目。因此该路径只验证“目录输出字段可以经显式适配进入另一 Spike 的内存接口”的机械交接，不主张对该证据文件执行命名政策具有业务意义。

## 输入

### 固定本地上游输入

使用现有命名夹具 `spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json`。它含两个逆序目录项；本场景精确选择以下原始输入项（夹具中的 `capabilities[1]`）：

```json
{
  "capability_id": "spike-02.path-lint",
  "source_path": "docs/research/spike-02-path-linter/findings.md",
  "input_contract": "合成路径条目和显式规则配置",
  "output_contract": "pass、reject、ambiguous 及可定位诊断",
  "evidence_status": "observed"
}
```

### 显式合成的交接输入

适配后的固定条目为：

```text
LintEntry(
  path=PurePosixPath("docs/research/spike-02-path-linter/findings.md"),
  identifier="SK-01"
)
```

`SK-01` 只满足本例 `PL001` 格式，不是从 `spike-02.path-lint` 分配的标识。三个命名合成案例只改变 Spike-02 的显式配置：

| 案例 | `max_path_length` | `ambiguous_names` | 考察点 |
| --- | --- | --- | --- |
| `handoff-pass` | 未提供 | 未提供，默认空集合 | 单项、`SK-01`、无重复时的无诊断结果 |
| `handoff-reject-length` | `9` | 未提供，默认空集合 | 46 个码点的路径超过上限 9 |
| `handoff-ambiguous-name` | 未提供 | `["findings.md"]` | 精确命中末级名称后请求人工复核 |

所有输入均来自本地文件或上述确定性合成值，不需要网络、凭据、外部模型或付费 API。

## 输出

### 上游输出

本次重放中，`build_catalog` 返回 `catalog_diagnostics == []`，两项按 ID 排序；选中项的五个字段与上述输入逐项相等。该结果只证明当前夹具的排序和字段保留，不证明来源内容真实、新鲜或完整。

### 下游输出

本次重放的机器可读输出按案例保留在 `lint_results` 中：

| 案例 | 实际 `lint_entries` 结果 | 按 Spike-02 口径的解释 |
| --- | --- | --- |
| `handoff-pass` | `[]` | `pass` 仅表示本次单项输入未触发已启用的机械检查；不表示语义、来源或集成批准。 |
| `handoff-reject-length` | 一条 `PL003` 诊断：`outcome: "reject"`，`path: "docs/research/spike-02-path-linter/findings.md"`，`explanation: "path length 46 exceeds configured maximum 9 Unicode code points"` | 下游规则拒绝；不是目录诊断，也不使上游已有条目失效。 |
| `handoff-ambiguous-name` | 一条 `PL004` 诊断：`outcome: "ambiguous"`，同一路径，`explanation: "semantic name 'findings.md' requires manual meaning confirmation"` | 需要人工复核；不得折叠成 `pass` 或 `reject`。 |

场景输出不把上述诊断改写成目录的 `empty_required_field` 或 `duplicate_capability_id`，也不虚构统一的 cross-spike verdict。完整标准输出的顶层字段为 `selected_capability`、`catalog_diagnostics` 和 `lint_results`。

## 失败边界

| 边界 | 触发条件 | 本场景的处理与输出边界 | 证据状态 |
| --- | --- | --- | --- |
| 上游目录无效 | 五个字段之一为空字符串，或非空 `capability_id` 重复 | 当前 `build_catalog` 返回空 `capabilities` 和目录诊断；场景门控不得创建 `LintEntry` 或调用 `lint_entries`，也不得用剩余原始输入绕过门控。 | 现有目录代码契约；本次只重放有效夹具，未重新运行无效夹具。 |
| 精确选择未命中 | 有效目录中不存在 `spike-02.path-lint` | 场景必须停止，不能回退到首项或按显示名称猜测。当前没有通用适配器或稳定的“未命中”诊断码；复现脚本中的 `next` 也不构成产品级错误处理。 | 未实现的场景门控边界。 |
| 来源路径不满足现实使用约束 | 文件不存在、绝对路径、路径越界、非字符串或不适配 POSIX 的输入 | 当前目录实现不验证存在性/安全性，`lint_entries` 也不是这些约束的校验器；不得把无诊断解释为路径安全或文件存在。现实使用前需要独立检查和明确所有权。 | 已知契约缺口；除当前有效路径外，本任务未实验这些变体。 |
| 下游机械拒绝 | 如 `PL001` 格式失败、`PL002` 同作用域重复或 `PL003` 长度超限 | 保留 Spike-02 的 `reject` 诊断及其路径、规则和解释；不回写目录字段，不把它伪报为上游目录无效。 | `PL003` 为本次实际观察；其余仅引用 Spike-02 现有契约。 |
| 下游需要人工判断 | 末级名称精确命中 `ambiguous_names` | 保留 `PL004/ambiguous` 并交人工复核；不自动通过、不自动拒绝，也不由目录的 `observed` 状态解除。 | 本次实际观察。 |
| 无诊断被过度解释 | `lint_entries` 返回 `[]` | 只能说明该次输入及配置没有产生诊断；不能推出路径语义正确、证据新鲜、引用完整、跨平台兼容或 Specry 已批准集成。 | 本次实际观察加上既有来源边界。 |
| 证据时点变化 | 来源修订、内容或复现状态发生变化 | 当前交接没有修订、摘要、重跑时间或过期检查；必须重新审查，不能靠原样传递 `observed` 自动续期。 | 未决的新鲜度问题，不是本次已实现的恢复行为。 |

## 本地合成观察与复现

2026-12-03 在仓库根目录实际运行以下命令，退出状态为 `0`。`python -B` 避免在已有 Spike 目录写入字节码；命令只读取本地夹具并调用内存函数。

```sh
python -B - <<'PY'
import json
import sys
from dataclasses import asdict
from pathlib import Path, PurePosixPath

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
sys.path.insert(0, "spikes/spike-02-path-linter")

from path_linter import LintEntry, lint_entries
from 能力与证据目录 import build_catalog

fixture = Path("spikes/spike-10-integration-evidence/fixtures/能力与证据目录-valid.json")
document = json.loads(fixture.read_text(encoding="utf-8"))
catalog = build_catalog(document)
selected = next(
    item for item in catalog["capabilities"]
    if item["capability_id"] == "spike-02.path-lint"
)
entry = LintEntry(path=PurePosixPath(selected["source_path"]), identifier="SK-01")
cases = {
    "pass": {},
    "reject-length": {"max_path_length": 9},
    "ambiguous-name": {"ambiguous_names": ["findings.md"]},
}
results = {
    name: [asdict(diagnostic) for diagnostic in lint_entries([entry], **options)]
    for name, options in cases.items()
}
print(json.dumps({
    "selected_capability": selected,
    "catalog_diagnostics": catalog["diagnostics"],
    "lint_results": results,
}, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际观察到：`catalog_diagnostics` 为 `[]`；`pass` 为 `[]`；`reject-length` 为一条 `PL003/reject`，报告 46 大于 9；`ambiguous-name` 为一条 `PL004/ambiguous`。选中项仍以 `docs/research/spike-02-path-linter/findings.md` 为 `source_path`，且 `evidence_status` 保持 `observed`。

该命令是场景重放，不是新增的生产适配器或单元测试。任务 1.12 未要求新增或运行单元测试；本任务没有修改其他 Spike 的实现、夹具或测试，也没有把上述内联脚本保存为新的原型。

## 限制

- 本次只覆盖一个现有目录夹具、一个选中项、一个独立合成标识和三种小型配置；没有真实项目分布、真实误报率、性能、安全或跨平台结论。
- 本次直接组合现有函数，没有实现可复用的选择器、门控、完整 Schema 校验、稳定跨层诊断或恢复协议；缺失 ID 和非法路径的失败处理不能由成功案例外推。
- `lint_entries` 是内存接口，不检查文件存在、不扫描仓库；`source_path` 是研究文档路径这一事实进一步限制了命名检查的解释范围。
- `handoff-pass` 未启用长度或人工名称配置，且只有单个条目；其无诊断不能代表 `PL003`、`PL004` 或重复场景也已通过。
- 目录与 Spike-02 的诊断仍属于不同层次；本场景没有裁决统一错误 taxonomy、失败原子性或长期输出 envelope。

## 未验证假设

- **H01：**把目录的 `source_path` 作为下游路径检查的输入是否具有超出机械接线的业务价值，尚未验证；本场景不据此建议长期耦合这两个字段。
- **H02：**精确 ID 选择、诊断非空即停止以及禁止回退到首项是否适合未来消费者，尚未验证；它们只是本场景的保守边界。
- **H03：**`identifier` 应由谁提供、如何与目录身份关联，以及 `SK-01` 这类格式是否适用于真实能力，均未验证。
- **H04：**分栏保留诊断是否足以避免消费者误读，尚无真实消费者证据；需要后续独立评审，而不是由本次函数调用结果决定。
- **H05：**上游 `observed` 与下游 `pass/reject/ambiguous` 是否足以支持任何集成决策仍未验证；证据新鲜度、来源适用性和验收所有权仍需独立裁决。

## 有边界的探索性结论

当前本地合成重放支持一个窄结论：现有目录输出中的 `source_path` 可以在不修改两侧实现的情况下，经显式补充 `LintEntry` 所需标识后交给 Spike-02，并确定性地重放无诊断、长度拒绝和人工复核三种结果。该结论仅适用于上述文件、输入和当前函数，不证明通用跨 Spike 兼容性，也不构成 Specry 架构或生产接口批准。
