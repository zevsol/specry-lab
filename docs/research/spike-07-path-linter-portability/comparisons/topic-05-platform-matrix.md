# Topic 05：URL percent escape 解码策略的 POSIX/Windows 语义对比矩阵

本文只记录 Spike-07 任务 5.14 的可替换 Phase-0 比较。矩阵区分既有夹具/测试预期、为暴露平台差异而写明的候选预期和本地实现观察；它们都不是已批准的 Specry 架构、生产 API、完整 URL 标准、路径等价规则、仓库安全策略或真实文件系统行为。

## 范围、预期层级与来源

- **独立解码层**：`decode_url_percent_escapes` 对完整字符串执行一次严格 UTF-8 percent decode，拒绝编码 `/` 与 `\`，但不识别 POSIX/Windows 路径类型，不执行 Unicode normalization、分隔符替换、dot-segment 归一化、大小写折叠或仓库边界裁决。
- **POSIX 侧**：使用 `PurePosixPath` 的纯词法字段作对照；仓库根边界只来自“先分别解码根和候选，再复用 POSIX 根边界与 dot-segment 实验”的组合入口。
- **Windows 侧**：使用 `PureWindowsPath` 的纯词法字段、分段和大小写比较作对照。主题 5 没有 Windows drive、drive-relative 或 UNC 的仓库边界入口，不能把 POSIX 组合入口的 allow/reject 写成 Windows 裁决。
- **Pair 层**：`compare_path_pair` 的 percent-decoding、mixed-separator 检查、NFC 和分隔符统一是独立候选规范化层，不代表任一操作系统的原生文件身份，也尚未与独立解码器或仓库边界入口集成。
- 下表的“预期”若标为**夹具契约**、**生成器契约**或**既有测试契约**，可由命名本地文件逐字段复核；若标为**纯路径候选预期**或**候选扩展**，只用于界定本次比较，不表示规则已获产品批准。实际返回值只放在“实现观察”列。
- 所有输入都是本地合成字符串。本次运行环境为 Linux；没有访问这些字符串对应的真实文件、目录或网络共享，也没有调用外部模型、付费 API 或公网服务。

以下来源代号只在本文内使用，矩阵每一行都给出对应来源：

| 代号 | 本地来源及其证据范围 |
| --- | --- |
| S1 | `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json:4-30`、`spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py:28-69` 与 `spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py:24-33,51-84,170-183`：五个精确解码预期、严格 UTF-8 单次扫描、两类编码分隔符拒绝和组合序列保留。 |
| S2 | `spikes/spike-07-path-linter-portability/src/topic_05_mutations.py:9-24,47-80`、`spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json:6-156` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_05_mutations.py:49-147`：POSIX、Windows、UNC 三类模板、15 条固定种子变体及精确解码断言；没有跨 family 等价或 linter 裁决。 |
| S3 | `spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_05_repository_boundary.py:1-11`、`spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31`、`spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_05_repository_boundary.py:21-60`：七条 POSIX 根边界预期、先解码再相对化的组合及严格前导 `..` 策略。 |
| S4 | `spikes/spike-07-path-linter-portability/fixtures/topic-05-pairwise-boundaries.json:4-125`、`spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-19,45-67,84-108` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_05_pairwise_boundaries.py:16-79`：八组 Pair 的 canonical、拒绝和定位预期，以及独立比较器。 |
| S5 | 本文“本地重放”中的内联 Python 探测：本次 `PurePosixPath`/`PureWindowsPath` 字段、独立解码、直接与组合边界及 Pair 的实际返回值；没有新增持久化原型或修改夹具。 |
| S6 | `docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md:20-43` 与 `docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略.md:75-81`：窄词法契约、U01 残余 escape 责任、U02 处理顺序与位置映射等未决边界。 |

## POSIX/Windows 差异矩阵

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| percent escape 对纯路径对象是普通字符，解码发生在平台词法观察之外 | `docs/caf%C3%A9.txt` | 独立解码**夹具契约**：输出 `docs/café.txt`。**纯路径候选预期**：未解码输入中的 `%C3%A9` 不会因构造 `PurePosixPath` 或 `PureWindowsPath` 自动变成 `é`。 | 独立解码逐字等于夹具。两种纯路径对象的原始 parts 均为 `("docs", "caf%C3%A9.txt")`；Windows 字符串视图把既有 `/` 显示为 `\`，但仍保留 `%C3%A9`。解码成功不表示任一路径语法、文件身份或仓库边界已验证。 | S1、S5 |
| 编码 dot segment 解码后才成为 `..` 段，但纯路径对象仍不消解它 | `docs/%2E%2E/guide.md` | 独立解码**夹具契约**：输出 `docs/../guide.md`。**纯路径候选预期**：原始段名为 `%2E%2E`，解码后段名为 `..`；`PurePosixPath`/`PureWindowsPath` 本身不负责本实验的 dot-segment 归一化。 | 原始两种纯路径 parts 均为 `("docs", "%2E%2E", "guide.md")`；解码后均为 `("docs", "..", "guide.md")`。另将解码结果交给独立 POSIX dot-segment 函数，实际得到 `guide.md`。三个结果属于不同处理层，不能把最后的归一化结果归给解码器或纯路径类。 | S1、S3、S5 |
| 同一前导 `/` 在 POSIX 与 Windows 纯路径中的绝对性不同，percent decode 不统一 anchor | mutation `/utf8-multibyte/docs/ca%66%C3%A9.txt` | **生成器契约**：解码为 `/utf8-multibyte/docs/café.txt`，不声明跨平台转换。**纯路径候选预期**：POSIX 有 `/` root 且绝对；Windows 有 root 无 drive，按当前纯路径规则不绝对。 | 解码逐字等于生成器预期。`PurePosixPath` 实际为 `root=anchor="/"`、`is_absolute=True`；`PureWindowsPath` 为 `drive=""`、`root=anchor="\\"`、`is_absolute=False`。两侧仅文件名中的 `%66` 与 `%C3%A9` 被解码，anchor 差异保持。 | S2、S5 |
| Windows drive/root 不是 POSIX 自动识别的 anchor | mutation `C:\repo\utf8-multibyte\docs\caf%C3%A9.%74xt` | **生成器契约**：解码为 `C:\repo\utf8-multibyte\docs\café.txt`。**纯路径候选预期**：Windows 识别 `C:` drive 与 root；POSIX 不识别该 drive，反斜杠仍是普通段字符。 | 解码逐字等于生成器预期。`PureWindowsPath` 实际为 `drive="C:"`、`root="\\"`、`anchor="C:\\"`、绝对路径，解码只改变最后一段；`PurePosixPath` 在解码前后都为空 drive/root、单个普通 part 且非绝对。生成器没有据此给出 Windows 或 POSIX 边界许可。 | S2、S5 |
| UNC server/share anchor 与 POSIX 反斜杠文件名语义不能混同 | mutation `\\server\share\repo\utf8-multibyte\docs\%63af%C3%A9.txt` | **生成器契约**：解码为 `\\server\share\repo\utf8-multibyte\docs\café.txt`，不验证 SMB 或网络身份。**纯路径候选预期**：Windows 识别 server/share anchor；POSIX 原输入不以 `/` 开头，反斜杠不分段。 | 解码逐字等于生成器预期。`PureWindowsPath` 实际为 `drive="\\\\server\\share"`、`root="\\"`、绝对路径及 server/share anchor；`PurePosixPath` 在解码前后都为空 drive/root、单个普通 part 且非绝对。没有把该字符串解释为真实网络共享。 | S2、S5 |
| 编码 `/` 与 `\` 在独立候选层共同拒绝，而不是交给平台分别解释 | `docs%2Fguide.md`；`docs%5cguide.md` | **既有测试契约**：两者均为 `encoded_separator / offset=4`，不返回部分 decoded。**纯路径候选预期**：未解码字符串中的 `%2F`、`%5c` 是普通字符，不自动形成分隔符。 | 独立解码对两者实际抛出相同 code 和 offset。两种纯路径类对两个原始输入都给出一个普通 part，未引入新段。该共同拒绝是本 Spike 的候选词法策略，不证明完整 POSIX/Windows 路径安全或 URL 保留字符规则。 | S1、S5 |
| 双编码分隔符外形只解码一次，残余 `%2F` 不会由纯路径对象变成新段 | `docs/%252Fguide.md` | 独立解码**夹具契约**：输出 `docs/%2Fguide.md`，不是 `docs//guide.md`，也不再次拒绝残余 `%2F`。**纯路径候选预期**：对一次解码结果构造纯路径对象时，`%2F` 仍是普通段字符。 | 独立解码逐字等于夹具；一次解码后的两种纯路径 parts 均为 `("docs", "%2Fguide.md")`。没有执行第二次解码，U01 的残余 escape 检测责任仍未解决；本行不证明其他调用层重复解码后的结果。 | S1、S5、S6 |
| Windows 纯路径大小写折叠没有被独立解码器或 Pair 继承 | **候选扩展**：左 `synthetic/work/repo/%44ocs/Guide.md`；右 `synthetic/work/repo/docs/guide.md` | **纯路径候选预期**：左侧先解码为 `synthetic/work/repo/Docs/Guide.md` 后，POSIX 纯路径比较仍区分大小写，Windows 纯路径词法比较折叠大小写。独立解码器与 Pair 的候选 canonical 均不做大小写折叠。这两条不是新增命名夹具案例。 | 左侧实际解码为上述 `Docs/Guide.md`；解码后的纯 POSIX 与纯 Windows 对右侧比较分别为 `False` 和 `True`。Pair 对原始左右输入实际返回 `reject / canonical_mismatch`，左 canonical 保留 `Docs/Guide.md`，右 canonical 保留 `docs/guide.md`。不构成真实 Windows 文件系统或生产大小写策略。 | S1、S4、S5 |

