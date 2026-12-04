# alias 深度与展开上限：证据基线

本文件属于可替换的 Spike 06 Phase-0 研究，不批准 Specry 生产 API、YAML 解析器选型、资源预算或长期架构。除特别说明外，路径均相对仓库根目录，行号指向本次阅读时的文件内容。

## Evidence

### 仓库观察

本任务只进行仓库静态阅读，没有新增或运行 alias 原型、夹具及测试。下表中的历史实测结果均来自既有记录，不表示本任务已经重跑。

| 仓库来源路径 | 可支持的观察 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-06-yaml-hardening/proposal.md:24-26` | 本 change 是探索性契约，影响范围限于研究与原型目录，不批准生产 API。 | 只说明研究性质，不证明 alias 行为。 |
| `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md:9-25` | 合成证据应可复现；无效与边界输入应得到稳定、可操作的诊断，并在位置可用时给出位置。 | 是本次 Spike 的目标契约，不代表现有加载器已满足 alias 深度与展开限制。 |
| `spikes/spike-06-yaml-hardening/README.md:11-24` | 本 Spike 已有夹具采用 `source`、`yaml`、`expected` 形状，并以 `expected.valid`、`expected.document`、`expected.diagnostics` 表达期望结果。 | 是可复用的实验夹具参照，不是稳定 Schema。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-boundary-combinations.md:12-14`、`:28-33` | Topic 01 的组合实验曾使用 alias 深度上限 2；历史记录称深度 3 链在别名事件 `7:8` 返回 `alias-depth-exceeded`，另一个深度 2 对照被接受。 | 这是其他主题的窄范围组合实验及历史结果；本任务未重跑，不能据此宣称本主题契约已实现。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-boundary-combinations.md:36-44`、`:46-52` | 既有记录明确限制为一条三级链、一个二级对照和实现中的循环防护，未系统验证分叉 DAG、重复 anchor、未定义 alias 或资源消耗；上限 2 被标为可替换实验参数。 | 不能外推到 alias 宽度、真实项目、其他解析器或生产阈值。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-security.md:20-30` | 既有安全记录中的三级 alias 只覆盖深度诊断；限制部分明确未覆盖 alias 宽度炸弹，且输入字节上限与诊断截断不等于 CPU、内存或构造对象数上限。 | 不能把既有 `input-too-large` 或诊断数量上限解释成 alias 展开预算。 |

### 输入输出契约（供后续原型验证）

以下是本主题的可替换实验契约，不是对现有 `load_project()` 或 Topic 01 组合入口行为的描述。

**输入**

- 一个本地、单文档、UTF-8 YAML 字符串 `yaml` 及调用方提供的逻辑 `source`；不得访问外部模型、付费 API 或公网服务。
- 显式正整数参数 `limits.max_alias_depth` 与 `limits.max_alias_expansions`。本基线不指定生产默认值，调用方必须为有界实验提供这两个值。
- 深度按从文档根节点遍历时的 alias 引用链计算：遇到一个 alias 并进入其目标时深度加 1，离开该目标后恢复；普通 mapping 或 sequence 嵌套不增加 alias 深度。文档最大值与 `max_alias_depth` 比较。
- 展开次数按整个文档遍历中实际跟随 alias 引用的次数计算；同一 anchor 的每次引用分别计数。达到上限仍允许处理，下一次跟随 alias 前必须拒绝，因而不需要先物化完整超限展开树。
- 本基线的 Acceptance 只使用无环、已定义且名称唯一的 anchor/alias。其他情况列入 `Unknown` 或后续独立案例。

**输出**

- 沿用本 Spike 的实验结果形状：`valid`、`document`、`diagnostics`。两项预算均未超过时，`valid == true`、诊断集合为空，`document` 保留可检查的构造结果。
- 任一预算将超过时，`valid == false`、`document` 为 `null`，不得返回可供后续投影的部分展开文档。本文 Acceptance 的每个孤立缺陷输入应恰好产生一项诊断。
- 诊断至少可表达 `code/path/message/source/line/column`；`source` 等于输入逻辑名称，坐标为 1 基。深度超限定位到触发该次超限展开的最外层 alias，展开次数超限定位到超出预算的下一次 alias 引用。
- 深度与展开次数超限必须可由诊断区分；精确稳定 `code`、完整消息和多诊断排序留给任务 2.6，本基线不提前宣称它们已经确定。
- 同一输入与限制参数重复处理两次，结果、诊断集合及格式化诊断文本必须完全一致。

