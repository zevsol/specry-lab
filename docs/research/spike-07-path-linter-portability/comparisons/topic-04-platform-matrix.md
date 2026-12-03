# Topic 04：混合斜杠规范化的 POSIX/Windows 语义对比矩阵

本文只记录 Spike-07 任务 4.14 的可替换 Phase-0 比较。矩阵区分既有夹具预期、为暴露差异而写明的候选预期和本地实现观察；它们都不是已批准的 Specry 架构、生产 API、路径等价规则、仓库安全策略、完整 POSIX/Windows 标准结论或真实文件系统行为。

## 范围、预期层级与来源

- **POSIX 侧**：使用 `PurePosixPath` 的纯词法字段，以及主题 4 的 `normalize_mixed_separators` 和 `classify_mixed_separator_repository_path`。独立规范化器把两种斜杠都当作候选分隔符，不是 POSIX 语法验证器；边界入口先转换分隔符，再显式复用 POSIX 边界实验。
- **Windows 侧**：使用 `PureWindowsPath` 的纯词法字段、分段和相等性作对照。主题 4 没有 Windows drive 或 UNC 的混合斜杠仓库边界入口，不能把 POSIX 组合入口的结果写成 Windows 边界裁决。
- **Pair 层**：`compare_path_pair` 的 percent-decoding、mixed-separator 检查和 NFC 是独立候选规范化层，不代表任一操作系统的原生文件身份或等价关系，也尚未与独立规范化器或仓库边界入口集成。
- 下表的“预期”若标为**夹具契约**或**生成器契约**，可由命名夹具和现有测试逐字段复核；若标为**纯路径候选预期**或**候选扩展**，只用于界定本次比较，不表示该规则已获产品批准。实际返回值只放在“实现观察”列。
- 所有输入都是本地合成字符串。本次运行环境为 Linux；没有访问这些字符串对应的真实文件或网络共享，也没有调用外部模型、付费 API 或公网服务。

以下来源代号只在本文内使用，矩阵每一行都给出对应来源：