矩阵中相同的 decoded 或 canonical 只说明这些合成输入在当前候选实现中的结果，不表示 POSIX 与 Windows 的 anchor、分隔符、大小写、网络资源或文件身份语义因此相同。三种 mutation family 各 5 条且全部通过精确解码断言，但生成器从未声明跨 family 等价。

## POSIX 仓库根边界：处理顺序的可观察差异

下表固定根为 `/synthetic/work/repo`。“直接边界观察”只是把**未解码候选**交给既有 POSIX 边界函数的一次性探针，用于暴露处理顺序；它不是另一套已批准策略。“组合结果”才是主题 5 命名夹具的契约。Windows/UNC 没有对应边界预期。

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 编码 `.`/`..` 须先解码，才由本实验的 POSIX dot-segment 层归一化 | `/synthetic/work/repo/docs/%2E/draft/%2E%2E/guide.md` | 边界**夹具契约**：`allow / within_repository_root`，`normalized_relative="docs/guide.md"`。 | 组合入口逐字段返回夹具结果。未解码候选直接交给 POSIX 边界函数则实际返回 `allow`，但相对结果为 `docs/%2E/draft/%2E%2E/guide.md`；相同 allow 不代表两条处理链的归一化语义相同。 | S3、S5 |
| 编码前导 `..` 不能在未解码时被当作普通段名而放行 | `/synthetic/work/repo/%2E%2E/outside.md` | 边界**夹具契约**：`reject / parent_directory_escape`，`normalized_relative="../outside.md"`。 | 组合入口逐字段返回拒绝。未解码候选直接交给 POSIX 边界函数实际为 `allow / within_repository_root`，相对结果 `%2E%2E/outside.md`；先解码则段名变为 `..` 并触发本实验拒绝。该对照只覆盖当前纯词法函数，不是真实文件系统攻击或授权测试。 | S3、S5 |
| 越界后看似重入仍由候选严格策略拒绝 | `/synthetic/work/repo/%2E%2E/repo/docs.md` | 边界**夹具契约**：`reject / parent_directory_escape`，`normalized_relative="../repo/docs.md"`；不得只因最终文本看似重入而放行。 | 组合入口逐字段返回拒绝。未解码直接边界观察则为 `allow`，相对结果 `%2E%2E/repo/docs.md`。拒绝来自“先解码，再 POSIX 相对化及严格穿越历史检查”，不是纯路径对象自动提供的安全裁决。 | S3、S5 |
| 编码相似前缀仍按完整路径段而非字符串前缀判断 | `/synthetic/work/repo%2Dother/secret.md` | 边界**夹具契约**：解码为 `/synthetic/work/repo-other/secret.md` 后 `reject / outside_repository_root`，`normalized_relative=null`。 | 组合入口逐字段返回拒绝；未解码直接边界观察也为相同拒绝，因为 `repo%2Dother` 已不属于根路径段。该样本的一致不推广为所有编码/未解码输入都一致，也不构成 Windows/UNC 边界证据。 | S3、S5 |