## Unknown

**循环与共享 alias 子图的长期计数和诊断语义尚未回答。** 上述“每次引用分别计数”和深度恢复规则只是为了使无环合成例可判定的实验选择；仓库证据尚未决定循环应在哪个引用位置报告、共享子图是否还应按唯一节点补充预算，以及这些计数如何映射到 CPU 或峰值内存。真实项目分布与生产默认阈值同样不能由现有窄案例推出。

## Acceptance

以下是后续实现必须实际执行的可判定验收例，不是本任务已经取得的运行结果。三例均只含本地合成数据。

### 例 1：深度与展开次数恰好在上限时接受

逻辑名称为 `<synthetic-valid>`，参数为 `max_alias_depth = 3`、`max_alias_expansions = 6`：

```yaml
a: &a {value: ok}
b: &b
  inner: *a
c: &c
  inner: *b
root: *c
```

按本文遍历契约，`root` 的 alias 链深度为 3；`b`、`c`、`root` 三处顶层值分别触发 1、2、3 次 alias 跟随，全文档合计 6 次。逐项检查：

1. `valid` 为 `true`，`diagnostics == []`。
2. `document["root"]["inner"]["inner"]["value"] == "ok"`。
3. 同一输入再运行一次，完整结果相等。

### 例 2：同一输入仅降低深度上限时拒绝

沿用例 1 的 YAML，逻辑名称改为 `<synthetic-depth>`，参数改为 `max_alias_depth = 2`、`max_alias_expansions = 6`。逐项检查：

1. `valid` 为 `false`，`document` 为 `null`，诊断集合长度为 1。
2. 该项 `source == "<synthetic-depth>"`，`path == "root"`，`(line, column) == (6, 7)`，即 `root: *c` 中最外层 alias 的 `*`。
3. `message` 同时包含 `depth`、观察值 `3` 和上限 `2`，且不得被误分类为展开次数超限。
4. 本例不要求预设精确诊断码；同一输入再运行一次，诊断及格式化文本必须完全相等。

### 例 3：深度未超限但下一次展开超过总次数上限时拒绝

逻辑名称为 `<synthetic-expansion>`，参数为 `max_alias_depth = 1`、`max_alias_expansions = 2`：

```yaml
base: &base [a, b]
root:
  - *base
  - *base
  - *base
```

每个 alias 的深度均为 1；前两次跟随达到展开上限，第三次必须拒绝。逐项检查：

1. `valid` 为 `false`，`document` 为 `null`，诊断集合长度为 1。
2. 该项 `source == "<synthetic-expansion>"`，`path == "root[2]"`，`(line, column) == (5, 5)`，即第三个 `*base`。
3. `message` 同时包含 `expansion`、本次序号 `3` 和上限 `2`，且不得被误分类为深度超限。
4. 本例不要求预设精确诊断码；同一输入再运行一次，诊断及格式化文本必须完全相等。

## 限制

- 本任务没有新增夹具、原型或测试，也没有执行上述 Acceptance；因此没有本主题“深度或展开超限已被拒绝”的新实测结论。
- Topic 01 的历史测试只支持其记录的三级链与二级对照，不证明本文深度定义、展开次数、全文档预算或诊断位置已经实现。
- 所有例子均为小型、单文档、无环合成 YAML；不覆盖真实项目分布、分叉炸弹、重复或未定义 anchor、跨文档 alias、吞吐量及内存上限。
- 展开次数是工作量代理指标，不是经过验证的 CPU、解析时间或峰值内存阈值。

## 未验证假设

- “最外层 alias 定位深度错误、下一次 alias 定位展开错误”是后续实验要检验的候选诊断策略，不是已批准的 Specry 产品决策。
- `limits.max_alias_depth`、`limits.max_alias_expansions` 及按引用计数的全文档预算只是可替换实验 Schema；长期字段命名、默认值和兼容策略均未验证。
- 在拒绝时不返回部分 `document` 是否适合未来错误恢复与编辑器场景尚未验证；本基线只要求避免把超限结果静默送入投影。

