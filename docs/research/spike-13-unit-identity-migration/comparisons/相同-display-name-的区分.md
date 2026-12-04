# 相同 display name 的区分：两种候选处理策略比较

> 范围：Specry Phase-0、可替换的 Spike-13 探索证据，不是已批准的 Specry 架构、名称消解规范或生产 API。本文只比较同一组固定合成输入上的候选保留与 scope 过滤行为，不决定真实权限、交互澄清或引用消解策略。

## 比较契约与固定输入

共同索引行为复用 `spikes/spike-13-unit-identity-migration/src/相同_display_name_的区分.py`：固定 `id_length=12`，显示名查询沿用 NFKC + `casefold()`，派生标识只来自原始 unit ID。比较实现位于 `spikes/spike-13-unit-identity-migration/src/相同_display_name_比较.py`。每个案例先得到同一份名称查询候选，再把该候选列表分别交给两个策略；任一策略都不会修改夹具或共同候选。

| 策略 | 本实验中的确定性行为 | 有意控制的差异 |
| --- | --- | --- |
| `unscoped`：忽略 scope | 不使用输入中的 scope 提示。名称查询无候选时为 `not_found`；恰好一项时为 `unique` 并记录其 `selected_id`；多项时为 `ambiguous`，不选择。 | 始终保留名称查询的全部候选，但无法利用 scope 缩小范围。 |
| `scoped_unique`：scope 精确过滤后唯一选择 | scope 非 `null` 时，先按候选的 `scope` 字符串精确相等过滤；scope 为 `null` 时不缩小范围。过滤后按同一规则输出 `not_found`、`unique` 或 `ambiguous`，只有一项才选择。 | 可以利用有效提示区分解析，但提示未知时不回退到未过滤候选，同 scope 多项也不任意选取。 |

两个策略的输出都有 `status`、`selected_id` 和 `candidates`；候选保留 `unit_id`、`identifier` 和 `scope`。这些字段与状态仅是本 Spike 的比较接口。

固定输入位于 `spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-comparison.json`。三个 unit 集如下；所有 scenario、candidate type、alias 和 relation 字段均固定，排除额外索引变量。

| `unit_set` | 固定合成 unit | 共同条件 |
| --- | --- | --- |
| `different-scopes` | `first`：`Search` / `inbox` / `a7937b64b8ca`；`second`：`Search` / `team/catalog` / `16367aacb67a` | 两项显示名完全相同，原始 ID、派生标识和 scope 不同。 |
| `shared-scope` | 同上，但 `second.scope` 也固定为 `inbox` | 两项同名且同 scope，用于否定“scope 必然唯一”的假设。 |
| `unicode` | 两项显示名均为 `Ｓtraße`，其余对应 `different-scopes` | 查询固定为 `STRASSE`，只改变名称及查询的 Unicode 表示。 |

## 输入、观察、取舍和结论限制

下表每行都把完全相同的 `unit_set`、查询和 scope 交给两个策略。观察来自实际比较命令；`ambiguous(first, second)` 表示保留两项且不选择，`not_found()` 表示没有候选且不选择。

| 固定输入 | 观察：两个策略的实际结果 | 取舍 | 结论限制 |
| --- | --- | --- | --- |
| `same-name-scope-selects-second`：`different-scopes`，查询 `Search`，scope=`team/catalog` | `unscoped` 为 `ambiguous(first, second)`；`scoped_unique` 为 `unique`，只保留并选择 `second`。 | 未过滤策略保留跨 scope 上下文；精确过滤在本例消除歧义，但完全依赖提示与候选标签一致。 | 仅证明两个合成标签不同时可以缩小到一项，不证明真实 scope 唯一、可信或适合自动选择。 |
| `same-name-without-scope`：`different-scopes`，查询 `Search`，scope=`null` | 两者均为 `ambiguous(first, second)`，`selected_id=null`。 | 没有提示时过滤策略没有额外收益；两者都保留候选项，也都没有完成自动消解。 | 未测试默认 scope、交互补问、排序或首项选择，不能推断真实调用方偏好。 |
| `shared-scope-remains-ambiguous`：`shared-scope`，查询 `Search`，scope=`inbox` | 两者均为 `ambiguous(first, second)`，其中两项 scope 都是 `inbox`。 | scope 过滤可缩小不同 scope 的集合，但不能替代范围内部的区分；未过滤策略则少一次过滤。 | 只覆盖两个同 scope unit，不覆盖权限过滤、嵌套范围或更大候选集。 |
| `unknown-scope-has-no-scoped-match`：`different-scopes`，查询 `Search`，scope=`missing-scope` | `unscoped` 仍为 `ambiguous(first, second)`；`scoped_unique` 为 `not_found()`。 | 精确过滤不会越过给定 scope 选其他项，但过期或错误提示会使原本存在的名称候选从结果中消失；未过滤策略保留它们，却仍无法选择。 | 此处的 `not_found` 只表示过滤后无候选，不证明名称不存在；未验证真实系统应拒绝提示、忽略提示还是回退。 |
| `unicode-normalized-query-scope-selects-first`：`unicode`，查询 `STRASSE`，scope=`inbox` | `unscoped` 为 `ambiguous(first, second)`；`scoped_unique` 为 `unique`，只保留并选择 `first`。 | 共同归一化查询能找到两个原始显示名候选，scope 再缩小到一项；归一化和 scope 是两种不同处理，不可互相替代。 | 只覆盖当前 Python 对单个合成名称的 NFKC + `casefold()`，不证明跨 Unicode 版本、翻译或文件系统语义。 |
| `missing-name`：`different-scopes`，查询 `missing`，scope=`null` | 两者均为 `not_found()`。 | 无名称候选时，两种策略输出相同；本例没有可比较的消解收益。 | 只覆盖一个未命名字符串，不覆盖空名称、错误类型、重复派生标识或其他无效输入。 |