七条命名边界夹具均逐字段通过，其中三条允许、四条拒绝。`allow` 只表示当前 POSIX 合成实验结果，不是文件访问授权；直接边界观察也没有被集成为备用调用链。

## 横切 Pair 层：不要误记为操作系统差异

下表比较独立解码器、纯路径对象与任务 5.13 的 Pair 层。它们用于暴露转换责任差异，不是额外的 Windows 文件系统或 POSIX 标准证据。

| 规则 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| percent UTF-8 等价来自 Pair 的主动解码，不是纯路径比较 | 左 `synthetic/work/repo/docs/caf%C3%A9.txt`；右 `synthetic/work/repo/docs/café.txt` | Pair **夹具契约**：`equivalent / canonical_match`，两侧 canonical 均为 `synthetic/work/repo/docs/café.txt`。**纯路径候选预期**：原始左右字符串直接比较时不自动解码。 | 原始 `PurePosixPath` 与 `PureWindowsPath` 比较实际均为 `False`；独立解码左侧得到右侧文本，Pair 逐字段等于夹具。Pair 等价不能证明真实文件身份。 | S1、S4、S5 |
| 畸形 escape 与无效 UTF-8 是候选词法拒绝，不是平台路径诊断 | 左分别为 `synthetic/work/repo/docs/bad%2.txt`、`synthetic/work/repo/docs/%FF.txt`；右分别为 `bad2.txt`、`.txt` 的同一前缀路径 | Pair **夹具契约**：前者 `reject / malformed_percent_encoding`、`left[28]`；后者 `reject / invalid_percent_utf8`、`left[25]`；canonical 均为 `null`。 | Pair 对两者逐字段返回夹具结果，消息分别定位原始 `%` 与 `%FF` 起始位置。没有把这些拒绝归给 POSIX 或 Windows，也没有聚合同一成员之外的额外错误。 | S4、S5 |
| Unicode NFC/NFD 等价来自 Pair，而不是独立解码器或纯路径比较 | NFC `synthetic/work/repo/docs/café.txt` 对 NFD `synthetic/work/repo/docs/café.txt` | Pair **夹具契约**：NFC 后 `equivalent / canonical_match`，canonical 为 `synthetic/work/repo/docs/café.txt`。独立解码器不执行 NFC，纯路径直接比较不执行本实验的 NFC。 | 独立解码实际逐字保留 NFD 右侧；两种纯路径类对原始 NFC/NFD 输入的比较均为 `False`；Pair 逐字段等于夹具。不据此推断 macOS、Windows、Linux 或其他真实文件系统名称等价。 | S1、S4、S5 |
| 各自统一的分隔符可在 Pair 中等价，但 POSIX 与 Windows 纯路径比较不同 | 左 `synthetic\work\repo\docs\guide.md`；右 `synthetic/work/repo/docs/guide.md` | Pair **夹具契约**：`equivalent / canonical_match`，canonical 均为 `synthetic/work/repo/docs/guide.md`。**纯路径候选预期**：独立解码器不替换分隔符；POSIX 比较为不等，Windows 纯路径词法比较为相等。 | 独立解码两侧均逐字不变；纯 POSIX 与纯 Windows 比较实际分别为 `False` 和 `True`，Pair 逐字段等于夹具。Pair canonical 不是 POSIX 原生等价或真实 Windows 文件身份。 | S1、S4、S5 |
| 单路径混用分隔符由 Pair 拒绝，独立解码器和纯路径构造不执行该拒绝 | 左 `synthetic\work\repo\docs\draft/guide.md`；右 `synthetic/work/repo/docs/draft/guide.md` | Pair **夹具契约**：`reject / mixed_separator`，canonical 均为 `null`，诊断 `member="left"`、`offset=30`。独立解码器只解码 percent escape。 | 独立解码实际逐字保留左侧；`PurePosixPath` 给出两个 parts，`PureWindowsPath` 给出六个 parts，二者构造本身均未返回 Pair 拒绝；Pair 逐字段返回 `left[30]` 诊断。两种结果并存于不同实验层，组合责任未决定。 | S1、S4、S5、S6 |
| NFC 不是兼容性折叠，也不是平台大小写或文件身份规则 | 左 `synthetic/work/repo/docs/①.txt`；右 `synthetic/work/repo/docs/1.txt` | Pair **夹具契约**：`reject / canonical_mismatch`，canonical 分别保留 `①.txt` 与 `1.txt`。 | Pair 逐字段返回夹具结果，canonical 分别为 `synthetic/work/repo/docs/①.txt` 和 `synthetic/work/repo/docs/1.txt`。`canonical_mismatch` 只表示成对不等价，不是单路径非法或任一平台拒绝。 | S4、S5 |