## 任务 2.6 实验记录（2026-12-03）

### 观察结果

- 本次可替换原型将深度超限码固定为 `alias-depth-exceeded`，精确消息为 `alias depth 3 exceeds limit 2`；测试同时断言 `source == "<synthetic-depth>"`、`path == "root"`、1 基位置 `(6,7)` 及完整格式化文本 `<synthetic-depth>:6:7: root: alias-depth-exceeded: alias depth 3 exceeds limit 2`。
- 展开次数超限码固定为 `alias-expansion-exceeded`，精确消息为 `alias expansion 3 exceeds limit 2`；测试同时断言 `source == "<synthetic-expansion>"`、`path == "root[2]"`、位置 `(5,5)` 及完整格式化文本，不再只检查消息片段或排除另一错误类别。
- 原型不再以首个上限异常中断事件遍历，而是收集检测到的诊断；存在诊断时仍返回 `valid == False`、`document is None`，不构造部分文档。返回前按 `(line, column, path, code, message)` 升序排序。
- 新增合成输入先写 `zeta: *c`、后写 `alpha: *c`，两者深度均为 3、上限均为 2。修改前新增顺序测试实际失败，旧实现只返回 `zeta`；修改后精确返回 `zeta` `(6,7)`、`alpha` `(7,8)` 两项，证明主顺序是源码位置而不是路径字母序。同一输入两次执行的诊断对象及格式化文本完全相等。
- 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 30 tests`、`OK`。全部输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 限制

- 精确定位实测仅覆盖既有的一条三级链和一个第三次展开案例；稳定排序实测仅覆盖两个不同位置的深度超限诊断，没有覆盖混合诊断码、相同行列的次级排序键、多文档或跨进程一致性。
- 为收集多个诊断而继续遍历不代表恢复出可用文档，也没有验证大型输入的诊断数量上限、错误恢复、吞吐量或峰值内存。当前多诊断案例只使用无环、已定义且名称唯一的 anchor/alias。
- 展开预算的精确消息仍来自一个孤立超限案例；多个展开超限或深度与展开超限同时出现时，哪些候选诊断应返回尚未系统验证。
- 30 项测试通过只说明当前本地运行时和这些合成输入的结果，不证明其他 YAML 解析器、真实项目分布或生产加载器行为，也不构成性能结论。

### 未验证假设

- `alias-depth-exceeded`、`alias-expansion-exceeded`、英文消息措辞及排序键只是任务 2.6 的可替换实验契约，尚未验证真实用户可理解性、本地化、兼容性或编辑器跳转体验，不是已批准的 Specry 稳定 API。
- “收集全部检测到的 alias 上限诊断”是否优于生产环境中的 fail-fast、是否需要诊断数量上限，以及超限后继续遍历时各预算应如何累计，仍需独立实验与产品决策。
- 以 `(line, column)` 为主排序依据是否适用于未来多文档、无位置诊断或其他错误类别仍未决定；本次结果不批准长期诊断 Schema 或 Specry 架构。

## 任务 2.7 实验记录（2026-12-03）

### 观察结果

- 新增 `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-boundaries.json`，包含两个独立命名的本地合成案例；`spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py` 分别设置测试方法，不依赖后续比较、benchmark 或 findings 任务。
- **空值与上限**：`null-target-at-limits` 使用 `empty: &empty` 和 `root: *empty`，显式设置 `max_alias_depth = 1`、`max_alias_expansions = 1`。测试明确断言 `valid is True`、`document["empty"] is None`、`document["root"] is None`、完整文档等于期望且 `diagnostics == []`；同一输入两次执行的 `LoadResult` 完全相等。
- **Unicode 与上限**：`unicode-anchor-at-limits` 使用中文 mapping key `模板`/`引用`、anchor/alias 名称 `锚点` 和值 `雪`，两项上限均为 `1`。测试明确断言接受、空诊断、完整文档及 `模板.值 == "雪"`、`引用 == {"值": "雪"}`，并断言重复执行一致。
- 测试先运行于旧实现时，空值案例通过，Unicode 案例实际返回 `valid == False` 和 `<synthetic-unicode-alias>:1:6` 的 `invalid-yaml`，完整套件为 32 项中 1 项失败。本地扫描器源码 `/usr/lib/python3/dist-packages/yaml/scanner.py:899-933` 显示当前 PyYAML 将 anchor/alias 名称限制为 ASCII 字母数字及 `-_`；这解释了失败位置，但不构成其他运行时的结论。
- `src/alias_深度与展开上限.py` 新增局部 `_UnicodeAnchorSafeLoader(yaml.SafeLoader)`，仅以 `str.isalnum()` 扩展字母数字识别，保留 `-_`、原结束分隔符和 `SafeLoader` 构造器。事件遍历调用其实例，文档构造也直接调用该子类实例的 `get_single_data()` 并在 `finally` 中 `dispose()`，未使用不安全 Loader。
- 实现后在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 32 tests`、`OK`。没有调用外部模型、付费 API 或公网服务，也没有修改 OpenSpec 任务勾选状态。

