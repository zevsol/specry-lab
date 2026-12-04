# 查看既有 YAML 的入口：证据基线

> 范围：这是可替换的 Phase-0 研究基线，不是已批准的 Specry 产品流程、生产 API、导航或架构。当前仓库证据支持“从明确路径只读加载并校验一份本地合成 YAML”，不支持“用户已经拥有可发现的 YAML 查看入口”。本任务未新增原型或单元测试，也未读取真实用户资料。

## Evidence

### 仓库观察与来源路径

| 仓库来源 | 直接观察 | 结论边界 |
| --- | --- | --- |
| `spikes/spike-01-yaml-projector/loader.py:30-44` | 既有 Python API `load_project(path, *, max_slice_lines=50)` 接受 `str` 或 `Path`，返回 `LoadResult`；`LoadResult` 包含 `document`、`diagnostics`，`valid` 等于诊断元组为空。 | 这是 Spike 01 的实验性加载/校验入口，不是已经接入产品的查看命令或页面。 |
| `spikes/spike-01-yaml-projector/loader.py:45-78` | 入口用 UTF-8 读取指定文件，以 PyYAML `SafeLoader` 取得单个 YAML 文档；YAML 解析错误可形成 `invalid-yaml` 诊断，正常解析后继续执行项目校验。 | 返回值不包含原始 YAML 文本，不负责语法高亮、渲染、文件发现或文件选择。 |
| `spikes/spike-01-yaml-projector/loader.py:14-27`、`spikes/spike-01-yaml-projector/loader.py:363-372` | 每条 `Diagnostic` 具有 `code`、`path`、`message`、`source`、`line`、`column`；字符串形式可包含来源文件和行列号。 | 诊断可定位不等于用户能从某个界面进入源文件，也不证明错误文案已被用户理解。 |
| `spikes/spike-01-yaml-projector/README.md:32-44`、`spikes/spike-01-yaml-projector/README.md:73-96` | 实验记录把顶层结构限定为 `operations`、`data_nodes`、`slices` 三个记录列表，并展示 `load_project("fixtures/dangling-reference.yaml")` 的调用及诊断打印方式。 | 这些字段和关系仅属于 Spike 01，不是已批准的 Specry 数据模型；示例代码也不是独立 CLI 契约。 |
| `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml:1-26`、`spikes/spike-01-yaml-projector/tests/test_loader.py:34-45` | 已有本地合成有效夹具；现有测试断言两次加载相等、无诊断，且切片 ID 顺序为 `slice.web-checkout`、`slice.mobile-checkout`。 | 只证明该小型单文件样例的确定性加载，不覆盖真实项目、跨文件组合或查看体验。 |
| `spikes/ux-prototypes/cli_flow.py:36-42`、`spikes/ux-prototypes/cli_flow.py:160-170` | UX 脚本中的 `preview` 是“人工确认前的影响”文本预览，命令参数为 confirmation ID；可用命令没有 YAML 路径或 YAML 查看命令。 | 不能把这里的 `preview` 更名为“查看既有 YAML”的既有能力。 |
| `spikes/ux-prototypes/runner.py:15-28`、`spikes/ux-prototypes/runner.py:160-176` | UX 统一 CLI 只接受 `dialogue`、`cli`、`canvas`、`background` 形态参数，没有项目或 YAML 文件路径参数。 | 该运行器不能作为从命令行打开指定既有 YAML 的证据。 |
| `docs/research/spike-14-ux-validation-kit/findings/topic-01-recovery.md:11`、`docs/research/spike-14-ux-validation-kit/findings/topic-01-recovery.md:73-75` | Topic 01 的 YAML 页面明确只对内存 Idea 草稿做合成文本序列化，没有读取既有 YAML 或接入解析器。 | 该页面不是 Topic 02 的已完成入口，不能据其声称既有 YAML 文件已可查看。 |

### 输入输出契约

以下只整理**现有 Spike 01 代码入口**的可观察契约，供后续本地合成实验复核；不另设产品级“查看 YAML”API。

**输入**

- 必填 `path`：指向一个本地 YAML 文件的 `str` 或 `Path`；当前实现按 UTF-8 读取。
- 可选 `max_slice_lines`：非负整数，默认 `50`；这是 Spike 01 的实验阈值，不是查看入口的通用产品规则。
- 当前项目校验期望顶层为 mapping，并包含列表类型的 `operations`、`data_nodes`、`slices`。本基线的有效案例固定使用 `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml`，其中数据全部为合成数据。

**输出**

- 返回 `LoadResult(document=..., diagnostics=...)`；无诊断时 `valid is True`，有诊断时 `valid is False`。
- `document` 是解析后的 Python 数据；`diagnostics` 是 `Diagnostic` 元组。诊断字段为 `code`、`path`、`message`、`source`、`line`、`column`。
- 对有效夹具，预期 `diagnostics == ()`，切片 ID 保持声明顺序 `["slice.web-checkout", "slice.mobile-checkout"]`。
- 该 API 不返回原始 YAML 文本，不定义标准输出格式、进程退出码、页面状态、文件列表或“入口已发现”状态。空调用方代码中的 `print` 不属于 `load_project` 自身行为。