## 实际运行观察

- 本文“本地重放”的内联探测从仓库根目录以退出码 `0` 完成。它逐字段断言五条独立解码结果、15 条 mutation 解码结果、七条仓库根边界结果和八组 Pair 结果均等于各自夹具，并记录矩阵中的纯路径字段、未解码直接边界对照、大小写候选扩展和横切观察。
- 四个 `python -m json.tool` 命令均以退出码 `0` 完成，分别核对独立有效夹具、mutation corpus、仓库边界夹具和 Pair 夹具可解析；该结果只证明 JSON 语法。
- 从仓库根目录运行 `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_05_*.py' -v`，实际得到 `Ran 9 tests in 0.080s` 和 `OK`，九项测试均为 `ok`。
- 运行 `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 113 tests in 1.340s` 和 `OK`，列出的 113 项测试均为 `ok`。耗时只是当前环境观察，不作为重放断言或性能门槛。
- 本任务只新增本文，没有新增或修改原型、夹具和测试。纯路径字段、未解码直接边界对照及大小写候选扩展只存在于内联探测，不因完整套件通过就获得独立持久化测试覆盖。
- 比较和测试均只使用本地源码与合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 矩阵只覆盖所列合成字符串，不代表真实项目路径分布，也不证明完整 POSIX 标准、Windows API、UNC、SMB、URI/RFC 3986 或文件系统语义符合性。
- `PurePosixPath` 和 `PureWindowsPath` 是纯词法工具。其字段、大小写比较和分段不等于在相应操作系统上执行了路径解析、文件访问或授权；当前 Linux 环境不能验证 Windows 实机或真实网络共享行为。
- 独立解码器的非空与 4096 code point 上限是实验约束，不是操作系统限制。它不解析 URL scheme、authority、query 或 fragment，不采用 form `+` 规则，也不处理所有保留字符、NUL、其他字符集或完整控制字符策略。
- 编码分隔符拒绝只覆盖 `%2F` 与 `%5C` 的十六进制大小写形式。一次解码所得 `..`、残余 `%HH` 外形文本、空诊断或 decoded 字符串都不表示路径有效、存在、可访问、位于仓库内或应被 linter 允许。
- 根边界实验只有七条同一 POSIX 根的命名夹具。drive-relative、有 root 无 drive、Windows drive 和 UNC 根都没有主题 5 的统一边界裁决；未解码直接边界对照只是本次探针，不是已集成备选管线。
- Pair 是独立候选层，尚未与独立解码器、诊断函数或仓库边界入口组合；处理顺序、冲突处理、双重编码、原始位置重映射和完整调用链行为未验证。表中偏移是当前实现的 Python 字符串位置，不是字节、UTF-16 code unit 或编辑器列号。
- mutation corpus 只验证可重复字符串生成、单点 ASCII 字母编码和各自单次解码输出，不证明三种 family 的语义等价，也不扩大真实输入代表性。
- 所有实现均为纯字符串处理，没有解析符号链接、重解析点、挂载点、权限、短文件名、保留名称、末尾点/空格、device path、ADS 或真实目录身份。本文没有测量或推断性能。