| 代号 | 本地来源及其证据范围 |
| --- | --- |
| S1 | `spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json:4-34`、`spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py:4-17` 与 `spikes/spike-07-path-linter-portability/tests/test_混合斜杠规范化.py:23-35`：六个混合斜杠输入、精确规范化预期、逐字符替换实现和测试。 |
| S2 | `spikes/spike-07-path-linter-portability/src/topic_04_mutations.py:9-14,28-31,51-80`、`spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_04_mutations.py:53-129`：POSIX、Windows、UNC 三类模板、18 条固定种子变体和精确规范化断言；没有跨 family 等价或 linter 裁决。 |
| S3 | `spikes/spike-07-path-linter-portability/fixtures/topic-04-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_04_repository_boundary.py:1-11`、`spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_04_repository_boundary.py:20-59`：七条 POSIX 根边界预期、先规范化再相对化的组合及严格前导 `..` 策略。 |
| S4 | `spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json:4-125`、`spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-19,45-67,84-108` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_04_pairwise_boundaries.py:16-79`：八组 Pair 的 canonical、拒绝和定位预期，以及独立比较器。 |
| S5 | 本文“本地重放”中的内联 Python 探测：本次 `PurePosixPath`/`PureWindowsPath` 字段、规范化、边界及 Pair 的实际返回值；没有新增持久化原型或修改夹具。 |
| S6 | `docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md:18-39,56-68` 与 `docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化.md:69-75`：窄词法契约、POSIX 反斜杠限制，以及 U01 至 U05 的未决边界。 |

## POSIX/Windows 差异矩阵

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 同一混合字符串的分段单位不同 | `docs\draft/guide.md`，分别交给 `PurePosixPath`、`PureWindowsPath` 和独立规范化器 | 规范化器**夹具契约**：输出 `docs/draft/guide.md`。**纯路径候选预期**：POSIX 只把 `/` 当分隔符，反斜杠留在普通段字符中；Windows 纯路径把两种字符都当分隔符。 | 规范化逐字等于夹具。`PurePosixPath` 实际给出 `parts=("docs\\draft", "guide.md")`、空 drive/root 且非绝对；`PureWindowsPath` 给出 `parts=("docs", "draft", "guide.md")`，字符串视图统一显示反斜杠。三个结果属于不同契约，规范输出不证明原 POSIX 文件名身份被保留。 | S1、S5 |
| 统一反斜杠与正斜杠的等价性取决于路径模型和候选层 | 左 `synthetic\work\repo\docs\guide.md`；右 `synthetic/work/repo/docs/guide.md` | Pair **夹具契约**：`equivalent / canonical_match`，两侧 canonical 均为 `synthetic/work/repo/docs/guide.md`。**纯路径候选预期**：`PurePosixPath` 比较为不等，`PureWindowsPath` 的词法比较为相等；独立规范化器只负责把左侧改为 `/`。 | 两个纯路径比较实际分别为 `False` 和 `True`；独立规范化器两侧均返回上述正斜杠字符串；Pair 逐字段等于夹具。不能由 Pair 或独立规范化器的结果反推 POSIX 原生等价，也不能把 Windows 纯路径相等当作真实文件身份。 | S1、S4、S5 |
| drive/root 是 Windows anchor，不是替换分隔符后自动获得的 POSIX anchor | `C:\repo/docs\guide.md`；另观察其规范输出 `C:/repo/docs/guide.md` | 规范化器**夹具契约**：输出 `C:/repo/docs/guide.md`，保留 `C:` 但不分类。**纯路径候选预期**：Windows 输入具有 `C:` drive 和 root；POSIX 不识别该 drive，且不因为它含冒号就成为绝对路径。 | 原输入的 `PureWindowsPath` 实际给出 `drive="C:"`、`root="\\"`、`anchor="C:\\"`、`is_absolute=True`；`PurePosixPath` 给出空 drive/root、`parts=("C:\\repo", "docs\\guide.md")`、`is_absolute=False`。规范化后 Windows 字段保持同类 anchor，POSIX 字段则为 `parts=("C:", "repo", "docs", "guide.md")` 且仍非绝对。规范化器本身没有返回这些字段或许可结论。 | S1、S5 |
| UNC server/share anchor 与 POSIX `//` root 不能混同 | `\\server\share/repo\guide.md`；另观察其规范输出 `//server/share/repo/guide.md` | 规范化器**夹具契约**：逐一转换开头及后续反斜杠，输出 `//server/share/repo/guide.md`，不识别网络共享。**纯路径候选预期**：Windows 把 server/share 作为 drive/anchor；POSIX 原输入不以 `/` 开头，规范输出中的恰好两个前导 `/` 只按当前纯 POSIX 路径规则观察。 | 原输入的 `PureWindowsPath` 实际给出 `drive="\\\\server\\share"`、`root="\\"`、绝对路径及 server/share anchor；`PurePosixPath` 给出空 drive/root、两个普通 parts 且非绝对。规范输出的 `PurePosixPath` 为 `drive=""`、`root=anchor="//"`、后续普通段 `server/share/repo/guide.md` 且绝对；`PureWindowsPath` 仍识别为 UNC。没有把 POSIX `//` 解释为 SMB 身份。 | S1、S5 |
| mutation 的三种 family 是不同语法模板，不是等价路径 | POSIX `/mixed-relative\docs/draft/guide.md`；Windows `C:\repo\mixed-relative/docs\draft\guide.md`；UNC `\\server\share\repo\mixed-relative\docs/draft\guide.md` | **生成器契约**：三者分别以 `/`、`C:\repo\`、`\\server\share\repo\` 为受保护前缀，只在尾部翻转一个分隔符；`expected_normalized` 分别为 `/mixed-relative/docs/draft/guide.md`、`C:/repo/mixed-relative/docs/draft/guide.md`、`//server/share/repo/mixed-relative/docs/draft/guide.md`。不预期跨 family 等价或 allow/reject。 | 当前 18 条夹具中每个 family 各 6 条；上述三条实际存在，独立规范化结果逐字等于各自 `expected_normalized`。生成器和测试没有把这些结果合并成同一身份，也没有产生 Windows/UNC 仓库边界裁决。 | S2、S5 |
| 混合分隔符必须先显式转换，才进入本实验的 POSIX 根边界 | 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo\docs/./draft\../guide.md`；同一原始字符串另交给两种纯路径类 | 边界**夹具契约**：`allow / within_repository_root`、`normalized_relative="docs/guide.md"`。**纯路径候选预期**：未转换的 POSIX 输入因 `repo\docs` 是单个普通段而不能直接相对化到根；Windows 纯路径可识别两种分隔符但仍保留 `..`，且没有本主题的 allow/reject 契约。 | 组合入口逐字段返回夹具允许结果。原始 `PurePosixPath.relative_to` 实际抛出 `ValueError`；`PureWindowsPath` 给出无 drive、有 root、非绝对，根内相对 parts 为 `("docs", "draft", "..", "guide.md")`。允许结果来自“先规范化，再 POSIX 相对化及 dot-segment 处理”，不是任一纯路径类自动提供的安全裁决。 | S3、S5 |
| 越界后看似重入由候选严格策略拒绝，而不是由平台路径类决定 | 根同上，候选 `/synthetic/work/repo\../repo/docs.md` | 边界**夹具契约**：`reject / parent_directory_escape`、`normalized_relative="../repo/docs.md"`；不得仅因最终文本看似回到根内而放行。Windows 纯路径对照没有对应的边界预期。 | 组合入口逐字段返回上述拒绝。实现先把 `\` 转为 `/`，再由 POSIX 归一化器得到前导 `..` 并拒绝；这是本 Spike 的严格穿越历史策略，不是 POSIX/Windows 文件系统授权结果。 | S3、S5 |
| 相似字符串前缀不等于完整路径段包含 | 根同上，候选 `/synthetic/work/repo-other\secret.md` | 边界**夹具契约**：`reject / outside_repository_root`、`normalized_relative=null`；候选虽以根字符串开头，却位于兄弟目录。Windows 没有本主题的对应边界预期。 | 组合入口逐字段返回上述拒绝；测试另确认原候选确实以根字符串开头。拒绝来自转换后 `PurePosixPath.relative_to` 的完整段关系，不是字符串 `startswith`，也没有解析真实目录、符号链接或重解析点。 | S3、S5 |
| 纯 Windows 大小写折叠没有被独立规范化器或 Pair 继承 | **候选扩展**：`synthetic\work\repo\Docs\Guide.md` 对 `synthetic\work\repo\docs\guide.md`；两者各自只使用反斜杠 | **纯路径候选预期**：POSIX 比较区分大小写，Windows 纯路径词法比较折叠大小写。独立规范化器只换分隔符，Pair 的候选 canonical 不折叠大小写，因此两层仍应保留大小写差异。这两条不是新增命名夹具案例。 | 纯 POSIX 与纯 Windows 比较实际分别为 `False` 和 `True`。独立规范化器输出分别为 `synthetic/work/repo/Docs/Guide.md` 与 `synthetic/work/repo/docs/guide.md`；Pair 实际返回 `reject / canonical_mismatch`，canonical 逐字保留上述大小写。该差异不构成真实 Windows 文件系统或生产大小写策略。 | S1、S4、S5 |

矩阵中相同的 canonical 或 allow/reject 只说明这些合成输入在当前候选实现中的结果，不表示 POSIX 与 Windows 的 anchor、分隔符、大小写、网络资源或文件身份语义因此相同。

## 横切规范化层：不要误记为操作系统差异

下表比较独立规范化器、纯路径对象与任务 4.13 的 Pair 层。它们用于暴露处理顺序和责任差异，不是额外的 Windows 文件系统或 POSIX 标准证据。

| 规则 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 单路径混用分隔符在独立规范化器与 Pair 中结论不同 | 左 `synthetic\work\repo\docs\draft/guide.md`；右 `synthetic/work/repo/docs/draft/guide.md` | Pair **夹具契约**：`reject / mixed_separator`，canonical 均为 `null`，诊断 `member="left"`、`offset=30`。独立规范化器的候选契约则只替换分隔符，不执行混合拒绝。 | Pair 逐字段返回夹具结果，消息为 `left[30]: 同一路径不得混用 '/' 和 '\\' 分隔符。`；独立规范化器对左侧实际返回 `synthetic/work/repo/docs/draft/guide.md`。两种结果并存于不同实验层，U01 未解决。 | S1、S4、S5、S6 |
| percent UTF-8 解码由 Pair 主动执行 | 左 `synthetic\work\repo\docs\caf%C3%A9.txt`；右 `synthetic\work\repo\docs\café.txt` | Pair **夹具契约**：`equivalent / canonical_match`，两侧 canonical 均为 `synthetic/work/repo/docs/café.txt`。独立规范化器和纯路径对象没有被赋予 percent-decoding 预期。 | Pair 逐字段返回夹具结果；独立规范化器对左侧实际只返回 `synthetic/work/repo/docs/caf%C3%A9.txt`，保留编码；`PurePosixPath` 和 `PureWindowsPath` 对原始左右输入的直接比较均为 `False`。Pair 等价不能证明真实文件身份。 | S1、S4、S5 |
| 编码分隔符不会经 Pair 变成段结构 | 左 `synthetic\work\repo\docs%2Fguide.md`；右 `synthetic\work\repo\docs\guide.md` | Pair **夹具契约**：`reject / encoded_separator`，canonical 均为 `null`，诊断 `member="left"`、`offset=24`。独立规范化器不做 percent decode，因此只替换原有反斜杠。 | Pair 逐字段返回夹具结果；独立规范化器对左侧实际返回 `synthetic/work/repo/docs%2Fguide.md`。本行不证明把两个入口任意组合后仍有相同诊断或原始位置映射。 | S1、S4、S5 |
| Unicode NFC/NFD 等价来自 Pair，而不是独立规范化器或纯路径比较 | NFC `synthetic\work\repo\docs\café.txt` 对 NFD `synthetic\work\repo\docs\café.txt` | Pair **夹具契约**：NFC 后 `equivalent / canonical_match`，canonical 为 `synthetic/work/repo/docs/café.txt`。独立规范化器只换分隔符，纯路径直接比较不执行本实验的 NFC。 | Pair 逐字段返回夹具结果；独立规范化器对 NFD 右侧实际返回仍含组合 acute accent 的 `synthetic/work/repo/docs/café.txt`；两种纯路径类对原始 NFC/NFD 输入的比较均为 `False`。不据此推断真实文件系统名称等价。 | S1、S4、S5 |
| NFC 不是兼容性折叠 | 左 `synthetic\work\repo\docs\①.txt`；右 `synthetic\work\repo\docs\1.txt` | Pair **夹具契约**：`reject / canonical_mismatch`，canonical 分别保留 `①.txt` 与 `1.txt`。独立规范化器同样不应把兼容字符 `①` 改成 `1`。 | Pair 逐字段返回夹具结果，canonical 分别为 `synthetic/work/repo/docs/①.txt` 和 `synthetic/work/repo/docs/1.txt`；独立规范化器也只转换分隔符并保留两个文件名。`canonical_mismatch` 不是单路径非法或平台拒绝。 | S1、S4、S5 |

## 实际运行观察

- 本文“本地重放”的内联探测从仓库根目录以退出码 `0` 完成。它逐字段断言六条独立规范化结果、七条仓库根边界结果和八组 Pair 结果均等于各自夹具，并确认 18 条 mutation 的规范化结果等于各自预期；矩阵中的纯路径字段、大小写候选扩展和横切观察也取自该次输出。
- 从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 87 tests` 和 `OK`，列出的 87 项测试均为 `ok`。耗时只是环境观察，不作为重放断言或性能门槛。
- 本任务只新增本文，没有新增或修改原型、夹具和测试。大小写对照及原始混合路径直接交给纯路径类的结果只存在于内联探测，不因完整套件通过就获得独立持久化测试覆盖。
- 比较和测试均只使用本地源码与合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 矩阵只覆盖所列合成字符串，不代表真实项目路径分布，也不证明完整 POSIX 标准、Windows API、UNC、SMB、URI 或文件系统语义符合性。
- `PurePosixPath` 和 `PureWindowsPath` 是纯词法工具。其字段、大小写比较和 `relative_to` 结果不等于在相应操作系统上执行了路径解析、文件访问或授权；当前 Linux 环境不能验证 Windows 实机或真实网络共享行为。
- 独立规范化器把真实 POSIX 中可作为普通文件名字符的反斜杠也转换为 `/`，可能改变名称含义。它只适用于显式声明的 mixed-separator 候选模型，canonical 输出不表示语法有效、路径存在、可访问、等价或应被允许。
- `PurePosixPath` 对恰好两个前导 `/` 的保留只是当前 Python 观察；本文没有验证不同 POSIX 实现对 `//` 的实现定义语义，也没有把规范输出 `//server/share/...` 认定为 POSIX 网络路径标准。
- 根边界实验只有七条同一 POSIX 根的命名夹具。drive-relative、有 root 无 drive、Windows drive 和 UNC 根都没有主题 4 的统一边界裁决；`allow` 不是文件访问授权，`equivalent` 也不是真实文件身份。
- Pair 是独立候选层，尚未与独立规范化器、诊断函数或仓库边界入口组合；处理顺序、冲突处理、双重编码、原始位置重映射和完整调用链行为未验证。表中偏移是当前实现的 Python 字符串位置，不是字节、UTF-16 code unit 或编辑器列号。
- mutation corpus 只验证可重复字符串生成、单点分隔符翻转和各自规范化输出，不证明三种 family 的语义等价，也不扩大真实输入代表性。
- 所有实现均为纯字符串处理，没有解析符号链接、重解析点、挂载点、权限、短文件名、保留名称、末尾点/空格、NUL、device path、ADS 或真实目录身份。

