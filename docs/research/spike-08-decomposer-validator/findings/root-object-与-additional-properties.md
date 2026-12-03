# root object 与 additional properties：阶段性发现

## 范围与结论状态

本文对应任务 1.10，汇总任务 1.1–1.9 的仓库证据、本地合成实验和本次验收结果。路径均相对仓库根目录。该 Spike 是可替换的 Phase-0 研究；本文不批准 Specry 生产 API、Schema、诊断协议、默认兼容策略或架构。

实验只处理**已解析的根值**，使用本地合成数据，没有调用外部模型、付费 API 或公网服务。既有基线和比较分别见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md` 与 `docs/research/spike-08-decomposer-validator/comparisons/root-object-与-additional-properties.md`。

## 支持证据

### 仓库观察

| 来源 | 可支持的观察 | 不能由此推出的结论 |
| --- | --- | --- |
| `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:5-12` | 探索性 Schema 草案声明根值为 `object`、`additionalProperties: false`，并要求 `ideas`、`architecture`、`flows`、`tasks`。 | 不能证明任何手写校验器已完整执行这些规则。 |
| `spikes/spike-03-decomposer-contract/validator.py:117-142`；`docs/research/spike-03-decomposer-contract/validator.md:33-39` | Spike 03 手写校验器拒绝非字典根值并检查已知根数组；既有研究明确记录其未覆盖 `additionalProperties`。 | 不能把该校验器返回 `[]` 等同于完整 Schema 有效。 |
| `docs/research/spike-03-decomposer-contract/findings.md:61-64` | 既有合成探测记录了“Schema 禁止额外根属性，而手写校验器忽略它们”的差异。 | 不能据此决定长期产品应严格拒绝还是忽略扩展字段。 |
| `spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py:1-25` | Spike 08 隔离原型以四个已知根属性为白名单；非 `dict` 返回 `invalid_document`，未知键产生 `unknown_root_property`，转义 JSON Pointer 后按 `path` 字典序排序。 | 这不是完整文档校验器，也不是已批准的诊断协议。 |

### 本地合成行为

下表夹具路径相对于 `spikes/spike-08-decomposer-validator/`。这些行为由本次通过的单元测试断言；`unchanged` 仅指函数调用前后 Python 值相等。

| 输入 | 观察到的原型行为 | 证据 |
| --- | --- | --- |
| `fixtures/root-object-与-additional-properties-valid.json` | 返回 `[]`，输入不变。 | `tests/test_root_object_与_additional_properties.py:23-28` |
| `fixtures/root-object-与-additional-properties-invalid.json` | 仅增加 `"unexpected": true` 时返回一个 `unknown_root_property`；`path` 为 `/unexpected`，消息为 `根对象不允许额外属性 unexpected。`，输入不变。 | 夹具及 `tests/test_root_object_与_additional_properties.py:30-46` |
| `fixtures/root-object-与-additional-properties-boundary-empty.json` | 空字符串属性名即使值为 `null` 也不会被忽略；返回 `unknown_root_property`，`path` 为 `/`，与根路径 `""` 不同，输入不变。 | `tests/test_root_object_与_additional_properties.py:71-91` |
| `fixtures/root-object-与-additional-properties-boundary-unicode.json` | 属性名 `雪/配置~` 的消息保留原名，`path` 为 `/雪~1配置~0`；即 `/`、`~` 分别转义为 `~1`、`~0`，输入不变。 | `tests/test_root_object_与_additional_properties.py:93-112` |
| 内联合成根值 `[]` | 返回且仅返回 `{"code":"invalid_document","path":"","message":"拆解契约根值必须是对象。"}`，输入不变。 | `tests/test_root_object_与_additional_properties.py:114-126` |
| 内联合成两个未知属性 `zeta`、`alpha`，使用相反插入顺序 | 两种插入顺序均得到按 `/alpha`、`/zeta` 排列的相同诊断列表。 | `tests/test_root_object_与_additional_properties.py:48-69` |

共同有效夹具只含四个已知根字段；无效夹具相对它只增加一个额外字段，因此该案例中的诊断可明确归因于 `unexpected`。空名与 Unicode 案例分别验证“按属性是否存在检查”和“原属性名与 JSON Pointer 表示不同”，但它们仍只是单缺陷合成输入。

### 两种策略的同输入比较

`spikes/spike-08-decomposer-validator/src/compare_root_object_and_additional_properties.py:17-47` 对同一批五个固定输入分别深拷贝并执行两种策略：

- `reject_additional_properties` 调用上述严格原型；`ignore_additional_properties` 对对象根值忽略未知属性，但对非对象根值仍返回同一 `invalid_document`。
- 既有比较记录及对应测试表明：共同有效对象和数组根值上两者结果相同；三个含额外根属性的案例上，严格策略各返回一个诊断，忽略策略返回 `[]`；五个案例中两种策略均未改变输入。
- 该比较只说明固定样本中的行为差异。严格策略可能暴露拼写漂移或未建模数据，也可能拒绝未来扩展；忽略策略可能保留兼容空间，也会失去本实验中的漂移信号。样本不足以量化任一收益或成本。

详细表格见 `docs/research/spike-08-decomposer-validator/comparisons/root-object-与-additional-properties.md:27-60`，回归见 `spikes/spike-08-decomposer-validator/tests/test_compare_root_object_and_additional_properties.py`。

### 固定规模阶梯的计数证据

`spikes/spike-08-decomposer-validator/benchmarks/bench_root_object_与_additional_properties.py:12-45` 从有效夹具重新构造输入，固定加入 `N = 1, 10, 100, 1000` 个合成额外属性。既有记录及当前通过的回归支持以下计数观察：四个规模的诊断数分别等于 `N`，诊断码均为 `unknown_root_property`，路径均有序，调用前后输入值均相等；`N = 0` 的独立边界返回零诊断。

这只是确定性计数和可重放性证据，不是耗时、吞吐量、内存、时间复杂度、生产容量或 SLA 结论。详细记录见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md:166-207`，回归见 `spikes/spike-08-decomposer-validator/tests/test_bench_root_object_and_additional_properties.py`。