## 未验证假设与未决项

- **H01：** 假设 `PurePosixPath`/`PureWindowsPath` 的字段与比较足以暴露本任务最小词法差异；它们是否适合长期解析责任、跨 Python 版本兼容或真实调用方输入尚未验证。
- **H02：** 假设“先执行一次严格 percent decode，再复用 POSIX 根边界”的组合足以隔离本主题；该顺序是否适合 Windows/UNC、是否改变调用方预期及越界后重入策略均未批准。
- **H03：** 假设严格 UTF-8、拒绝编码分隔符、单次解码及当前输入边界适合作为本 Spike 的公共词法实验；真实 URL 上下文、其他字符集、合法字面 `%` 内容和长期安全收益尚未验证。
- **H04：** 假设直接复用主题 1 的 Pair 比较器足以隔离 percent、Unicode 和 separator 成对边界；它与独立解码器及仓库边界的组合顺序、诊断责任和长期字段兼容性仍未验证。
- **H05：** 假设当前样本能暴露 anchor、编码 dot segment、编码分隔符、根边界、大小写、percent 和 Unicode 层差异；样本代表性、故障发现能力和生产默认策略均未验证。
- **U01 仍未解决：** 一次解码后仍呈 `%HH` 外形的文本应保留、拒绝还是由后续层分类，以及如何避免不同调用方重复解码，没有因本矩阵而确定。
- **U02 仍未解决：** percent decode、Unicode normalization、mixed-separator 处理、dot-segment 归一化、平台 anchor 识别及仓库边界检查的长期顺序和原始位置映射仍未决定。
- 大小写是否进入跨平台 canonical 等价关系仍未决定；`PureWindowsPath` 的词法折叠不能替代真实文件系统配置证据。
- 本文没有形成或暗示任何已批准的 Specry 长期架构。