## 未验证假设与未决项

- **H01：** 假设 `PurePosixPath`/`PureWindowsPath` 的字段对照足以暴露本任务最小词法差异；它们是否适合长期解析责任、跨 Python 版本兼容或真实调用方输入尚未验证。
- **H02：** 假设以 `/` 为独立规范化器的统一输出有助于隔离混合斜杠实验；它与真实 POSIX 反斜杠文件名、Windows 输入接受策略、跨平台碰撞及长期 canonical 契约的关系尚未验证。
- **H03：** “先规范化根和候选，再复用 POSIX 根边界”的组合只是候选实验。该顺序是否适合 Windows/UNC、是否改变调用方预期、原始诊断位置如何映射及越界后重入策略均未批准。
- **H04：** 假设 Pair 的单次严格 UTF-8 percent decode、mixed-separator 检查、NFC 和分隔符统一可作为独立横切层；它与独立规范化器及仓库边界的组合顺序、适用范围和冲突处理尚未验证。
- **H05：** 假设当前样本能暴露 separator、drive/root、UNC、根边界、大小写、percent 和 Unicode 层差异；样本代表性、故障发现能力和生产默认策略均未验证。
- **U01 仍未解决：** 单路径混合分隔符应由独立词法层归一化，还是由 Pair 或其他调用层以 `mixed_separator` 拒绝，责任归属和组合方式没有因本矩阵而确定。
- 大小写是否进入跨平台 canonical 等价关系仍未决定；`PureWindowsPath` 的词法折叠不能替代真实文件系统配置证据。
- 本文没有形成或暗示任何已批准的 Specry 长期架构。

