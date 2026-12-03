# Topic 02 cross-spike handoff：数据格式选择矩阵 → Spike-03 拆解契约校验

> 本文只完成 Spike-10 任务 2.12，组合当前“数据格式选择矩阵”与仓库已有的 Spike-03 拆解契约校验 CLI，定义一条可替换的 Phase-0 纵向路径。场景中的选择、适配、门控和输出分栏不是已批准的 Specry 架构、生产 API、默认格式、共同诊断协议或跨 Spike 集成决策。

## 仓库观察：两侧契约与来源

### 上游：数据格式选择矩阵

- 候选输入根对象含 `formats` 数组；每项含 `format_id`、`source_path`、`input_contract`、`output_contract`。候选契约把 `source_path` 描述为定位现有文件的仓库相对路径，有效输出保留四个字段并按 `format_id` 的 Unicode 码点升序排列，且 `diagnostics == []`（`docs/research/spike-10-integration-evidence/topics/数据格式选择矩阵.md:20-41`）。
- 当前 `build_matrix` 只显式检查四个字段是否严格等于空字符串，以及非空 `format_id` 是否重复。任一已识别诊断都会使 `formats == []`；诊断形状为 `code`、`location`、`message`。实现没有文件存在性、路径安全、JSON 可解析性或矩阵摘要与来源内容一致性检查（`spikes/spike-10-integration-evidence/src/数据格式选择矩阵.py:9-59`；`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:47-65`）。
- 现有有效夹具含 `yaml` 和 `json` 两项，其中 `json` 项的 `source_path` 指向 Spike-03 的 `multi-phase.json`。排序只整理证据索引，不表示 JSON 优于 YAML，也不证明任一格式的 `input_contract` 或 `output_contract` 摘要已被执行验证（`spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json:1-16`；`docs/research/spike-10-integration-evidence/topics/topic-02-ledger.md:25-33`）。

### 下游：已合并的 Spike-03 拆解契约校验 CLI

- `cli.py` 接收恰好一个 JSON 文件路径，按 UTF-8 读取并解析文件，再调用 `validate_document(document)`。标准输出为 `{"diagnostics": [...]}`；诊断含 `code`、RFC 6901 `path` 和 `message`（`spikes/spike-03-decomposer-contract/cli.py:19-47`；`docs/research/spike-03-decomposer-contract/validator.md:3-15`）。
- 当前 CLI 退出码为：可读取、可解析且无校验诊断时 `0`；有契约诊断时 `1`；参数数量错误、读取失败或 JSON 解析失败时 `2`。这些是 Spike-03 的实验契约，不是 Specry 已批准的跨进程协议（`docs/research/spike-03-decomposer-contract/cli.md:11-19,30-41`）。
- `validate_document` 只覆盖已实现的结构、引用、状态一致性和验收断言形状子集。它不是完整 JSON Schema 执行器，不执行验收断言，也不判断语义覆盖、证据新鲜度或交付批准（`docs/research/spike-03-decomposer-contract/validator.md:33-46`；`docs/research/spike-03-decomposer-contract/findings.md:109-125`）。

两侧诊断虽然都使用 `code` 和 `message` 键，但矩阵使用 `location`，Spike-03 使用 RFC 6901 `path`，错误所有权也不同。相同字段名不构成共同错误 taxonomy。

## 纵向路径与责任划分

本场景精确选择 `format_id == "json"` 的矩阵项，并把它的 `source_path` 当作一个 opaque 文件参数交给 Spike-03 CLI：

```text
本地矩阵 JSON
  → build_matrix
  → 场景门控：matrix.diagnostics 必须为空，且精确 ID 选择必须恰好命中一项
  → 显式适配：python -B spikes/spike-03-decomposer-contract/cli.py <selected.source_path>
  → Spike-03 读取、JSON 解析和 validate_document
  → 分栏保留 selected_format、matrix_diagnostics、validator_invoked、
     validator_exit_code、validator_stderr、validator_diagnostics
```

- **矩阵侧责任：**整理并排序格式证据项，提供选中项；不读取选中项的来源文件，不验证摘要与内容相符，也不生成格式推荐。
- **场景适配责任：**仅在本例中用 `format_id` 选择已知 JSON 项，并将 `source_path` 映射为 Spike-03 CLI 的唯一参数。该映射不是通用内容检测、格式协商或可复用生产适配器。
- **Spike-03 责任：**按自己的 CLI 契约读取、解析和校验文件，返回自己的诊断与退出码；不读取矩阵，不理解 `format_id`，也不验证矩阵的输入输出摘要。
- **输出责任：**分别保留矩阵诊断、是否调用下游、下游退出码、stderr 和下游诊断；不把 `empty_required_field` 与 `dangling_reference`/`invalid_json` 合并为一个伪造的统一错误或总体验收结论。