### 本地只读复核：观察结果

在仓库根目录实际运行以下命令；`PYTHONDONTWRITEBYTECODE=1` 用于避免生成字节码文件，探针只读取仓库已有合成夹具，没有调用外部模型、付费 API 或公网服务。

```bash
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
import sys
from pathlib import Path

spike = Path("spikes/spike-01-yaml-projector").resolve()
sys.path.insert(0, str(spike))
from loader import load_project

path = spike / "fixtures" / "shared-operation.yaml"
before = path.read_bytes()
result = load_project(path)
observation = {
    "valid": result.valid,
    "diagnostics": [str(item) for item in result.diagnostics],
    "slice_ids": [item["id"] for item in result.document["slices"]],
    "source_unchanged": path.read_bytes() == before,
}
assert observation == {
    "valid": True,
    "diagnostics": [],
    "slice_ids": ["slice.web-checkout", "slice.mobile-checkout"],
    "source_unchanged": True,
}
print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
PY
```

实际标准输出为：

```json
{"diagnostics": [], "slice_ids": ["slice.web-checkout", "slice.mobile-checkout"], "source_unchanged": true, "valid": true}
```

这表示本次调用满足 A-01 的代码层断言，且调用前后的源文件字节相同。它不是新增单元测试，也没有验证任何用户界面或入口发现过程。

### 限制

- `load_project` 是显式路径的加载/校验 API，不提供文件发现、项目选择、原始文本展示或图形渲染；不能把它直接描述为完整 UX 入口。
- 文件读取发生在 YAML 异常处理之前，见 `spikes/spike-01-yaml-projector/loader.py:45-47`。因此路径不存在、读取权限或 UTF-8 解码问题不能依据当前代码宣称会转换为结构化 `Diagnostic`；本任务也未对这些分支做实验。
- 本地探针只覆盖一个有效、单文件、合成夹具；没有覆盖无效 YAML、缺失文件、跨文件引用、大型文件、并发修改或真实项目分布。
- “源文件字节未变”只适用于本次调用前后比较，不证明更长时间内的并发一致性、持久化语义或版本历史能力。
- 未执行真实用户研究，没有入口发现率、任务完成率、理解度、耗时或满意度证据；有效加载不等于用户能发现或理解查看入口。

## Unknown

**U-01：用户从哪个可发现入口选择哪份既有 YAML，以及该选择如何交接为 `load_project` 所需路径？**

现有加载器要求调用方已经提供 `path`；所检查的 UX 统一运行器只选择交互形态，Topic 01 又明确没有读取既有 YAML。仓库证据因此无法回答入口位于项目摘要、文件列表、命令参数还是其他位置，也无法回答当前项目与 YAML 路径的对应关系。在该未知项解决前，不得把 A-01 的“指定路径加载成功”写成“用户已能从产品入口查看既有 YAML”。相关来源：`spikes/spike-01-yaml-projector/loader.py:40-46`、`spikes/ux-prototypes/runner.py:160-176`、`docs/research/spike-14-ux-validation-kit/findings/topic-01-recovery.md:11`。

## 未验证假设

- **H-01：**显式本地路径可能是后续最小合成探针的低复杂度起点，但它是否适合作为真实用户入口尚未验证；这不构成路由或信息架构决策。
- **H-02：**解析后的 `document` 与可定位诊断可能为后续只读查看实验提供数据，但用户需要原始 YAML、解析投影还是两者并列，尚未验证；本基线不替产品选择展示形态。

## Acceptance

### A-01：指定路径的有效既有 YAML 被确定性加载且不改变源文件字节

- **Given** 本地存在 `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml`，其内容为仓库已声明的合成数据；调用前记录该文件字节。
- **When** 在仓库根目录执行“本地只读复核”中的命令，通过 `load_project(path)` 加载该文件。
- **Then** 命令退出码为 0，标准输出为上述 JSON（允许 JSON 格式化空白差异）：`valid` 为 `true`，`diagnostics` 为空数组，`slice_ids` 严格等于 `["slice.web-checkout", "slice.mobile-checkout"]`，`source_unchanged` 为 `true`。
- **And** 结论只能记录为“指定路径的 YAML 已被有效加载且本次调用未改变源文件字节”，不得记录为“已提供用户可发现入口”“已显示原始 YAML”“项目已持久化”或“真实用户已完成查看”。

判定依据：`spikes/spike-01-yaml-projector/loader.py:30-78`、`spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml:1-26`、`spikes/spike-01-yaml-projector/tests/test_loader.py:34-45`。本任务已实际运行该探针并得到上述结果；未运行或新增 Spike 14 单元测试，因为任务 2.1 只要求建立证据基线。