### 限制

- 空值案例只证明一个空 scalar 被 anchor 定义并经一次 alias 引用时可在双上限 `1` 下接受；没有验证空文档、空 mapping/sequence、多个空值引用、空值上的深度或展开超限诊断。
- Unicode 案例只覆盖中文 key、anchor/alias 和值的一条有效路径，没有验证 NFC/NFD 等价或区别、Unicode 标点与非字母数字字符、非 BMP 字符、非法 anchor、Unicode 超限诊断路径或不同 PyYAML 版本。
- 两个新案例都在上限处接受；上限之后的拒绝仍只由此前三级深度链和第三次展开案例覆盖。本任务没有增加分叉 DAG、循环、未定义或重复 anchor 的实测。
- 自定义扫描方法只针对当前本地 PyYAML 原型，未证明完整 YAML anchor 语法、跨解析器兼容性、错误恢复或生产安全性。`Ran 32 tests / OK` 不是性能、真实项目分布或生产阈值证据。

### 未验证假设

- 将空值 alias 构造为 `None` 且把该次跟随计入深度与展开上限，是本次固定案例采用的可替换实验预期；是否适合未来投影、错误恢复和编辑器场景未验证。
- 采用 `str.isalnum()` 接受 Unicode anchor/alias 是本任务为解决观察到的扫描失败而作出的局部实验选择，不是已批准的 Specry 语法、解析器选型或长期兼容契约。
- 当前测试没有决定 anchor 名称是否应做 Unicode 规范化，也没有证明保留原始码点匹配适合所有真实项目；这些规则需要独立证据与产品决策。
- 保持 `SafeLoader` 构造器只限制本原型的对象构造能力，不等于完成恶意输入、安全边界、CPU、内存或诊断数量上限验证。本节所有结论均不批准 Specry 架构。

## 任务 2.9 实验记录（2026-12-03）

本记录只对应可替换的规模阶梯实验，不批准 Specry 生产 API、资源预算、性能目标或长期架构。

### 方法

- 新增 `spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py`，以 4、16、64 三档链长生成确定性的本地单文档 YAML。每档含一个锚定 scalar、后续锚定 mapping 和一个根 alias；显式 alias 引用数及结构最大深度均等于链长。
- 对链长 `n`，生成器按当前实验计数规则推导全文档展开次数为 `1 + ... + n = n(n+1)/2`，并把 `max_alias_depth=n`、`max_alias_expansions=n(n+1)/2` 传给现有原型。因此每档都是在两项上限恰好到达处运行的有效对照，而不是超限压力测试。
- 每档输出一行 JSON，记录链长、显式引用数、生成结构推导的深度与展开计数、两项上限、UTF-8 输入字节数、接受状态、是否返回文档、诊断数及一次 `load_document()` 调用的 `elapsed_ns`。耗时由 `time.perf_counter_ns()` 本地测量，没有设置上下限或性能通过条件。
- 新增 `spikes/spike-06-yaml-hardening/tests/test_bench_alias_深度与展开上限.py`，检查三档计数与接受结果、去掉耗时后的重复执行一致性、单 alias 最小规模，以及主程序每档恰好输出一个可解析 JSON 对象。