## 本地重放

从仓库根目录运行以下命令。它只导入本地原型、命名夹具和 Python 标准库，输出用于核对“实现观察”列；候选扩展和未解码直接边界对照没有被该命令宣称为已批准或已集成行为。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

spike = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike / "src"))
from posix_dot_segment_归一化 import normalize_posix_dot_segments
from topic_01_pairwise_boundaries import compare_path_pair
from topic_01_repository_boundary import classify_repository_path
from topic_05_repository_boundary import classify_url_percent_escape_repository_path
from url_percent_escape_解码策略 import UrlPercentEscapeRejection, decode_url_percent_escapes


def load(name):
    return json.loads((spike / "fixtures" / name).read_text(encoding="utf-8"))


def view(path_type, raw):
    path = path_type(raw)
    return {
        "text": str(path),
        "drive": path.drive,
        "root": path.root,
        "anchor": path.anchor,
        "parts": list(path.parts),
        "is_absolute": path.is_absolute(),
    }


def decoding(raw):
    try:
        return {"decoded": decode_url_percent_escapes(raw)}
    except UrlPercentEscapeRejection as error:
        return {"code": error.code, "offset": error.offset}


valid = load("url-percent-escape-解码策略-valid.json")
for case in valid["cases"]:
    assert decode_url_percent_escapes(case["path"]) == case["expected_decoded"]
