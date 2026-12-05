# 查看既有 YAML 的入口：支持证据、假设与未决项

> 范围：这是可替换的 Phase-0 研究结论，不是已批准的 Specry 产品流程、生产 API、导航或架构。“查看既有 YAML 的入口”是本 Spike 的主题名称；当前 Spike 14 代码只读取并校验既有 YAML 合成数据的 JSON 表示，不解析 YAML 语法，也不证明已经提供用户可发现的查看入口。

## 结论边界

现有仓库材料与本地合成实验支持以下有限结论：Spike 01 存在按显式路径加载并校验一份本地合成 YAML 的实验性 API；Spike 14 原型则能对所选 JSON 表示进行确定性的只读加载与结构校验，在有效、无效和边界案例上返回稳定、可定位的诊断，并在所测调用前后保持源文件字节或输入对象不变。

这些结果不能证明用户已经能够发现入口、选择文件、查看原始 YAML、理解诊断或完成修复，也不能替 Specry 决定信息架构、展示形态、诊断呈现策略、切片阈值或性能契约。

## 支持证据

### 仓库观察

| 来源 | 支持内容 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-01-yaml-projector/loader.py:30-78` | 既有 `load_project(path, *, max_slice_lines=50)` 接受显式本地路径，返回解析后的 `document` 和 `diagnostics`；YAML 解析错误可形成诊断。 | 这是 Spike 01 的加载/校验实验，不是已接入产品的文件选择、原始文本查看或页面入口。 |
| `spikes/spike-01-yaml-projector/fixtures/shared-operation.yaml:1-26`、`spikes/spike-01-yaml-projector/tests/test_loader.py:34-45` | 既有合成 YAML 的有效加载、空诊断和切片声明顺序已有测试。 | 只覆盖一个小型、单文件合成样例，不覆盖真实项目或查看体验。 |
| `spikes/ux-prototypes/cli_flow.py:36-42`、`spikes/ux-prototypes/runner.py:160-176` | 所检查的 UX 脚本没有接收 YAML 文件路径的查看命令；其中 `preview` 是确认前影响预览。 | 不能把既有 `preview` 或交互形态参数解释为“查看既有 YAML”的已完成入口。 |
| `docs/research/spike-14-ux-validation-kit/findings/topic-01-recovery.md:11` | Topic 01 的 YAML 页面只序列化内存 Idea 草稿，没有读取既有 YAML。 | 该页面不能作为 Topic 02 已实现文件查看能力的证据。 |

以上基线、输入输出契约和首次只读探针记录于 `docs/research/spike-14-ux-validation-kit/topics/查看既有-yaml-的入口.md`。Spike 01 与 Spike 14 是两个隔离实验；前者的 YAML 加载结果不能被冒充为后者已经实现 YAML 解析。

### 本地合成实验观察

以下均为 2026-12-04 的本地代码行为或本次实际重放结果，不是真实用户观察。表中的实现与测试路径均相对于 `spikes/spike-14-ux-validation-kit/`。

| 合成输入或实验 | 实际支持的行为 | 对应代码与测试 |
| --- | --- | --- |
| `查看既有-yaml-的入口-valid.json`：一个操作、两个数据节点和两个切片，引用完整 | `load_project` 两次返回相等结果，`diagnostics == ()`，解析文档与夹具一致，切片 ID 保持 `slice.web-checkout`、`slice.mobile-checkout` 顺序；调用前后文件字节相同。 | `src/查看既有_yaml_的入口.py:35-54`；`tests/test_查看既有_yaml_的入口.py` 的 `test_valid_fixture_loads_deterministically_and_preserves_source` |
| `查看既有-yaml-的入口-invalid.json`：操作输入引用未定义的 `data.missing` | 返回且只返回 `missing-reference`，路径为 `operations[0].input_ids[0]`，消息包含缺失 ID 和拥有者 `op.submit-order`；来源路径保留，`line`、`column` 均为 `None`，源文件字节不变。 | `src/查看既有_yaml_的入口.py:285-315`；`tests/test_查看既有_yaml_的入口.py` 的 `test_invalid_fixture_has_precise_actionable_diagnostic` |
| `查看既有-yaml-的入口-boundary-empty-reference.json`：同一输入引用为 `""` | 返回且只返回 `invalid-reference`，路径为 `operations[0].input_ids[0]`，消息指出需要非空字符串 ID；源文件字节不变。 | `tests/test_查看既有_yaml_的入口.py` 的 `test_empty_reference_boundary_has_precise_diagnostic` |
| `查看既有-yaml-的入口-boundary-slice-lines.json`：切片 `line_count` 为 50、51 | 默认上限 50 时，只给 51 行切片返回 `slice-too-large`，路径为 `slices[1].line_count`；显式上限 51 时空诊断，输入对象不变。 | `src/查看既有_yaml_的入口.py:208-242`；`tests/test_查看既有_yaml_的入口.py` 的 `test_slice_line_limit_allows_fifty_and_rejects_fifty_one` |
| 内联合成的多缺陷及对象键重排输入 | 诊断按 `(path, code, message)` 稳定排序；重排对象键不改变诊断元组。另有非 mapping 根、缺失/无效 ID 和非列表集合的精确诊断断言。 | `src/查看既有_yaml_的入口.py:57-205`；`tests/test_查看既有_yaml_的入口.py` 的 `test_multiple_diagnostics_have_stable_sorted_order`、`test_schema_and_id_diagnostics_have_precise_codes_and_locations` |
| 五个固定夹具比较 `all_diagnostics` 与 `first_diagnostic` | 本次重放的 A/B 诊断数量依次为 `0/0`、`1/1`、`1/1`、`1/1`、`2/1`，所有案例均为 `input_unchanged: true`。只有双缺陷案例的呈现数量不同。 | `src/compare_查看既有_yaml_的入口.py`、`tests/test_查看既有_yaml_的入口_comparison.py`、`docs/research/spike-14-ux-validation-kit/comparisons/查看既有-yaml-的入口.md` |
| 1、10、100 个操作的规模阶梯，每档重复 5 次 | 本次重放 stdout 可解析为 JSON，三档诊断数为 `0、0、0`，`performance_target` 为 `null`；三档分别生成 2、20、200 个数据节点和 1、10、100 个切片。 | `benchmarks/bench_查看既有_yaml_的入口.py`、`tests/test_查看既有_yaml_的入口_benchmark.py`、`docs/research/spike-14-ux-validation-kit/benchmarks/查看既有-yaml-的入口.md` |

`first_diagnostic` 的实现是先执行完整 `validate_project(document)`，再取 `[:1]`；它不是首个错误即停，不能据此声称减少校验工作或提高性能。规模阶梯只测量内存校验函数，墙钟耗时不是确定性结果，本总结不把耗时数值当作性能目标。

## 引用夹具与代码文件

下列路径均相对于 `spikes/spike-14-ux-validation-kit/`。本次已逐项检查，5 个夹具和 6 个实现/测试文件均存在。

### 合成夹具

| 文件 | 用途 |
| --- | --- |
| `fixtures/查看既有-yaml-的入口-valid.json` | 引用完整的最小有效 JSON 表示。 |
| `fixtures/查看既有-yaml-的入口-invalid.json` | 未定义数据节点引用的单缺陷案例。 |
| `fixtures/查看既有-yaml-的入口-boundary-empty-reference.json` | 空字符串引用边界案例。 |
| `fixtures/查看既有-yaml-的入口-boundary-slice-lines.json` | 50/51 行相邻边界与可配置阈值案例。 |
| `fixtures/查看既有-yaml-的入口-comparison-multiple-errors.json` | 缺失引用与 51 行切片同时存在的双缺陷比较案例。 |

### 实现与测试

| 文件 | 用途 |
| --- | --- |
| `src/查看既有_yaml_的入口.py` | 显式路径 JSON 加载、只读项目校验和稳定诊断。 |
| `src/compare_查看既有_yaml_的入口.py` | 对五个固定夹具重放两种诊断结果投影。 |
| `benchmarks/bench_查看既有_yaml_的入口.py` | 生成固定三档规模阶梯和机器可读计时结果。 |
| `tests/test_查看既有_yaml_的入口.py` | 有效、无效、边界、稳定排序和结构/ID 诊断测试。 |
| `tests/test_查看既有_yaml_的入口_comparison.py` | 两种诊断投影、输入不变性和重复运行一致性测试。 |
| `tests/test_查看既有_yaml_的入口_benchmark.py` | 阶梯、合成输入、计数字段、无性能目标及 stdout JSON 测试。 |

字段关系、诊断码、阈值和排序约定另见 `spikes/spike-14-ux-validation-kit/README.md`。

## 限制

- 所有新增实验都使用本地合成数据；样本不能代表真实项目文本、错误分布、文件规模或用户行为。
- Spike 14 的 `load_project` 使用 `json.load`，只处理上述 JSON 表示；它不解析 YAML 语法，不返回或展示原始 YAML 文本，也不提供文件发现、选择、图形渲染或页面状态。
- 结构路径与来源文件路径不能替代物理行列号；当前 JSON 加载没有建立行列索引，不能据此宣称用户能定位到源文本。
- 无效和边界案例只覆盖所选缺失引用、空字符串、50/51 行和额外内联结构缺陷；没有覆盖全部类型、缺失字段、跨文件关系、畸形 JSON、缺失文件、编码或权限错误。
- “源文件不变”只指所测调用前后的字节比较，“输入不变”只指当前内存只读校验；两者都不证明并发一致性、持久化语义或版本历史能力。
- 对比实验没有测量渲染成本、真实错误恢复或诊断理解度；基准没有测量 YAML/JSON 文件 I/O、CLI 启动、序列化、渲染、持久化、内存或端到端交互。
- 基准的输入与规模阶梯可重复，但墙钟耗时受环境和负载影响；每档五样本的结果不能证明复杂度、趋势稳定性或统计显著性，本实验也没有性能目标。
- 单测通过只证明当前实现满足这些合成断言，不证明入口发现率、任务完成率、耗时、理解度、满意度或恢复能力。
- 本总结没有执行真实用户研究，没有调用外部模型、付费 API 或公网服务。

## 未验证假设

- **H-01：**显式本地路径可能是低复杂度的实验起点，但它是否适合作为真实用户入口尚未验证；这不构成路由或信息架构决策。
- **H-02：**解析后的 `document` 与可定位诊断可能支持后续只读查看实验，但用户需要原始 YAML、解析投影还是两者并列，尚未验证。
- **H-03：**错误码、结构路径和包含拥有者 ID 的消息可能帮助后续修复，但用户能否发现、理解并据此完成修复尚未验证。
- **H-04：**完整诊断可能帮助一次修复多个问题，也可能增加信息负担；仅呈现首条诊断可能减少一次阅读量，也可能增加往返。两种影响都没有用户证据。
- **H-05：**沿用 50 行默认上限便于与 Spike 01 对照，但该值是否适合真实项目、是否应展示以及如何配置，尚未验证。
- **H-06：**当前固定规模阶梯可能适合后续回归观察，但它是否覆盖有代表性的规模、文本长度、集合比例和错误分布尚未验证。

## 未决项

- **U-01：可发现入口与文件交接。** 用户从项目摘要、文件列表、命令参数还是其他位置进入，如何选择一份既有 YAML，以及选择结果如何交接为显式路径，均未决定或验证。
- **U-02：查看内容与完成条件。** 应展示原始 YAML、解析投影、诊断或它们的组合，以及什么状态算“查看完成”，仍需独立的产品与 UX 决策。
- **U-03：诊断呈现策略。** 完整列表、逐条呈现或其他方式，以及当前字典序是否适合展示，仍需通过可执行任务观察其理解和恢复效果。
- **U-04：校验与失败边界。** 切片阈值、源文本定位、文件不存在、编码/解析失败及跨文件关系应如何处理，没有由本 Spike 裁决。
- **U-05：真实使用与性能边界。** 入口发现和查看任务的成功指标、是否需要性能预算、是否扩大规模及缺陷输入阶梯，均需独立决策和验证。

## 复现命令

在仓库根目录运行；所有输入均为上述本地合成夹具或确定性内存合成数据，不需要网络凭据。

### 检查夹具 JSON 语法

```bash
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-valid.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-invalid.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-boundary-empty-reference.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-boundary-slice-lines.json
python -m json.tool spikes/spike-14-ux-validation-kit/fixtures/查看既有-yaml-的入口-comparison-multiple-errors.json
```

这些命令只验证 JSON 语法，不验证 Schema、业务有效性、YAML 解析或查看入口。

### 核验引用的夹具与代码文件

```bash
python - <<'PY'
from pathlib import Path

