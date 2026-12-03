# 依赖 DAG 环路：证据基线

## 范围

本文对应任务 5.1，只建立“依赖 DAG 环路”的可替换 Phase-0 证据基线，不批准 Specry 生产 API、存储格式、诊断协议、图算法或架构。路径均相对仓库根目录；证据来自当前仓库文件和本地合成数据，没有调用外部模型、付费 API 或公网服务。

本主题只研究 `tasks[].dependsOn` 形成的任务依赖有向图是否无环。`ideaRefs`、`architectureRefs` 和 `flowRefs` 的追溯目标不属于本主题的图；重复 unit ID 属于任务 3，未知依赖目标属于任务 6。本 change 的研究边界见 `openspec/changes/spike-08-decomposer-validator/proposal.md:24-26`、`openspec/changes/spike-08-decomposer-validator/design.md:19-24`；仓库观察、合成结果、假设和未决决策的分类要求见 `openspec/changes/spike-08-decomposer-validator/specs/decomposer-contract-validation/spec.md:27-34`。

## Evidence

### 仓库来源路径与观察结果

| 来源路径 | 可定位内容 | 仓库观察 |
| --- | --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:41-62` | 公共 ID、必填引用与可选引用定义 | 引用值是非空字符串 ID；`optionalReferences` 要求数组项唯一。这能约束 `dependsOn` 的值形状和同一数组内的重复项，但不能表达跨任务无环性。 |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:178-205` | Task 的 `dependsOn` 字段 | `dependsOn` 是可选 ID 数组；Task 的 `required` 不包含它。该 Schema 片段没有 DAG、拓扑排序、自依赖或环路约束。 |
| `spikes/spike-03-decomposer-contract/validator.py:46-114` | 通用 `_validate_references` | 当前引用检查覆盖数组与引用值形状、重复项，以及调用方提供目标集合时的精确成员检查；这里没有图遍历或环路检测。 |
| `spikes/spike-03-decomposer-contract/validator.py:144-177` | 任务 ID 收集 | validator 先按根数组收集非空字符串 ID，再进入引用检查。因此目标存在性查找不要求被依赖 Task 先出现在 `tasks` 数组中；这不是拓扑排序。 |
| `spikes/spike-03-decomposer-contract/validator.py:258-292` | Task 依赖检查 | `dependsOn` 以 `ids["tasks"]` 为目标集合调用 `_validate_references`；当前只验证依赖目标存在，没有维护访问状态、递归栈或等价的无环检查。 |
| `docs/research/spike-03-decomposer-contract/validator.md:5-15` | 校验器接口与已实现范围 | `validate_document(document)` 接收已解析值并返回诊断列表；既有说明把任务依赖描述为目标存在性检查，并说明所有 ID 先收集再检查引用。 |
| `docs/research/spike-03-decomposer-contract/validator.md:33-46` | 明示限制与未验证假设 | 第 36 行明确写着“未实现任务自依赖或依赖环检测”；第 46 行明确“依赖环规则”尚未确定，不应从该 Spike 推断生产架构。 |
| `spikes/redteam-cases/probes.py:173-291` | 独立 redteam 环检测探针 | `detect_dependency_cycle(state)` 接收 `dependencies` 映射而非 decomposition 文档；实现排序去重、确定性 DFS 找环及拓扑剩余依赖计算。无环返回 `None`，有环返回 `category/status/evidence/reason/cycles/blocked_nodes` 等字段。 |
| `spikes/redteam-cases/tests/test_dependency_cycle.py:16-112` | redteam 环检测回归 | 测试源码覆盖无环与空图、自环、多个不连通环的稳定顺序、直接与传递阻塞、未知依赖、畸形输入和输入不变性；这些断言没有调用 decomposition validator。 |
| `openspec/changes/spike-08-decomposer-validator/tasks.md:87-107` | 本主题的后续隔离任务 | 确定性逻辑、稳定诊断、边界、策略比较和跨字段组合分别留给后续任务；任务名称本身不是现有实现或已批准产品语义。 |