valid_by_id = {case["id"]: case for case in valid["cases"]}

mutations = load("mutations/topic-05.json")
assert len(mutations["cases"]) == 15
for case in mutations["cases"]:
    assert decode_url_percent_escapes(case["path"]) == case["expected_decoded"]
mutation_by_id = {case["id"]: case for case in mutations["cases"]}

boundary = load("topic-05-repository-boundary.json")
boundary_results = {}
raw_boundary_results = {}
for case in boundary["cases"]:
    actual = classify_url_percent_escape_repository_path(
        boundary["repository_root"], case["candidate"]
    )
    assert actual == case["expected"]
    boundary_results[case["id"]] = actual
    raw_boundary_results[case["id"]] = classify_repository_path(
        boundary["repository_root"], case["candidate"]
    )

pairs = load("topic-05-pairwise-boundaries.json")
pair_results = {}
for pair in pairs["pairs"]:
    actual = compare_path_pair(pair["left"], pair["right"])
    assert actual == pair["expected"]
    pair_results[pair["id"]] = actual
pair_by_id = {pair["id"]: pair for pair in pairs["pairs"]}

encoded_dot = valid_by_id["encoded-dot-segment-decoded-only"]
decoded_dot = decode_url_percent_escapes(encoded_dot["path"])
double_encoded = valid_by_id["double-encoded-separator-one-pass"]
decoded_double = decode_url_percent_escapes(double_encoded["path"])

platform_mutations = {}
for case_id in (
    "posix-utf8-multibyte",
    "windows-utf8-multibyte",
    "unc-utf8-multibyte",
):
    case = mutation_by_id[case_id]
    decoded = decode_url_percent_escapes(case["path"])
    platform_mutations[case_id] = {
        "input": case["path"],
        "expected_decoded": case["expected_decoded"],
        "actual_decoded": decoded,
        "raw_posix": view(PurePosixPath, case["path"]),
        "decoded_posix": view(PurePosixPath, decoded),
        "raw_windows": view(PureWindowsPath, case["path"]),
        "decoded_windows": view(PureWindowsPath, decoded),
    }

encoded_upper = "synthetic/work/repo/%44ocs/Guide.md"
lower = "synthetic/work/repo/docs/guide.md"
decoded_upper = decode_url_percent_escapes(encoded_upper)
percent_pair = pair_by_id["url-percent-utf8-equivalent"]
unicode_pair = pair_by_id["url-unicode-nfc-nfd-equivalent"]
uniform_pair = pair_by_id["url-uniform-separator-equivalent"]
mixed_pair = pair_by_id["url-mixed-within-one-path-rejected"]

