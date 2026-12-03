# UNC 网络路径识别：证据基线

本文只建立 Spike-07 任务 3.1 的可替换 Phase-0 研究基线。下文的输入/输出契约和验收结果是后续原型的**候选预期**，不是既有实现观察，也不是已批准的 Specry 架构、生产 API、仓库安全策略或真实 Windows 文件系统行为。

## Evidence

### 仓库来源与直接观察

| 来源路径 | 可复核的仓库观察 | 对本主题的证据边界 |
| --- | --- | --- |
| `spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` | 既有夹具契约要求 `path_syntax == "relative-posix"`，并逐条排除绝对 POSIX、Windows drive、反斜杠及 `.`/`..` 段。 | Spike-02 的命名夹具不接收 UNC 字符串；这不等于 `lint_entries` 已对任意运行时 UNC 输入实施稳定拒绝。 |
| `docs/research/spike-02-path-linter/findings.md:72-89` | 既有研究把 Windows 分隔符、盘符、UNC 和各平台绝对路径规则列为未验证，并记录测试只在当时 Linux 环境运行。 | 这是历史限制声明，不是 UNC 的实测分类、允许/拒绝结果或当前平台验证。 |
| `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md:26-30,45-57,84-93,111-117` | 既有本地合成探测记录：`PureWindowsPath` 对 `\\server\share\repo\docs` 给出 `drive="\\\\server\\share"`、`root="\\"`、带末尾反斜杠的 `anchor="\\\\server\\share\\"`、后续 `repo`/`docs` 段及 `is_absolute=True`。 | 这是 Linux 上一次性标准库纯词法观察，不是持久化 UNC linter 测试；同来源把 server/share 保留和 dot-segment 处理列为候选预期，没有给出仓库边界 allow/reject。 |
| `docs/research/spike-07-path-linter-portability/findings/topic-01-closure.md:5-18,50-62,75-79` | 既有收口明确区分纯路径探测与候选预期，并记录 UNC 只有 mutation 字符串和 anchor 探测，没有 UNC 归一化器、统一 allow/reject 入口、边界裁决或稳定诊断。 | 不能把 `PureWindowsPath` 字段或 mutation 前缀升级为既有 Specry UNC 能力；独立归一化、anchor-aware 边界及诊断仍属未决项。 |
| `spikes/spike-07-path-linter-portability/src/topic_02_mutations.py:11-30,57-81`<br>`spikes/spike-07-path-linter-portability/tests/test_topic_02_mutations.py:56-100,102-133` | 生成器固定添加 `\\server\share\repo\` 前缀并插入一个 `.` 或 `..`；测试断言七个 UNC 变体的前缀、无 `/`、可溯源性、唯一性和恰好一次 dot-segment 插入。 | 已测试 I/O 是可复现字符串生成，不是 UNC server/share 拆分、归一化、诊断或仓库边界行为。 |
| `docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md:20-40` | 前一主题的候选输入契约只覆盖 drive/root 分类，并明确排除 UNC 和 device 前缀。 | 不得复用 Windows drive 分类器来推断 UNC 已解析；该来源本身也是候选契约，不是 UNC 实现观察。 |
| `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` | 当前 change 要求本地命名合成夹具、稳定且可定位的失败诊断、清晰证据边界、可运行本地测试和无外部副作用。 | 契约规定后续证据质量，不预先规定任何 UNC 字符串应被允许、拒绝或如何参与仓库边界判断。 |

### 候选输入/输出契约（尚未实现）

本主题先隔离一个纯词法函数 `U(path)`，不接入既有 Spike-02，不访问文件系统或网络，也不解析主机名、共享资源或凭据。

**输入**

- `path` 是一个非空字符串，以恰好两个反斜杠 `\\` 开头，之后依次为非空 `server`、单个 `\`、非空 `share`，以及可选的 `\` 加 `remainder`。
- `server`、`share` 和 `remainder` 中的段只使用 `\` 分隔；各段非空且不是 `.` 或 `..`，不含 `/`、`:` 或 NUL。输入不以分隔符结束。
- 本契约只识别上述传统 UNC 形式，不接收 `//server/share`、混合斜杠、`\\?\UNC\server\share`、其他 device 前缀、dot segment、percent-encoding 或末尾分隔符；这些留给对应主题或后续边界实验。

**处理与输出**