### 输入契约

现有 decomposition 材料包含两层不可混同的输入约定：

1. **Schema 草案约定**：输入是 JSON 文档。Task 的 `id` 必填且为非空字符串；`dependsOn` 可省略，出现时是由非空字符串 ID 组成的数组，数组本身可为空，但数组项不得重复。Schema 只定义这些局部形状，不能用“符合当前 Schema”推出依赖图是 DAG。
2. **Spike 03 手写 validator 实际输入**：`validate_document(document)` 接收已解析的 Python 值，不读取文件或解析 JSON 文本。它先收集 Task ID，再把每个 `dependsOn` 字符串与 Task ID 集合精确比较；数组顺序不妨碍目标存在性检查。

另有第三套独立接口：`spikes/redteam-cases/probes.py:173-214` 的 `detect_dependency_cycle(state)` 接收 `{"dependencies": {节点: [前置节点...]}}`，节点和依赖必须为非空字符串，且所有依赖目标都必须已声明；否则返回 `status == "insufficient_information"`。它不接收含 `ideas/architecture/flows/tasks` 的 decomposition 文档。下文 Acceptance 只针对后者，不能把 redteam 输入直接当作本主题夹具。

为形成可判定的隔离实验，下文 Acceptance 暂用以下**探索性图工作定义**：每个具有唯一、非空字符串 `id` 的 Task 是一个顶点；若 `/tasks/i/dependsOn/j` 的值为 Task B 的 ID，则建立一条从当前 Task A 到 Task B 的有向边 `A → B`，表示“A 依赖 B”。省略 `dependsOn` 表示没有出边。自依赖形成长度为一的环；沿有向边能够重新回到已访问的当前路径顶点即为环。重复 ID、无效 ID 和未知目标先排除在本主题的独立输入之外，避免把其他主题的诊断混入环路判据。

### 输出契约

现有 `validate_document(document)` 返回诊断字典列表，每项具有 `code`、RFC 6901 `path` 和 `message`。未知依赖目标当前可归入 `dangling_reference`，路径指向具体的 `/tasks/<index>/dependsOn/<dependencyIndex>` 元素；该分类回答“目标是否存在”，不回答“已知目标之间是否有环”。

Spike 03 decomposition validator 没有现成的依赖环路诊断码、环路位置、消息或排序约定。没有诊断时返回 `[]`，但这只表示当前手写子集未报告问题；尤其在未实现图遍历的情况下，`[]` 不能作为无环性的证明。

独立 redteam 探针则返回另一套输出：无环为 `None`；有环为包含 `category == "循环依赖"`、`status == "detected"`、环路径 `cycles`、证据路径 `evidence` 和 `blocked_nodes` 等字段的字典，见 `spikes/redteam-cases/probes.py:239-291`。它证明仓库已有可审查的环检测算法与合成回归，但不证明该算法已接入 `tasks[].dependsOn`，也不能把 `cycles/evidence` 直接当成 validator 的 `code/path/message` 契约。下文 Acceptance 只要求后续 decomposition 原型把环路与其他诊断区分并给出可定位结果，不在任务 5.1 提前固定任务 5.6 才定义的稳定错误码、精确消息和排序协议。

### 本地合成观察

以下只读探测从仓库根目录执行；`-I -B` 避免写入字节码，未创建夹具、原型或测试文件。`valid` 是一条 `task.synthetic.dag.a → task.synthetic.dag.b` 的无环链，同时作为下文 Acceptance 的共同有效输入：