### 观察结果

在仓库根目录实际运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py
```

本次原始输出为以下三行 JSON Lines；`elapsed_ns` 仅保留本次观察，不是后续运行的固定期望：

```jsonl
{"alias_chain_length": 4, "alias_reference_count": 4, "benchmark": "alias-depth-and-expansion-limits", "diagnostic_count": 0, "document_returned": true, "elapsed_ns": 771018, "generated_alias_expansion_count": 10, "generated_max_alias_depth": 4, "input_bytes": 177, "max_alias_depth_limit": 4, "max_alias_expansions_limit": 10, "source": "<benchmark-alias-depth-and-expansion>", "valid": true}
{"alias_chain_length": 16, "alias_reference_count": 16, "benchmark": "alias-depth-and-expansion-limits", "diagnostic_count": 0, "document_returned": true, "elapsed_ns": 1780338, "generated_alias_expansion_count": 136, "generated_max_alias_depth": 16, "input_bytes": 681, "max_alias_depth_limit": 16, "max_alias_expansions_limit": 136, "source": "<benchmark-alias-depth-and-expansion>", "valid": true}
{"alias_chain_length": 64, "alias_reference_count": 64, "benchmark": "alias-depth-and-expansion-limits", "diagnostic_count": 0, "document_returned": true, "elapsed_ns": 6607515, "generated_alias_expansion_count": 2080, "generated_max_alias_depth": 64, "input_bytes": 2697, "max_alias_depth_limit": 64, "max_alias_expansions_limit": 2080, "source": "<benchmark-alias-depth-and-expansion>", "valid": true}
```

三档均返回 `valid=true`、`document_returned=true`、`diagnostic_count=0`；输入字节数依次为 177、681、2697，生成结构推导的展开计数依次为 10、136、2080。单次耗时依次为 771018、1780338、6607515 纳秒，只说明这三次本地调用，不据此建立性能排名或目标。

随后实际运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

结果为 `Ran 36 tests in 0.543s`、`OK`。其中新增 4 项基准测试通过；完整套件同时回归本 Spike 的既有行为。测试命令耗时同样不是性能指标。所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 限制

- 阶梯只覆盖无环、已定义且名称唯一的 anchor/alias 单链，不覆盖分叉 DAG、共享子图宽度、循环、悬空或重复 anchor、多文档及真实项目分布。
- `generated_max_alias_depth` 与 `generated_alias_expansion_count` 是由固定生成器结构推导的工作负载计数，不是原型新增的内部遍历仪表读数；原型输出只直接提供接受状态、文档与诊断数。
- 每档只测量一次完整 `load_document()`，没有区分事件预检与文档构造，也没有预热、多样本统计、CPU 或峰值内存测量。三组耗时不能用于推断渐近复杂度、稳定吞吐量或生产延迟。
- 三档都在双上限恰好到达处接受，没有在本基准中增加低于上限的拒绝阶梯；既有小案例拒绝行为不由本规模实验扩大证明。
- 36 项测试通过仅对当前本地运行时、现有原型和固定合成输入成立，不构成其他 PyYAML 版本、其他解析器或生产加载器的保证。

### 未验证假设

- 单链及其二次增长的展开计数是否代表真实项目工作负载尚未验证；不能由此选择生产规模、默认阈值或资源预算。
- 把结构推导计数作为工作量代理是否有益，以及它是否应映射到 CPU、耗时或内存上限，仍需独立实验。
- 双上限恰好到达即接受只是当前可替换实验契约；长期默认值、共享节点计数、循环语义和超限恢复策略均未决定。
- 本基准没有验证何种延迟可接受，也没有提出或批准任何 Specry 性能目标或架构。

## 任务 2.11 实验记录（2026-12-03）

本记录只对应可替换的 mutation corpus，不批准 Specry 生产 API、资源预算、稳定 Schema 或长期架构。

### 方法与产物

- 新增 `spikes/spike-06-yaml-hardening/src/mutation_topic_02.py`，读取既有本地有效夹具 `alias-深度与展开上限-valid.json`，每次以固定种子 `60211` 创建独立 `random.Random`。四种算子各重复三次后打乱顺序，生成 12 个定序变体并写入 `fixtures/mutations/topic-02.json`。
- `depth-over-limit` 固定深度上限 `2` 并选择展开上限 `6/7/8`；`expansion-over-limit` 固定深度上限 `3` 并选择展开上限 `3/4/5`。两类都期望在 `root` 的 `6:7` 产生一项精确预算诊断。`at-limit-control` 保留原始双上限 `3/6`；`plain-scalar-control` 只追加普通顶层 scalar。后两类期望接受并返回完整文档。
- 每个变体显式保存 `source`、`yaml`、`limits` 与 `expected`。期望结果包含完整文档或 `null`，以及诊断的精确码、路径、消息、来源、行列。稳定序列化使用排序对象 key、UTF-8、两空格缩进和末尾换行，不包含时间戳、运行标识或耗时。
- 新增 `spikes/spike-06-yaml-hardening/tests/test_mutation_topic_02.py`：一项测试比较两次独立构建、已提交 corpus、唯一定序 ID 和每种算子的精确数量；另一项把全部 12 个变体分别重放两次，比较完整 `LoadResult`、期望文档、诊断字段及格式化文本。没有修改既有 alias 原型。

### 观察结果

在仓库根目录实际运行生成器后，再运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

结果为 `Ran 38 tests`、`OK`，新增两项测试及既有 36 项测试均通过。12 个变体的接受/拒绝状态、完整文档和精确诊断均与生成器写入的期望一致，同一变体两次处理结果相同。

随后使用以下本地命令连续两次执行同一生成器，并在内存中比较两次文件字节：

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import hashlib
import subprocess
import sys
from pathlib import Path

command = [sys.executable, "spikes/spike-06-yaml-hardening/src/mutation_topic_02.py"]
output = Path("spikes/spike-06-yaml-hardening/fixtures/mutations/topic-02.json")
subprocess.run(command, check=True)
first = output.read_bytes()
subprocess.run(command, check=True)
second = output.read_bytes()
assert first == second
print(f"identical across two runs: {len(first)} bytes")
print(f"sha256={hashlib.sha256(first).hexdigest()}")
PY
```