`format_id == "json"` 只是本场景的显式选择键，不是经过验证的媒体类型或内容嗅探结果。Spike-03 CLI 始终按 JSON 解析输入，本路径不支持把 YAML 项自动交给同一 CLI。

## 输入

### 固定本地上游输入

有效路径使用现有命名夹具 `spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json`。本场景精确选择排序后 `formats[0]` 的 `json` 项，其字段为：

```json
{
  "format_id": "json",
  "source_path": "spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json",
  "input_contract": "Idea、Architecture、Flow、Task 的合成 JSON 及显式引用",
  "output_contract": "结构和引用诊断，并保留决定与未决状态"
}
```

上游失败案例使用现有 `spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json`。其中 `yaml` 项的 `source_path` 为 `""`，而 `json` sibling 仍指向有效 Spike-03 夹具；该布置用于观察当前整矩阵拒绝是否阻止本可单独使用的 `json` 项进入下游。

### 显式合成的交接输入

| 案例 | 矩阵输入与选中来源 | 考察点 |
| --- | --- | --- |
| `handoff-valid` | 原样使用有效矩阵；来源为 `fixtures/valid/multi-phase.json` | 有效矩阵到 Spike-03 无诊断结果的完整交接 |
| `handoff-upstream-invalid` | 原样使用无效矩阵；`yaml` 项来源为空 | 上游诊断阻断整个交接，不能绕过门控使用有效 `json` sibling |
| `handoff-downstream-dangling` | 深复制有效矩阵，只把 `json.source_path` 改为 `spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json` | 矩阵无诊断不代表来源内容满足 Spike-03 契约 |
| `handoff-downstream-malformed` | 深复制有效矩阵，只把 `json.source_path` 改为 `spikes/spike-03-decomposer-contract/fixtures/cli/malformed.json` | 文件可定位且矩阵无诊断不代表 JSON 可解析 |

后两个案例保留矩阵项其余三个字段原值，因此也明确暴露了摘要不会校验来源内容的边界。所有输入均来自本地文件或上述确定性内存修改，不需要网络、凭据、外部模型或付费 API。

## 输出

### 上游输出

本次重放中，三个由有效矩阵派生的案例均返回 `matrix_diagnostics == []`，`matrix_format_ids == ["json", "yaml"]`；选中项保留上述四个字段，只有两个失败变体按表替换 `source_path`。该结果只证明当前输入的排序和字段保留，不证明来源内容有效、新鲜、完整或与摘要相符。

上游失败案例返回 `matrix_format_ids == []`、`selected_format == null`，以及一条矩阵诊断：

```json
{
  "code": "empty_required_field",
  "location": "formats[0].source_path",
  "message": "formats[0].source_path: required field must not be empty."
}
```

### 下游输出与分栏结果

| 案例 | `validator_invoked` | `validator_exit_code` | 实际 `validator_diagnostics` | 场景解释边界 |
| --- | --- | --- | --- | --- |
| `handoff-valid` | `true` | `0` | `[]` | 仅表示该文件本次通过 Spike-03 已实现的校验子集；不是格式推荐、完整 Schema 通过或交付批准。 |
| `handoff-upstream-invalid` | `false` | `null` | `null` | 没有创建下游进程；`null` 表示未调用，不能解释为下游通过或无诊断。 |
| `handoff-downstream-dangling` | `true` | `1` | 一条 `dangling_reference`：`path: "/tasks/1/dependsOn/0"`，消息指出 `task.synthetic.render-digest` 依赖不存在的 `task.synthetic.missing-predecessor` | 保留 Spike-03 契约诊断；不改写为矩阵诊断，也不使其他矩阵条目的元数据自动失效。 |
| `handoff-downstream-malformed` | `true` | `2` | 一条 `invalid_json`：`path: ""`，消息为“输入不是有效 JSON；解析失败位于第 1 行第 1 列。” | 属于 Spike-03 输入解析失败，不是矩阵的 `empty_required_field`，也不是契约记录诊断。 |

三个已启动的下游进程实际 `validator_stderr` 均为 `""`；上游阻断案例未启动进程，该字段为 `null`。完整标准输出的顶层是案例名映射，每个案例保留 `matrix_format_ids`、`matrix_diagnostics`、`selected_format`、`validator_invoked`、`validator_exit_code`、`validator_stderr` 和 `validator_diagnostics`。本场景不计算统一的 cross-spike verdict。

有效案例的 CLI 输出只有诊断，不包含拆解文档。因此这条路径没有验证矩阵摘要所称“保留决定与未决状态”，也没有执行夹具中的验收断言。

## 失败边界