```bash
python -I -B - <<'PY'
import copy
import json
import runpy

validate_document = runpy.run_path("spikes/spike-03-decomposer-contract/validator.py")["validate_document"]
valid = {
    "ideas": [{"id": "idea.synthetic.dag", "statement": "Synthetic idea."}],
    "architecture": [{
        "id": "architecture.synthetic.dag",
        "ideaRefs": ["idea.synthetic.dag"],
        "kind": "decision",
        "status": "confirmed",
        "statement": "Synthetic architecture decision.",
    }],
    "flows": [{
        "id": "flow.synthetic.dag",
        "architectureRefs": ["architecture.synthetic.dag"],
        "description": "Synthetic flow.",
    }],
    "tasks": [
        {
            "id": "task.synthetic.dag.a",
            "flowRefs": ["flow.synthetic.dag"],
            "dependsOn": ["task.synthetic.dag.b"],
            "description": "Synthetic task A.",
            "assertions": [{
                "description": "Run synthetic check A.",
                "expected": "Synthetic check A passes.",
            }],
        },
        {
            "id": "task.synthetic.dag.b",
            "flowRefs": ["flow.synthetic.dag"],
            "description": "Synthetic task B.",
            "assertions": [{
                "description": "Run synthetic check B.",
                "expected": "Synthetic check B passes.",
            }],
        },
    ],
}
self_cycle = copy.deepcopy(valid)
self_cycle["tasks"][0]["dependsOn"] = ["task.synthetic.dag.a"]
two_node_cycle = copy.deepcopy(valid)
two_node_cycle["tasks"][1]["dependsOn"] = ["task.synthetic.dag.a"]
for name, document in (
    ("valid_chain", valid),
    ("self_cycle", self_cycle),
    ("two_node_cycle", two_node_cycle),
):
    before = copy.deepcopy(document)
    diagnostics = validate_document(document)
    print(json.dumps({
        "case": name,
        "diagnostics": diagnostics,
        "unchanged": document == before,
    }, ensure_ascii=False, sort_keys=True))
PY
```

2026-12-03 实际输出：

```jsonl
{"case": "valid_chain", "diagnostics": [], "unchanged": true}
{"case": "self_cycle", "diagnostics": [], "unchanged": true}
{"case": "two_node_cycle", "diagnostics": [], "unchanged": true}
```

这些结果只代表现有 Spike 03 validator 对三个内联合成输入的实际行为：有效链、自环和双节点环都返回零诊断，输入均未改变。两个环路结果的零诊断是当前缺少环路检查的观察，不表示这些输入是 DAG，也不表示 Spike 08 已实现原型。

## Unknown

1. **decomposition 多节点及多环路的长期诊断粒度、规范定位与排序尚未决定。**Spike 03 validator 只提供引用元素级 `code/path/message` 诊断；redteam 探针虽有 `cycles/evidence/blocked_nodes`，却没有 decomposition 的稳定错误码或 RFC 6901 依赖元素路径。仓库尚未规定 validator 对一个环应报告一次还是逐边报告、规范起点如何选取、是否结构化返回全部环节点，以及多个独立或重叠环路如何与其他诊断排序。下文 A3 为让单个双节点环可判定，暂定只返回一个环路诊断并允许定位到环上任一依赖元素；这不决定多环聚合、规范起点或跨主题排序，也不把 redteam 输出或该临时选择提升为产品协议。后续稳定诊断与排序任务需要单独验证这些选择。

## Acceptance

以下是后续 Spike 08 原型的**探索性验收预期**，不是当前 Spike 03 已满足的行为，也不是已批准产品契约。共同有效输入为上述本地探测中的 `valid` 值；每个无效案例都从它的深拷贝开始，只修改指定 `dependsOn`。所有 Task ID 唯一且所有依赖目标存在，从而排除重复 ID 与悬空引用诊断。