## 本地重放

从仓库根目录运行以下命令。它只导入本地原型、命名夹具和 Python 标准库，输出用于核对“实现观察”列；候选扩展没有被该命令宣称为已批准或已集成行为。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

spike = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike / "src"))
from topic_01_pairwise_boundaries import compare_path_pair
from topic_04_repository_boundary import classify_mixed_separator_repository_path
from 混合斜杠规范化 import normalize_mixed_separators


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


valid = load("混合斜杠规范化-valid.json")
for case in valid["cases"]:
    assert normalize_mixed_separators(case["path"]) == case["expected_normalized"]
by_id = {case["id"]: case for case in valid["cases"]}

boundary = load("topic-04-repository-boundary.json")
boundary_results = {}
for case in boundary["cases"]:
    actual = classify_mixed_separator_repository_path(
        boundary["repository_root"], case["candidate"]
    )
    assert actual == case["expected"]
    boundary_results[case["id"]] = actual

pairs = load("topic-04-pairwise-boundaries.json")
pair_results = {}
for pair in pairs["pairs"]:
    actual = compare_path_pair(pair["left"], pair["right"])
    assert actual == pair["expected"]
    pair_results[pair["id"]] = actual

mutations = load("mutations/topic-04.json")
assert len(mutations["cases"]) == 18
for case in mutations["cases"]:
    assert normalize_mixed_separators(case["path"]) == case["expected_normalized"]

