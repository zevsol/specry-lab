# Windows drive 与根目录语义：证据基线

本文只建立 Spike-07 任务 2.1 的可替换 Phase-0 研究基线。下文的输入/输出契约和验收结果是后续原型的**候选预期**，不是既有实现观察，也不是已批准的 Specry 架构、生产 API、仓库安全策略或真实 Windows 文件系统行为。

## Evidence

### 仓库来源与直接观察

| 来源路径 | 可复核的仓库观察 | 对本主题的证据边界 |
| --- | --- | --- |
| `spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` | 既有夹具测试要求 `path_syntax == "relative-posix"`，并逐条排除以 `/` 开头、匹配 `^[A-Za-z]:`、包含 `\` 或包含 `.`/`..` 段的路径。 | 只证明 Spike-02 的夹具契约不接收 Windows drive/root 输入；不证明 `lint_entries` 对任意运行时字符串实施了同样校验。 |
| `spikes/spike-02-path-linter/path_linter.py:26-48,59-64` | `LintEntry` 与 `Rule` 使用 `PurePosixPath`；`scan` 把扫描到的路径转换为相对 `root` 的 POSIX 字符串，`lint_entries` 接收内存条目。 | 所引代码没有 Windows drive/root 分类或解析分支；类型选择本身不构成 Windows 输入的拒绝或安全裁决。 |
| `docs/research/spike-02-path-linter/findings.md:72-89` | 既有研究明确把 Windows 分隔符、盘符、UNC 和各平台绝对路径规则列为未验证，并记录测试只在当时 Linux 环境运行。 | 这是历史限制声明，不是 Windows drive/root 输入的实测拒绝结果，也不能证明当前环境已完成 Windows 验证。 |
| `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md:24-34,45-57,68-150` | 既有研究记录了一次本地 `PureWindowsPath` 纯词法探测：`C:\repo\docs` 有 drive 和 root 且 `is_absolute=True`；`C:repo\docs` 有 drive、无 root 且非绝对；`\repo\docs` 有 root、无 drive 且非绝对。 | 这些是一次性合成探测记录，不是本任务新运行的结果。原文明确说明尚无统一 Windows linter、稳定诊断或持久化 Windows 行为测试，也没有验证真实 Windows 文件系统。 |
| `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22,34-78` | 当前归一化器只按 `/` 分段；独立诊断函数识别开头 `/` 和反斜杠，没有 drive、root 或 anchor 输出。归一化函数没有调用诊断函数。 | 不得把该 POSIX 原型描述为已经统一拒绝或解析 Windows 路径，也不得用其结果替代 Windows 根目录语义。 |
| `spikes/spike-07-path-linter-portability/tests/test_topic_01_mutations.py:13-17,35-68,70-115` | 既有 mutation 测试为 Windows 家族固定添加 `C:\repo\` 前缀，并断言变体数量、前缀、dot-segment 插入和字节确定性。 | 这些断言只覆盖字符串生成；即使变体含 `..`，也没有 drive/root 解析、归一化、仓库边界 allow/reject 或文件系统语义断言。 |
| `spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31` | 当前根边界实验把根和候选都构造为 `PurePosixPath`，再通过 `relative_to` 与前导 `..` 检查返回决定。 | 该实现不能作为 Windows drive-relative、有 root 无 drive 或 drive 不匹配的边界裁决证据。 |
| `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` | 当前 change 要求本地命名合成夹具、稳定且可定位的失败诊断、清晰证据边界、可运行本地测试和无外部副作用。 | 契约规定后续证据质量，不预先规定任何 Windows 字符串应被允许、拒绝或如何解析。 |

### 候选输入/输出契约（尚未实现）

本主题先隔离一个纯词法函数 `W(path)`，不接入既有 Spike-02，不访问文件系统，也不读取当前目录、当前 drive 或环境变量。

**输入**

- `path` 是一个非空字符串，只使用 `\` 作为分隔符。
- drive 若存在，必须匹配开头的一个 ASCII 字母加冒号，即 `[A-Za-z]:`；drive 字母按输入保留。
- 输入只属于四类：drive-absolute（如 `C:\repo`）、drive-relative（如 `C:repo`）、有 root 无 drive（如 `\repo`）和普通相对路径（如 `repo`）。
- 去掉下述 anchor 后的 remainder 要么为空，要么由普通段以单个 `\` 连接。普通段是非空且不是 `.` 或 `..` 的字符串，不含 `\`、`/`、`:` 或 NUL。
- 本契约不接收 UNC 或 device 前缀、混合斜杠、dot segment、remainder 末尾分隔符、percent-encoding、保留设备名或 ADS；Unicode normalization、大小写等价和符号链接也不属于本主题。

**处理与输出**

1. 识别可选 drive 和紧随其后的可选根分隔符；无 drive 时，只把开头的单个 `\` 识别为 root。
2. 输出字典固定包含 `drive`、`root`、`anchor`、`kind`、`remainder` 和 `is_absolute` 六个字段；缺失的 drive/root 用空字符串表示。
3. `anchor` 等于 `drive + root`；`remainder` 是去掉 anchor 后逐字保留的输入部分。
4. `kind` 的候选分类为：同时有 drive/root 时是 `drive-absolute`；只有 drive 时是 `drive-relative`；只有 root 时是 `rooted-without-drive`；两者皆无时是 `relative`。
5. 仅在这个候选模型内，`is_absolute` 当且仅当 `kind == "drive-absolute"` 时为 `True`，其余三类均为 `False`。该布尔值不表示文件存在、可访问或位于仓库内。
6. 同一输入重复调用必须返回逐字段相同的字典。`W` 只分类，不返回 `allow`/`reject`，也不解析 drive-relative 或 rooted-without-drive 输入所缺少的上下文。

## Unknown

**U01：缺少完整自有 anchor 的 Windows 输入应由哪一层、依据什么上下文进行仓库边界裁决？**

既有纯路径观察能区分 `C:repo\docs` 与 `\repo\docs`，但 `spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31` 只接受 POSIX 语义，`docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md:51-66` 也明确保留这一缺口。尚未决定这两类输入应直接拒绝，还是结合显式 `repository_root`、drive 或其他调用方上下文再判断；相应诊断码、位置和责任归属均未定义。本基线不替后续任务选择方案。

## Acceptance

以下全部是本地合成、可精确判定的**候选预期例**，不是已运行结果。表中的 `""` 表示空字符串，其余字符串按代码格式逐字解释。

| 案例 ID | 输入 `path` | 预期 `drive` | 预期 `root` | 预期 `anchor` | 预期 `kind` | 预期 `remainder` | 预期 `is_absolute` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `drive-absolute-with-remainder` | `C:\repo\docs` | `C:` | `\` | `C:\` | `drive-absolute` | `repo\docs` | `True` |
| `drive-relative-with-remainder` | `C:repo\docs` | `C:` | `""` | `C:` | `drive-relative` | `repo\docs` | `False` |
| `rooted-without-drive` | `\repo\docs` | `""` | `\` | `\` | `rooted-without-drive` | `repo\docs` | `False` |
| `plain-relative` | `repo\docs` | `""` | `""` | `""` | `relative` | `repo\docs` | `False` |
| `drive-root-only` | `C:\` | `C:` | `\` | `C:\` | `drive-absolute` | `""` | `True` |
| `drive-only` | `C:` | `C:` | `""` | `C:` | `drive-relative` | `""` | `False` |
| `root-only` | `\` | `""` | `\` | `\` | `rooted-without-drive` | `""` | `False` |

判定通过的条件是：七例输出的六个字段逐字段完全相等；每例都满足字符串拼接 `anchor + remainder == path`；每例重复调用结果相同。任一差异均可定位到具体案例 ID 和字段。上述例子不调用外部服务，不访问真实文件或目录，也不断言任何输入应通过仓库边界检查。

## 限制

- 本任务只阅读仓库材料并建立候选契约；尚未创建或运行本主题的 Spike-07 原型、夹具或单元测试，因此没有新的实现观察或测试通过声明。
- 引用的 `PureWindowsPath` 结果来自仓库已有比较文档的本地合成探测，不是本任务重跑结果，也不是 Windows 实机、文件系统或标准符合性验证。
- 既有样本数量小且为人工构造，不能代表真实项目路径分布，也不能证明误报率、安全性或跨平台诊断等价。
- 纯词法分类不解析当前 drive、当前目录、符号链接、重解析点、挂载点、短文件名或真实目录身份；`is_absolute=True` 不是仓库边界或授权结论。
- 混合斜杠、UNC、dot segment、大小写、Unicode、转义、保留名和其他排除项分别留给对应主题或后续边界实验。

## 未验证假设

- 假设六字段字典足以让任务 2.2 至 2.4 构造确定性的最小原型；它是否适合长期 API、JSON/SARIF 诊断或其他 Spike 尚未验证。
- 假设把输入先限制为 ASCII drive、单一反斜杠和无 dot segment 的形式，足以隔离本主题；真实调用方是否能满足该输入域尚未验证。
- 假设逐字保留 drive 字母和 remainder 能避免在本主题引入隐藏规范化；这是否满足后续大小写碰撞、Unicode 等价或跨平台输出要求仍未决定。
- 假设 `is_absolute = (drive 与 root 同时存在)` 适合作为本 Spike 的最小分类规则；它不应被解释为已批准的 Specry 可移植性政策。
