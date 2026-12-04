# 查看既有 YAML 的入口：两种诊断处理策略比较

> 范围：这是可替换的 Phase-0 合成实验，不是已批准的 Specry 产品流程、生产 API、导航或架构。比较只覆盖既有 YAML 合成数据的 JSON 表示之只读校验与诊断结果呈现，不表示已经实现 YAML 解析、文件选择、原始文本展示或用户可发现的查看入口。

## 比较方法与固定输入

两种策略对每个案例使用同一 JSON 文件的独立深拷贝，不引入其他输入：

- **A：`all_diagnostics`**：执行 `validate_project(document)`，保留按 `(path, code, message)` 排序的完整诊断元组。这是现有 Spike 14 校验行为。
- **B：`first_diagnostic`**：执行 `validate_project(document)[:1]`，先执行同一完整校验，再只呈现首条诊断。它是本任务的实验性结果投影，**不是首个错误即停**，没有减少校验工作。

五个固定输入均位于 `spikes/spike-14-ux-validation-kit/fixtures/`：既有有效、无效、空引用和 50/51 行边界夹具，加上本任务新增的 `查看既有-yaml-的入口-comparison-multiple-errors.json`。最后一个夹具在有效输入上仅注入两个缺陷：未定义的数据节点引用 `data.missing`，以及第二个切片的 `line_count: 51`。复现脚本为 `spikes/spike-14-ux-validation-kit/src/compare_查看既有_yaml_的入口.py`。

## 观察结果

以下为 2026-12-04 使用本地 Python 3.14.4 对固定合成输入的实际运行结果，不是真实用户观察。表中的“输入不变”指该策略所用深拷贝在校验后仍与原始 JSON 对象相等。

| 输入（A、B 共用） | 观察：A 完整诊断 | 观察：B 首条诊断 | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `查看既有-yaml-的入口-valid.json`：引用完整，切片行数为 50、12 | 0 条诊断；输入不变 | 0 条诊断；输入不变 | 本例没有输出差异，也没有可据以判断交互成本的证据 | 只说明该 JSON 表示通过当前项目校验，不能称为 YAML 已展示或查看任务已完成 |
| `查看既有-yaml-的入口-invalid.json`：`operations[0].input_ids[0]` 为 `data.missing` | 1 条：`missing-reference`，路径 `operations[0].input_ids[0]`；输入不变 | 与 A 完全相同的 1 条诊断；输入不变 | 单缺陷时 B 没有减少诊断数量；两种结果提供相同结构定位 | 只覆盖一个缺失数据节点引用，未验证使用者能否理解或修复 |
| `查看既有-yaml-的入口-boundary-empty-reference.json`：同一输入引用路径为 `""` | 1 条：`invalid-reference`，路径 `operations[0].input_ids[0]`；输入不变 | 与 A 完全相同的 1 条诊断；输入不变 | 单缺陷时仍无呈现差异 | 只覆盖空字符串，不覆盖空白字符串、缺失字段、其他类型或缺失文件 |
| `查看既有-yaml-的入口-boundary-slice-lines.json`：切片行数为 50、51，默认上限 50 | 1 条：`slice-too-large`，路径 `slices[1].line_count`；输入不变 | 与 A 完全相同的 1 条诊断；输入不变 | 两种策略都保留同一阈值诊断；本例没有列表长度取舍 | 只覆盖 50/51 这对相邻值和默认上限，不代表其他阈值、规模或性能边界 |
| `查看既有-yaml-的入口-comparison-multiple-errors.json`：缺失引用与 51 行切片同时存在 | 2 条，顺序为 `operations[0].input_ids[0]` 的 `missing-reference`、`slices[1].line_count` 的 `slice-too-large`；输入不变 | 1 条，仅保留 `operations[0].input_ids[0]` 的 `missing-reference`；输入不变 | A 同时保留两个已知修复点，但输出项更多；B 输出较短，却不呈现切片问题，后续仍需再次校验才能发现 | 仅证明这个双缺陷案例的列表差异；B 仍执行完整校验，不能据此声称失败更快、更省资源或更易恢复 |

在这五个固定案例上，两种策略的通过/拒绝结果一致，唯一可观察差异是双缺陷案例的诊断数量由 2 条变为 1 条。该结果不足以替 Specry 选择诊断呈现策略。

## 结论限制

- 结论只适用于当前 `validate_project`、上述五个合成案例和本次结果投影，不代表真实项目分布、全部无效输入或既有 Spike 01 的完整行为。
- 输入是 JSON 表示，本实验没有解析 YAML 语法、返回原始 YAML 文本或验证文件发现与选择；有效加载不等于存在用户可发现的查看入口。
- 比较直接调用 `validate_project`，所以输出诊断的 `source`、`line`、`column` 均为 `null`；结构路径不能替代源文件路径或物理行列号。
- 没有测量运行性能、内存、输出渲染成本或大规模诊断行为；尤其不能把切片操作解释为提前终止校验。
- 没有执行真实用户研究，没有入口发现率、任务完成率、耗时、理解度、满意度或错误恢复证据。

## 未验证假设

- 完整诊断是否有助于一次修复多个问题，或是否会造成信息负担，尚未验证。
- 仅呈现首条诊断是否更容易理解，或是否因隐藏后续问题而增加往返，尚未验证。
- 当前字典序是否适合未来界面的展示顺序，以及真实交互应采用完整列表、逐条呈现或其他方式，仍是独立的产品与 UX 决策。

## 本地重放与实际结果

在仓库根目录运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-14-ux-validation-kit/src/compare_查看既有_yaml_的入口.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-14-ux-validation-kit/tests -v
```

第一条命令将两种策略定义及五个案例的诊断数量、完整诊断和 `input_unchanged` 输出为确定性 JSON。第二条命令由 `spikes/spike-14-ux-validation-kit/tests/test_查看既有_yaml_的入口_comparison.py` 覆盖有效、单缺陷、边界、双缺陷和重复运行一致性，并同时运行既有测试。

本次实际执行结果：两条命令退出码均为 0；比较脚本中 A/B 的诊断数量依次为 `0/0`、`1/1`、`1/1`、`1/1`、`2/1`，所有案例均为 `input_unchanged: true`；测试命令报告 `Ran 42 tests`、`OK`。两条命令只读取本地文件并使用 Python 标准库，不调用外部模型、付费 API 或公网服务。