mixed = by_id["mixed-relative"]["path"]
drive = by_id["windows-drive-mixed"]["path"]
unc = by_id["unc-mixed"]["path"]
uniform_left = pairs["pairs"][6]["left"]
uniform_right = pairs["pairs"][6]["right"]
case_upper = r"synthetic\work\repo\Docs\Guide.md"
case_lower = r"synthetic\work\repo\docs\guide.md"
raw_allow = boundary["cases"][1]["candidate"]
root = boundary["repository_root"]
try:
    PurePosixPath(raw_allow).relative_to(root)
    raw_posix_boundary = "RELATIVE"
except ValueError:
    raw_posix_boundary = "ValueError"

observations = {
    "mixed_relative": {
        "input": mixed,
        "normalize": normalize_mixed_separators(mixed),
        "posix": view(PurePosixPath, mixed),
        "windows": view(PureWindowsPath, mixed),
    },
    "uniform_separator_pair": {
        "left": uniform_left,
        "right": uniform_right,
        "pure_posix_equal": PurePosixPath(uniform_left) == PurePosixPath(uniform_right),
        "pure_windows_equal": PureWindowsPath(uniform_left) == PureWindowsPath(uniform_right),
        "normalized_left": normalize_mixed_separators(uniform_left),
        "normalized_right": normalize_mixed_separators(uniform_right),
        "pair": pair_results["mixed-uniform-separator-equivalent"],
    },
    "windows_drive_mixed": {
        "input": drive,
        "normalize": normalize_mixed_separators(drive),
        "raw_posix": view(PurePosixPath, drive),
        "raw_windows": view(PureWindowsPath, drive),
        "normalized_posix": view(PurePosixPath, normalize_mixed_separators(drive)),
        "normalized_windows": view(PureWindowsPath, normalize_mixed_separators(drive)),
    },
    "unc_mixed": {
        "input": unc,
        "normalize": normalize_mixed_separators(unc),
        "raw_posix": view(PurePosixPath, unc),
        "raw_windows": view(PureWindowsPath, unc),
        "normalized_posix": view(PurePosixPath, normalize_mixed_separators(unc)),
        "normalized_windows": view(PureWindowsPath, normalize_mixed_separators(unc)),
    },
    "mutation_families": {
        family: [
            {
                "id": case["id"],
                "path": case["path"],
                "expected_normalized": case["expected_normalized"],
                "actual_normalized": normalize_mixed_separators(case["path"]),
            }
            for case in mutations["cases"]
            if case["family"] == family and case["source_case_id"] == "mixed-relative"
        ]
        for family in ("posix", "windows", "unc")
    },
    "repository_boundary": {
        "selected_fixture_results": {
            key: boundary_results[key]
            for key in (
                "allow-dot-segments-staying-inside",
                "reject-parent-escape-before-apparent-reentry",
                "reject-similar-prefix-sibling",
            )
        },
        "raw_posix_allow_candidate_relative_to": raw_posix_boundary,
        "raw_windows_allow_candidate": view(PureWindowsPath, raw_allow),
        "raw_windows_allow_relative_parts": list(
            PureWindowsPath(raw_allow).relative_to(PureWindowsPath(root)).parts
        ),
    },
    "case": {
        "upper": case_upper,
        "lower": case_lower,
        "pure_posix_equal": PurePosixPath(case_upper) == PurePosixPath(case_lower),
        "pure_windows_equal": PureWindowsPath(case_upper) == PureWindowsPath(case_lower),
        "normalized_upper": normalize_mixed_separators(case_upper),
        "normalized_lower": normalize_mixed_separators(case_lower),
        "pair": compare_path_pair(case_upper, case_lower),
    },
    "cross_layer": {
        key: pair_results[key]
        for key in (
            "mixed-within-one-path-rejected",
            "mixed-percent-utf8-equivalent",
            "mixed-percent-encoded-separator-rejected",
            "mixed-unicode-nfc-nfd-equivalent",
            "mixed-unicode-compatibility-mismatch-rejected",
        )
    },
    "cross_layer_normalizer": {
        "mixed_within_one_path": normalize_mixed_separators(pairs["pairs"][7]["left"]),
        "percent_utf8_left": normalize_mixed_separators(pairs["pairs"][0]["left"]),
        "encoded_separator_left": normalize_mixed_separators(pairs["pairs"][3]["left"]),
        "unicode_nfd_right": normalize_mixed_separators(pairs["pairs"][4]["right"]),
        "compatibility_left": normalize_mixed_separators(pairs["pairs"][5]["left"]),
        "compatibility_right": normalize_mixed_separators(pairs["pairs"][5]["right"]),
    },
    "pure_path_canonicalization_absent": {
        "percent_posix_equal": PurePosixPath(pairs["pairs"][0]["left"]) == PurePosixPath(pairs["pairs"][0]["right"]),
        "percent_windows_equal": PureWindowsPath(pairs["pairs"][0]["left"]) == PureWindowsPath(pairs["pairs"][0]["right"]),
        "unicode_posix_equal": PurePosixPath(pairs["pairs"][4]["left"]) == PurePosixPath(pairs["pairs"][4]["right"]),
        "unicode_windows_equal": PureWindowsPath(pairs["pairs"][4]["left"]) == PureWindowsPath(pairs["pairs"][4]["right"]),
    },
}
print(json.dumps(observations, ensure_ascii=False, indent=2))
PY
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```