observations = {
    "utf8": {
        "input": valid_by_id["utf8-multibyte"]["path"],
        "decoded": decode_url_percent_escapes(valid_by_id["utf8-multibyte"]["path"]),
        "raw_posix": view(PurePosixPath, valid_by_id["utf8-multibyte"]["path"]),
        "raw_windows": view(PureWindowsPath, valid_by_id["utf8-multibyte"]["path"]),
    },
    "encoded_dot_segment": {
        "input": encoded_dot["path"],
        "decoded": decoded_dot,
        "raw_posix": view(PurePosixPath, encoded_dot["path"]),
        "decoded_posix": view(PurePosixPath, decoded_dot),
        "raw_windows": view(PureWindowsPath, encoded_dot["path"]),
        "decoded_windows": view(PureWindowsPath, decoded_dot),
        "decoded_posix_dot_normalization": normalize_posix_dot_segments(decoded_dot),
    },
    "platform_mutations": platform_mutations,
    "encoded_separators": {
        raw: {
            "decode": decoding(raw),
            "posix": view(PurePosixPath, raw),
            "windows": view(PureWindowsPath, raw),
        }
        for raw in ("docs%2Fguide.md", "docs%5cguide.md")
    },
    "double_encoded_separator": {
        "input": double_encoded["path"],
        "decoded": decoded_double,
        "decoded_posix": view(PurePosixPath, decoded_double),
        "decoded_windows": view(PureWindowsPath, decoded_double),
    },
    "repository_boundary": {
        "root": boundary["repository_root"],
        "selected": {
            case_id: {
                "candidate": next(
                    case["candidate"] for case in boundary["cases"]
                    if case["id"] == case_id
                ),
                "decoded_candidate": decode_url_percent_escapes(next(
                    case["candidate"] for case in boundary["cases"]
                    if case["id"] == case_id
                )),
                "raw_direct_posix_boundary": raw_boundary_results[case_id],
                "combined_fixture_result": boundary_results[case_id],
            }
            for case_id in (
                "allow-dot-segments-staying-inside",
                "reject-leading-parent-escape",
                "reject-similar-prefix-sibling",
                "reject-parent-escape-before-apparent-reentry",
            )
        },
    },
    "case_extension": {
        "encoded_upper": encoded_upper,
        "decoded_upper": decoded_upper,
        "lower": lower,
        "decoded_posix_equals_lower": PurePosixPath(decoded_upper) == PurePosixPath(lower),
        "decoded_windows_equals_lower": PureWindowsPath(decoded_upper) == PureWindowsPath(lower),
        "pair_raw": compare_path_pair(encoded_upper, lower),
    },
    "pair_and_pure_path": {
        "percent_utf8": {
            "raw_posix_equal": PurePosixPath(percent_pair["left"]) == PurePosixPath(percent_pair["right"]),
            "raw_windows_equal": PureWindowsPath(percent_pair["left"]) == PureWindowsPath(percent_pair["right"]),
            "decoded_left": decode_url_percent_escapes(percent_pair["left"]),
            "pair": pair_results[percent_pair["id"]],
        },
        "unicode_nfc_nfd": {
            "raw_posix_equal": PurePosixPath(unicode_pair["left"]) == PurePosixPath(unicode_pair["right"]),
            "raw_windows_equal": PureWindowsPath(unicode_pair["left"]) == PureWindowsPath(unicode_pair["right"]),
            "decoded_right": decode_url_percent_escapes(unicode_pair["right"]),
            "right_is_nfd_unchanged": decode_url_percent_escapes(unicode_pair["right"]) == unicode_pair["right"],
            "pair": pair_results[unicode_pair["id"]],
        },
        "uniform_separator": {
            "decoded_left": decode_url_percent_escapes(uniform_pair["left"]),
            "decoded_right": decode_url_percent_escapes(uniform_pair["right"]),
            "raw_posix_equal": PurePosixPath(uniform_pair["left"]) == PurePosixPath(uniform_pair["right"]),
            "raw_windows_equal": PureWindowsPath(uniform_pair["left"]) == PureWindowsPath(uniform_pair["right"]),
            "pair": pair_results[uniform_pair["id"]],
        },
        "mixed_separator": {
            "decoded_left": decode_url_percent_escapes(mixed_pair["left"]),
            "left_unchanged": decode_url_percent_escapes(mixed_pair["left"]) == mixed_pair["left"],
            "raw_posix": view(PurePosixPath, mixed_pair["left"]),
            "raw_windows": view(PureWindowsPath, mixed_pair["left"]),
            "pair": pair_results[mixed_pair["id"]],
        },
        "selected_rejections": {
            key: pair_results[key]
            for key in (
                "url-percent-malformed-rejected",
                "url-percent-invalid-utf8-rejected",
                "url-percent-encoded-separator-rejected",
                "url-unicode-compatibility-mismatch-rejected",
            )
        },
    },
}
print(json.dumps(observations, ensure_ascii=False, indent=2))
PY
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-pairwise-boundaries.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_05_*.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```