### 有证据边界的阶段性结论

在上述已解析合成输入和隔离原型范围内，可以把“非对象根值”和“额外根属性”分成两个可独立测试的条件；严格策略能逐属性生成稳定代码、可转义定位路径和确定性排序，且未观察到输入改写。Schema 草案与 Spike 03 手写校验器之间的额外属性差异有仓库证据，但本 Spike 只验证了另一条隔离实现路径，没有关闭完整 Schema/validator  parity，也没有决定产品默认策略。

## 限制

1. Spike 08 的 `validate_document` 只覆盖根类型和未知根属性，不检查四个已知字段是否缺失、是否为数组、数组项是否有效，也不执行嵌套约束、引用或依赖图检查。
2. 样本是固定的已解析 Python/JSON 值；未使用真实项目、版本化生产者或真实消费者，未测试畸形 JSON、重复 JSON 键、解析失败、序列化 round-trip 或源文本行列位置。
3. 未覆盖嵌套额外属性、Unicode 规范化等价、属性名长度上限、非字符串 Python 键，以及额外属性与其他校验错误的组合。
4. 路径排序只在已列案例和固定规模生成规则下验证；`unchanged` 是值相等性观察，不证明对象别名、并发共享或内存行为。
5. 比较与规模脚本虽由测试重复执行并检查一致输出，但不同 Python 版本、平台、输入分布及超大规模行为仍未验证。
6. 本次单测报告的耗时只是运行记录，不是性能目标或跨环境可复现的性能数值。

## 未验证假设