| 边界 | 触发条件 | 本场景的处理与输出边界 | 证据状态 |
| --- | --- | --- | --- |
| 上游矩阵存在已识别诊断 | 四个字段之一严格等于空字符串，或非空 `format_id` 重复 | 当前 `build_matrix` 返回空 `formats` 和矩阵诊断；场景门控不得调用 Spike-03，也不得从原始输入取有效 sibling 绕过门控。 | 空来源阻断为本次实际观察；重复 ID 仅引用现有代码与测试契约，本任务未重放。 |
| 精确选择未命中或不唯一 | 有效矩阵中 `json` 项不是恰好一项 | 场景必须停止，不能回退到首项或 `yaml` 项。内联重放没有为这种情况定义稳定的跨层诊断码，不能伪装成完整产品错误处理。 | 未实现的场景门控边界，本次未构造该变体。 |
| 来源文件无法按 UTF-8 读取 | 文件不存在、读取发生 `OSError` 或 Unicode 错误 | 矩阵本身不预检这些条件；若已进入 Spike-03，其实验 CLI 返回 `input_error`、`path: ""` 和退出码 `2`。该诊断不能反向证明矩阵已验证路径。 | Spike-03 已有 CLI 契约；本任务只实际重放 malformed JSON，未重放读取失败。 |
| 来源不是有效 JSON | `json.load` 抛出 `JSONDecodeError` | 保留 Spike-03 的 `invalid_json`、确定行列位置和退出码 `2`；不得折叠为契约诊断或上游空字段。 | 本次实际观察。 |
| 来源可解析但不满足已实现的拆解契约 | 例如任务依赖不存在的 ID | 保留 Spike-03 的诊断列表、RFC 6901 路径和退出码 `1`；不把诊断写回 `matrix_diagnostics`。 | `dangling_reference` 为本次实际观察。 |
| 格式元数据与内容不匹配 | `format_id`、摘要或文件扩展名声称 JSON，但内容不是 JSON；或把 YAML 项交给该 CLI | 本场景没有内容嗅探、格式协商或通用转换。前者由当前 JSON CLI 的解析边界处理；后者不在本路径支持范围内，不能预设稳定结果。 | malformed 案例已观察；YAML 误投未实验。 |
| 路径不满足现实安全约束 | 绝对路径、`..` 越界、非仓库路径或其他不受信输入 | 当前矩阵与 Spike-03 CLI 都没有组成仓库根目录约束或路径授权边界；本重放只使用预先审阅的仓库相对路径。现实使用前需要独立路径校验和明确所有权，不能把退出码 `0` 解释为路径安全。 | 已知缺口；未构造安全攻击变体，也未提出已批准的修复位置。 |
| 空诊断被过度解释 | Spike-03 返回退出码 `0` 和 `diagnostics: []` | 只能说明该次输入未触发当前校验器已实现的规则；不能推出完整 Schema 合规、语义正确、验收断言已执行、未决事项已解决或可以交付。 | 本次实际观察加上 Spike-03 已记录限制。 |
| 矩阵摘要被当成可执行契约 | 消费者直接相信 `input_contract` 或 `output_contract` 与来源内容一致 | 当前两侧实现都不会验证这些自然语言摘要。两个下游失败变体保留原摘要却返回失败，直接否定“矩阵无诊断即可证明摘要成立”的解释。 | 本次实际观察；长期摘要校验责任未决。 |
| 证据时点变化 | 来源文件、校验器、矩阵实现或诊断文案变化 | 当前交接没有修订、内容摘要、观察时间或过期检测；需要重新审查和重放，不能靠保留 `format_id` 自动续期。 | 未决的新鲜度问题，不是已实现的恢复行为。 |

## 本地合成观察与复现

2026-12-03 在仓库根目录实际运行以下命令，退出状态为 `0`。`python -B` 避免写入字节码；内层 Spike-03 进程也只读取本地文件。命令没有把内联脚本保存为新的原型。