## 观察结果

- 2026-12-04 在仓库根目录运行比较命令，实际输出与上表一致：两个不同 scope 且提示有效的案例由过滤策略得到唯一选择；无 scope、同 scope 和名称未命中案例的两策略结果相同；未知 scope 案例呈现“保留两个候选”与“过滤后无候选”的差异。
- 固定派生标识在全部案例中保持为 `first=a7937b64b8ca`、`second=16367aacb67a`；显示名与 scope 不参与派生。共同索引仍保留同名候选，没有把后项静默覆盖为前项。
- 单元测试对六个案例精确断言两种状态、选择项和完整候选字段，并断言比较前后夹具深度相等。另以空显示名变异体验证共同索引仍在策略执行前给出 `DISPLAY_NAME_EMPTY@units[0].display_name`，而不是产生不透明的策略结果。
- 测试在同一进程中两次启动本地比较命令，实际标准输出逐字节一致，退出码均为 `0`，标准错误均为空，输出 JSON 与直接调用 `compare` 的结果一致。
- 最终运行 `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v`，实际结果为 `Ran 57 tests in 0.322s`、`OK`，无跳过或预期失败；其中新增比较测试 3 项，既有 54 项保持通过。该单次耗时只是测试运行记录，不是性能结论。
- 比较夹具通过 `python -m json.tool` 解析，退出码为 `0`。所有输入均为本地合成值，实验未调用外部模型、付费 API 或公网服务。

## 取舍与探索性结论

在这六个固定合成案例中，`scoped_unique` 仅在“名称有多个候选、提供了 scope、且过滤后恰好一项”时减少歧义；它没有解决缺少 scope 或同 scope 多候选，还会把未知 scope 转为过滤后未命中。`unscoped` 不会因 scope 提示丢失名称候选，但也不能利用额外上下文完成区分。

因此，本组证据只支持把“名称候选是否存在”“scope 过滤后是否唯一”和“是否允许自动选择”视为需要分别观察的问题，不支持宣称任一策略普遍更优。是否组合候选保留、scope 提示与后续澄清仍是后续探索事项，不构成 Specry 应采用任一策略的架构决策。

## 结论限制

- 样本只有三个双 unit 集和六个手工构造的小型查询，不能代表真实项目的名称、scope、权限或错误提示分布。
- 两种策略共享同一个索引与候选生成器；比较验证的是候选过滤和选择差异，不是两个独立索引实现正确性的相互证明。
- scope 只是普通合成字符串；本实验没有定义命名空间层级、权限可见性、默认范围、跨项目导入或 scope 生命周期。
- `scoped_unique` 的精确相等与未知提示不回退是实验控制条件，不是已批准的错误处理或恢复规则。
- `unscoped` 忽略 scope 也只是对照策略；其结果保留更多上下文，不代表真实 UI 应展示全部候选，尤其不证明有权展示它们。
- 固定输入顺序只用于复现候选输出，不建立跨输入排列的稳定排序契约；本实验没有测量耗时、内存、规模或交互成本。
- Unicode 结果限定于当前本地 Python 运行时与一个合成名称；字节级可重放性也只针对当前夹具、实现和本地环境，不是跨版本永久稳定承诺。

## 未验证假设

- 真实调用方能否提供正确、最新且在目标集合内唯一的 scope，尚未验证。
- 真实系统遇到未知 scope 时应拒绝、忽略、回退到全部候选还是请求澄清，尚未验证。
- 同名同 scope 的多个 unit 应依赖什么额外上下文或稳定标识进行区分，尚未验证。
- 自动选择唯一候选是否符合真实权限和交互要求，以及未过滤候选是否应全部展示，尚未验证。
- 是否应把 `status`、`selected_id`、scope 精确匹配或任何策略纳入长期 Specry 契约，仍需独立产品与技术评审。

## 本地重放

在仓库根目录使用 Python 标准库运行，无需凭据或网络：

```bash
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/相同-display-name-的区分-comparison.json
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/相同_display_name_比较.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

第一条验证固定夹具可解析；第二条输出六个案例的完整双策略 JSON；第三条验证精确结果、共同诊断、输入不变性以及连续两次命令输出一致。