- 暂定四个已知根属性之外的所有键都按严格额外属性处理；真实演进是否需要扩展字段、命名空间或版本兼容窗口尚未验证。
- 暂定每个未知属性都应聚合并各产生一个诊断，且按转义后的 `path` 字典序排序；真实消费者是否需要首错、截断、上限或跨主题全局排序尚未验证。
- 暂定 `invalid_document`、`unknown_root_property`、原属性名消息和 RFC 6901 路径适合机器消费；其长期稳定性、本地化及可定位价值尚未由消费者验证。
- 暂定输入已由 JSON 解析器转换为 Python `dict`，且解析错误与根契约错误可以分开处理；这一边界是否适合端到端流程尚未验证。
- 固定规模中“额外属性数等于诊断数”不被假定为任意规模或其他实现的普遍线性性能关系。

## 未决项

1. **策略决策**：完整契约应默认严格拒绝、忽略，还是按版本/扩展声明选择？需要真实演进案例和消费者影响评估。
2. **完整校验集成**：根类型/额外属性诊断与必填字段、数组项、引用、依赖图等错误如何聚合、排序和定位，尚未由本主题关闭。
3. **诊断协议**：错误码、完整消息、JSON Pointer、行列信息、CLI 表示及兼容承诺是否长期保留，仍需独立决策。
4. **解析与名称语义**：重复键、Unicode 规范化、畸形输入和名称长度限制应由解析层还是契约层处理，尚未验证。
5. **规模边界**：超过当前 1000 个额外属性时是否全量聚合、截断或设置资源限制，没有真实负载证据或已批准门槛。

## 复现命令

所有命令均从仓库根目录运行，只读取本地文件或使用内联合成数据。

### 解析四个夹具

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-empty.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-unicode.json
```

### 重放策略比较与计数阶梯

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_root_object_and_additional_properties.py
python -B spikes/spike-08-decomposer-validator/benchmarks/bench_root_object_与_additional_properties.py
```

第一条命令输出五个案例的 JSONL，第二条输出四个规模的 JSONL。它们不产生网络请求；输出字段和既有观察分别见上述比较与基线文档。

### 运行完整单元测试

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

### 核对引用的夹具与代码文件

```bash
python -I -B - <<'PY'
from pathlib import Path

paths = [
    "spikes/spike-03-decomposer-contract/decomposer-contract.schema.json",
    "spikes/spike-03-decomposer-contract/validator.py",
    "spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json",
    "spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json",
    "spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-empty.json",
    "spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-boundary-unicode.json",
    "spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py",
    "spikes/spike-08-decomposer-validator/src/compare_root_object_and_additional_properties.py",
    "spikes/spike-08-decomposer-validator/benchmarks/bench_root_object_与_additional_properties.py",
    "spikes/spike-08-decomposer-validator/tests/test_root_object_与_additional_properties.py",
    "spikes/spike-08-decomposer-validator/tests/test_compare_root_object_and_additional_properties.py",
    "spikes/spike-08-decomposer-validator/tests/test_bench_root_object_and_additional_properties.py",
]
missing = [path for path in paths if not Path(path).is_file()]
assert not missing, f"missing files: {missing}"
print(f"verified {len(paths)} referenced fixture/code files; missing=0")
PY
```

## 本次验收实际结果

- 2026-12-03 从仓库根目录运行完整测试命令，实际结果为 **`Ran 14 tests in 0.089s`**、**`OK`**。14 项包括 6 项根对象/额外属性行为测试、5 项策略比较测试和 3 项规模阶梯测试；没有跳过或失败项。
- 实际运行上述文件核对命令，输出 **`verified 12 referenced fixture/code files; missing=0`**。四个合成夹具、三个 Spike 08 实现/基准文件、三个测试文件以及两个 Spike 03 基线 Schema/校验器文件均存在。
- 本次没有修改原型、夹具、测试、OpenSpec 产物或任务勾选状态；新增内容仅为本 findings 文档。