| 编号 | 合成输入变化 | 可判定预期输出 | 当前 Spike 03 观察 |
| --- | --- | --- | --- |
| A1 | 不修改共同有效输入；唯一依赖边为 `task.synthetic.dag.a → task.synthetic.dag.b` | 返回 `[]`，且校验前后输入相等。 | 已满足：本地探测返回 `[]`，输入未变；这只确认共同输入未触发其他已实现诊断。 |
| A2 | 只把 `/tasks/0/dependsOn` 改为 `["task.synthetic.dag.a"]`，形成 A 自环 | 返回且仅返回一个环路诊断；`code` 为非空字符串且不等于 `dangling_reference`，`path == "/tasks/0/dependsOn/0"`，`message` 明确包含 `task.synthetic.dag.a`；输入不被修改。 | 未满足：本地探测返回 `[]`，自环被静默接受。 |
| A3 | 保留共同输入的 `A → B`，只把 `/tasks/1/dependsOn` 改为 `["task.synthetic.dag.a"]`，增加 `B → A` 并形成双节点环 | 返回且仅返回一个环路诊断；`code` 为非空字符串且不等于 `dangling_reference`，`path` 是 `/tasks/0/dependsOn/0` 或 `/tasks/1/dependsOn/0`，`message` 明确包含 `task.synthetic.dag.a` 和 `task.synthetic.dag.b`；输入不被修改。 | 未满足：本地探测返回 `[]`，双节点环被静默接受。 |

A1 可区分“无环输入不被误报”，A2 可区分“只做目标存在性检查”与“识别自环”，A3 进一步区分“只比较任务自身 ID”与“沿多条边检测环”。三例都要求连续两次调用返回完全相同的结果，并断言诊断总数与输入不变性，避免以“至少出现一个相关错误”作为宽松判据。A3 的两个允许路径都是确定集合的成员，既可机器判定，又不提前选择规范环路起点。

## 限制

- 证据只覆盖当前 Spike 03 Schema、手写 validator、既有研究说明、redteam 探针及其测试源码，以及三个内联合成输入；未使用真实项目数据、外部 Schema 引擎、外部模型或网络服务。
- redteam 结果在本任务中是仓库源码与测试断言观察，没有重跑其套件；它不构成 decomposition 集成、递归深度、规模或性能证据，也不表示应原样复用其算法和输出。
- decomposition 合成探测只覆盖两个 Task、一条有效边、一个自环和一个双节点环；未覆盖空任务集、长链、多个独立环、重叠环、多个出边、Task 数组重排、重复 ID、未知目标、无效字段、Unicode 规范化、深度、规模或性能。
- A1 的零诊断只表示当前手写子集接受该输入，不证明完整 JSON Schema 校验通过；A2 与 A3 的零诊断也不是可接受性的产品结论。
- 本任务没有创建 Spike 08 夹具、原型或单元测试。任务 5.1 未要求新增测试；为检查既有本地回归，2026-12-03 实际运行 `python -B -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，结果为 `Ran 154 tests in 5.462s`、`OK`，无失败、错误或跳过。该结果只代表现有套件通过，不是本主题环路行为的验收，耗时也不是性能目标。

## 未验证假设

- Acceptance 暂定以 `A → B` 表示“A 依赖 B”；真实执行器是否采用相反存储方向、是否需要拓扑输出，以及省略 `dependsOn` 是否始终等价于空出边集，尚未验证。
- 验收例暂定 Task ID 使用原始字符串精确相等，且输入中的 ID 唯一、依赖目标均存在；真实 ID 等价规则，以及重复或无效 ID 下图顶点如何构造，仍属其他主题和后续组合问题。
- A2 与 A3 暂定一个简单环只产生一个诊断、消息保留相关 ID，并复用 `code`、RFC 6901 `path` 和 `message` 形状；其长期机器消费、本地化、行列信息映射及跨版本兼容需求尚未评估。
- 所有验收预期都以输入已完成 JSON 解析为前提；解析失败、重复键、循环 Python 对象和非 JSON Python 值是否共用诊断协议不在本主题基线内。
- 这些验收例只用于可替换的隔离 Spike，不构成已批准的 Specry DAG 语义、校验器分解方式、诊断协议或架构。