1. 去掉开头两个反斜杠，依次取出 `server` 和 `share`；其余部分逐字保留为 `remainder`，没有其余部分时使用空字符串。
2. 输出字典固定包含 `server`、`share`、`anchor`、`remainder`、`kind` 和 `is_absolute` 六个字段。
3. `anchor` 为 `\\` 与 `server`、`share` 按原大小写拼接的结果，不带末尾分隔符；`remainder` 不含前导分隔符。这里的 `anchor` 是为精确重建输入而定义的候选 share 前缀，不复制上述 `PureWindowsPath` 带末尾反斜杠的同名字段。
4. `remainder` 为空时 `kind == "unc-share-root"`，否则为 `unc-path`。在这个候选模型内，两种完整 UNC 输入的 `is_absolute` 均为 `True`。
5. 对同一输入重复调用必须返回逐字段相同的字典。`U` 只做词法识别，不执行大小写折叠或 Unicode normalization，不返回 `allow`/`reject`，也不表示路径存在、可连接、可访问或位于仓库内。

## Unknown

**U01：UNC anchor 应由哪一层、依据什么上下文参与仓库边界与等价裁决？**

前一主题的 drive/root 候选契约明确排除 UNC；`docs/research/spike-07-path-linter-portability/findings/topic-01-closure.md:16-18,50-62,75-79` 也明确记录 UNC 没有统一边界裁决，并把独立归一化器、anchor-aware 边界入口及稳定诊断留作未决项。仓库证据尚未回答：后续 linter 应直接拒绝 UNC 仓库根，还是允许显式 `repository_root` 与候选路径共享 `\\server\share` anchor；若允许，server/share 的大小写等价、不同 server 或 share 的拒绝诊断、位置和调用方责任均未定义。本基线只保留原始字段，不替后续任务选择策略。

## Acceptance

以下全部是本地合成、可精确判定的**候选预期例**，不是已运行结果。表中的 `""` 表示空字符串，其余字符串按代码格式逐字解释。

| 案例 ID | 输入 `path` | 预期 `server` | 预期 `share` | 预期 `anchor` | 预期 `remainder` | 预期 `kind` | 预期 `is_absolute` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `unc-with-remainder` | `\\server\share\docs\guide.md` | `server` | `share` | `\\server\share` | `docs\guide.md` | `unc-path` | `True` |
| `unc-share-root` | `\\server\share` | `server` | `share` | `\\server\share` | `""` | `unc-share-root` | `True` |
| `unc-case-and-unicode-preserved` | `\\Server\共享\目录\café.txt` | `Server` | `共享` | `\\Server\共享` | `目录\café.txt` | `unc-path` | `True` |
| `unc-punctuation-in-anchor` | `\\file-server01\team.share\drafts` | `file-server01` | `team.share` | `\\file-server01\team.share` | `drafts` | `unc-path` | `True` |

判定通过的条件是：四例输出的六个字段逐字段完全相等；每例都满足 `anchor == path`（share 根）或 `anchor + "\\" + remainder == path`（含 remainder）；每例重复调用结果相同。任一差异均可定位到具体案例 ID 和字段。上述例子不访问真实文件、目录或网络，也不断言任何输入应通过仓库边界检查。

## 限制

- 本任务只阅读仓库材料并建立候选契约；尚未创建或运行本主题的 Spike-07 原型、夹具或单元测试，因此没有新的实现观察或测试通过声明。
- 既有 UNC mutation 只提供字符串生成证据，矩阵另保存一次性 `PureWindowsPath` 纯词法观察；二者都不是本主题 UNC 识别器、真实 Windows 文件系统或网络共享的实测结果。
- 样本数量小且为人工构造，不能代表真实项目路径分布，也不能证明误报率、安全性或跨平台诊断等价。
- 纯词法识别不解析 DNS/NetBIOS 名称、SMB 连接、权限、符号链接、重解析点、挂载点、短文件名或真实目录身份；`is_absolute=True` 不是仓库边界、文件访问或授权结论。
- 正斜杠、混合斜杠、extended/device UNC、dot segment、重复或末尾分隔符、大小写等价、Unicode normalization、转义、保留名和 ADS 均不在本基线的已验证范围内。

## 未验证假设

- 假设六字段字典足以让任务 3.2 至 3.4 构造确定性的最小原型；它是否适合长期 API、JSON/SARIF 诊断或其他 Spike 尚未验证。
- 假设把输入先限制为传统双反斜杠 UNC、完整 server/share 和无 dot segment 的形式，足以隔离本主题；真实调用方是否能满足该输入域尚未验证。
- 假设逐字保留 server、share 和 remainder 能避免在识别阶段引入隐藏规范化；这是否满足后续大小写碰撞、Unicode 等价或跨平台输出要求仍未决定。
- 假设把完整传统 UNC 和 share 根都标为候选模型内的绝对路径有助于最小分类；它不应被解释为已批准的 Specry 可移植性、安全或网络访问政策。