```sh
python -B - <<'PY'
import copy
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, "spikes/spike-10-integration-evidence/src")
from 数据格式选择矩阵 import build_matrix

VALID_MATRIX = Path("spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-valid.json")
INVALID_MATRIX = Path("spikes/spike-10-integration-evidence/fixtures/数据格式选择矩阵-invalid.json")
CLI = "spikes/spike-03-decomposer-contract/cli.py"
valid = json.loads(VALID_MATRIX.read_text(encoding="utf-8"))
invalid_upstream = json.loads(INVALID_MATRIX.read_text(encoding="utf-8"))

def with_json_source(source_path):
    document = copy.deepcopy(valid)
    selected = next(item for item in document["formats"] if item["format_id"] == "json")
    selected["source_path"] = source_path
    return document

cases = {
    "handoff-valid": valid,
    "handoff-upstream-invalid": invalid_upstream,
    "handoff-downstream-dangling": with_json_source(
        "spikes/spike-03-decomposer-contract/fixtures/invalid/dangling-reference.json"
    ),
    "handoff-downstream-malformed": with_json_source(
        "spikes/spike-03-decomposer-contract/fixtures/cli/malformed.json"
    ),
}
results = {}
for name, document in cases.items():
    matrix = build_matrix(document)
    result = {
        "matrix_format_ids": [item["format_id"] for item in matrix["formats"]],
        "matrix_diagnostics": matrix["diagnostics"],
        "selected_format": None,
        "validator_invoked": False,
        "validator_exit_code": None,
        "validator_stderr": None,
        "validator_diagnostics": None,
    }
    if not matrix["diagnostics"]:
        matches = [item for item in matrix["formats"] if item["format_id"] == "json"]
        if len(matches) == 1:
            selected = matches[0]
            completed = subprocess.run(
                [sys.executable, "-B", CLI, selected["source_path"]],
                capture_output=True,
                encoding="utf-8",
                check=False,
            )
            result.update({
                "selected_format": selected,
                "validator_invoked": True,
                "validator_exit_code": completed.returncode,
                "validator_stderr": completed.stderr,
                "validator_diagnostics": json.loads(completed.stdout)["diagnostics"],
            })
    results[name] = result
print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))
PY
```

实际观察到：有效案例的矩阵诊断为 `[]`、下游退出码为 `0`、下游诊断为 `[]`；上游无效案例产生上述 `empty_required_field` 且没有调用下游；悬空依赖案例保留一条 `dangling_reference` 和退出码 `1`；malformed 案例保留一条 `invalid_json` 和退出码 `2`。所有已启动的下游进程 stderr 均为空。

该命令是场景重放，不是新增的生产适配器或单元测试。任务 2.12 未要求新增或运行单元测试；本任务没有修改其他 Spike 的实现、夹具或测试，也没有把此次内联场景重放表述为既有测试套件的通过结果。

## 限制

- 本次只覆盖一个矩阵有效夹具、一个矩阵无效夹具、两个 Spike-03 失败来源及四组小型合成结果；没有真实项目分布、真实消费者、性能、跨平台或安全结论。
- 本次直接组合现有矩阵函数和 Spike-03 CLI，没有实现可复用选择器、路径约束、完整 Schema 校验、稳定跨层诊断、恢复协议或统一输出 envelope。
- 内联脚本只为当前四个案例设置门控；选择未命中、子进程无法启动、下游 stdout 不是预期 JSON 等情况没有形成稳定场景诊断，不能由成功案例外推。
- 该路径验证的是矩阵元数据中的路径可以经显式适配进入 Spike-03 文件接口，不验证自然语言输入输出摘要，不执行验收断言，也不生成追踪视图。
- 本场景没有进行 JSON/YAML 转换、同语义载荷往返、格式能力评分或默认格式选择；`json` 排在 `yaml` 前仅是排序结果。
- 本任务没有调用外部模型、付费 API 或公网服务，也没有使用外部链接作为事实依据。

## 未验证假设

- **H01：**把矩阵的 `source_path` 直接作为 Spike-03 CLI 文件参数是否具有超出机械接线的业务价值，尚未验证；本场景不据此建议长期耦合这两个字段。
- **H02：**用 `format_id == "json"` 精确选择、诊断非空即停止以及禁止回退到 sibling 是否适合未来消费者，尚未验证；它们只是本场景的保守边界。
- **H03：**矩阵的自然语言 `input_contract`/`output_contract` 是否足以帮助选择正确的下游校验器，尚未验证；当前失败变体只证明实现不会自动检查摘要。
- **H04：**分栏保留两侧诊断、调用状态、退出码和 stderr 是否足以避免消费者误读，尚无真实消费者证据。
- **H05：**Spike-03 的 `0`/`1`/`2` 退出码和诊断文案是否适合长期跨 Spike 消费仍未验证；本次可重复结果不构成兼容承诺。
- **H06：**当前整矩阵拒绝是否能降低误交接风险，或是否过度阻断有效 sibling，仍需独立消费者场景比较；本任务不选择失败策略。

## 有边界的探索性结论

当前本地合成重放支持一个窄结论：现有矩阵有效输出中的 `json.source_path` 可以在不修改两侧实现的情况下，经显式场景适配交给 Spike-03 CLI，并确定性地观察到有效、上游阻断、下游契约拒绝和 JSON 解析失败四类结果。该结论仅适用于上述文件、输入和当前实现，不证明通用跨 Spike 兼容性、跨格式无损转换或摘要语义，也不构成默认格式、Specry 架构或生产接口批准。