root = Path("spikes/spike-14-ux-validation-kit")
relative_paths = (
    "fixtures/查看既有-yaml-的入口-valid.json",
    "fixtures/查看既有-yaml-的入口-invalid.json",
    "fixtures/查看既有-yaml-的入口-boundary-empty-reference.json",
    "fixtures/查看既有-yaml-的入口-boundary-slice-lines.json",
    "fixtures/查看既有-yaml-的入口-comparison-multiple-errors.json",
    "src/查看既有_yaml_的入口.py",
    "src/compare_查看既有_yaml_的入口.py",
    "benchmarks/bench_查看既有_yaml_的入口.py",
    "tests/test_查看既有_yaml_的入口.py",
    "tests/test_查看既有_yaml_的入口_comparison.py",
    "tests/test_查看既有_yaml_的入口_benchmark.py",
)
missing = [path for path in relative_paths if not (root / path).is_file()]
assert not missing, f"missing files: {missing}"
print(f"verified {len(relative_paths)} referenced fixture/code files")
PY
```

本次实际输出为 `verified 11 referenced fixture/code files`。这只核验文件存在，不替代行为测试。

### 重放诊断策略比较

```bash
python spikes/spike-14-ux-validation-kit/src/compare_查看既有_yaml_的入口.py
```

stdout 是确定性 JSON。本次实际结果为：五个案例的 A/B 诊断数量依次是 `0/0`、`1/1`、`1/1`、`1/1`、`2/1`，所有 `input_unchanged` 均为 `true`。

### 重放规模阶梯

```bash
python spikes/spike-14-ux-validation-kit/benchmarks/bench_查看既有_yaml_的入口.py
```

stdout 是机器可读 JSON。本次实际结果为：规模阶梯 `[1, 10, 100]`，每档重复 5 次，三档诊断数均为 0，`performance_target` 为 `null`。耗时样本可随运行环境变化，不设通过或失败阈值。

### 运行全套单元测试

```bash
python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

本次实际执行结果为 `Ran 45 tests in 0.727s`、`OK`，命令退出码为 0。测试覆盖上述五个具名夹具以及额外的内联合成输入，并从本地实现、比较和基准模块导入代码；未使用网络凭据或外部服务。