实际输出包括两次 `wrote ...: 12 mutations, seed=60211`，随后为：

```text
identical across two runs: 9391 bytes
sha256=f54b7b8bb727a52ccd25f805545e5e7a0a5725251ae5518803e94563fd724f1c
```

断言未失败，因此两次生成的内容逐字节完全相同。所有输入均为本地合成数据，没有调用外部模型、付费 API、公网服务或凭据，也没有修改 OpenSpec 任务勾选状态。

### 限制

- 所有变体都来自同一个三级、无环、已定义且唯一 anchor 的单文档链。算子只降低预算或追加普通 scalar，没有生成循环、悬空或重复 anchor、分叉 DAG、多文档、非法 YAML、Unicode 新变体或不同 alias 拓扑。
- 固定种子消除的是当前生成器内的运行间随机性；本次结果不保证修改生成器或基线后内容不变，也没有验证不同 Python/PyYAML 版本、操作系统或解析器的相同输出。
- 单元测试验证生成结果与当前实验原型一致，不证明期望结果就是完整 YAML 语义或最佳产品行为。38 项测试和字节数也不是覆盖率、性能或资源安全指标。
- 本任务只执行任务 2.11，没有完成后续相邻投影组合任务，也没有把 corpus 接入生产加载流程。

### 未验证假设

- 选择这四类算子、每类三次、种子 `60211` 及 `spike-06-mutation-corpus/v1` 字段形状，是便于本地复现的实验决定；其长期充分性、兼容性与命名均未验证。
- 固定小样本是否有助于发现真实项目缺陷、是否需要基于语法的更广泛 mutation、以及何种预算默认值适合生产，仍是独立问题。
- 当前精确诊断、完整文档比较和按引用计数规则仅延续本 Spike 的候选契约；它们不是已批准的 Specry 稳定接口、资源预算或架构。
