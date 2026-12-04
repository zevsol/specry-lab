# Topic 02：POSIX/Windows drive 与根目录语义对比矩阵

本文只记录 Spike-07 任务 2.14 的可替换 Phase-0 比较。矩阵区分夹具预期、为暴露差异而写明的候选预期和本地实现观察；它们都不是已批准的 Specry 架构、生产 API、仓库安全策略、完整 POSIX/Windows 标准结论或真实文件系统合规结论。

## 范围、预期层级与来源

- **POSIX 侧**：使用 `PurePosixPath` 的纯词法字段、既有 `diagnose_posix_path` 和 `classify_repository_path`。POSIX 诊断函数与纯路径对象、归一化函数是不同入口，不能把一个入口的结果冒充另一个入口的行为。
- **Windows 侧**：使用 `classify_windows_drive_path` 的六字段分类、`classify_windows_repository_path` 的边界实验，以及 `PureWindowsPath` 的纯词法字段和相等性。分类结果本身不是 linter 允许或仓库边界通过。
- **Pair 层**：`compare_path_pair` 的 percent-decoding、NFC 和分隔符规则是独立候选规范化层，不代表任一操作系统的原生文件身份或等价关系。
- 下表的“预期”若标为**夹具契约**，可由命名夹具和现有测试逐字段复核；若标为**纯路径候选预期**或**候选扩展**，只用于界定本次比较，不表示该规则已获产品批准。实际返回值只放在“实现观察”列。
- 所有输入都是本地合成字符串。本次运行环境为 Linux；没有访问这些字符串对应的真实文件，也没有调用外部模型、付费 API 或公网服务。

以下来源代号只在本文内使用，矩阵每一行都给出对应来源：

| 代号 | 本地来源及其证据范围 |
| --- | --- |
| S1 | `docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md:20-61` 与 `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json:4-89`：四类 Windows drive/root 输入、七条六字段预期和 U01 之前的候选边界。 |
| S2 | `spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py:15-45` 与 `spikes/spike-07-path-linter-portability/tests/test_windows_drive_与根目录语义.py:23-43`：drive/root 分类实现、七条夹具的精确断言、字符串拼接和确定性检查。 |
| S3 | `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22,34-78`：只按 `/` 分段的归一化器，以及独立诊断绝对 POSIX 路径和反斜杠的入口。 |
| S4 | `spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_02_repository_boundary.py:6-31` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_02_repository_boundary.py:19-41`：七条 Windows 根边界预期、`PureWindowsPath.relative_to` 与严格前导 `..` 策略。 |
| S5 | `spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_01_repository_boundary.py:19-39`：对应的七条 POSIX 根边界预期和实现。 |
| S6 | `spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json:5-125`、`spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-19,54-67,84-108` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_02_pairwise_boundaries.py:16-71`：Windows drive 成对输入、canonical 预期和独立比较器。 |
| S7 | 本文“本地重放”中的内联 Python 探测：本次 `PurePosixPath`/`PureWindowsPath` 字段、分类、边界及 Pair 的实际返回值；没有新增持久化原型或修改夹具。 |

## POSIX/Windows 差异矩阵

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 绝对路径的 anchor 组成不同 | POSIX：`/repo/docs`；Windows：`C:\repo\docs` | **纯路径候选预期**：POSIX 输入无 drive，root 为 `/`，且为绝对路径。Windows **夹具契约**：`drive="C:"`、`root="\"`、`anchor="C:\"`、`kind="drive-absolute"`、`remainder="repo\docs"`、`is_absolute=True`。 | `PurePosixPath` 实际给出 `drive=""`、`root="/"`、`anchor="/"`、`parts=("/", "repo", "docs")`、`is_absolute=True`。Windows 分类逐字段等于上述夹具；`PureWindowsPath` 另给出 `parts=("C:\\", "repo", "docs")`。两者都只是词法结构，不证明目标存在或可访问。 | S1、S2、S7 |
| drive 不蕴含 root；drive-relative 不是普通相对路径 | Windows：`C:repo\docs`；把同一字符串交给 POSIX 纯路径与诊断入口 | Windows **夹具契约**：`drive="C:"`、`root=""`、`anchor="C:"`、`kind="drive-relative"`、`remainder="repo\docs"`、`is_absolute=False`。POSIX **候选对照预期**：不识别 drive，把反斜杠留在普通字符中；独立诊断应指出反斜杠，而不是给出 Windows drive 分类。 | Windows 分类逐字段等于夹具；`PureWindowsPath` 给出 `parts=("C:", "repo", "docs")` 且非绝对。`PurePosixPath` 对同一原始字符串给出空 drive/root、单一 part `C:repo\docs` 和非绝对；`diagnose_posix_path` 在 `offset=6` 返回一条 `backslash_not_allowed`。POSIX 的“非绝对”不表示它已理解或接受 drive-relative 语义。 | S1、S2、S3、S7 |
| root 不蕴含 drive；有 root 的 Windows 输入也不必然绝对 | Windows：`\repo\docs`；POSIX 对照：`/repo/docs` | Windows **夹具契约**：`drive=""`、`root="\"`、`anchor="\"`、`kind="rooted-without-drive"`、`remainder="repo\docs"`、`is_absolute=False`。POSIX **纯路径候选预期**：`/repo/docs` 的 root 为 `/` 且为绝对路径。本任务不推断 Windows 输入属于哪个当前 drive。 | Windows 分类逐字段等于夹具；`PureWindowsPath` 给出 `anchor="\"`、`parts=("\\", "repo", "docs")`、`is_absolute=False`。POSIX 对照得到 `drive=""`、`root="/"`、`is_absolute=True`。没有把 Windows 输入静默补成 `C:\repo\docs`，也没有产生仓库边界决定。 | S1、S2、S7 |
| 分隔符是否参与词法等价，取决于路径模型 | `repo/docs` 对 `repo\docs` | **纯路径候选预期**：`PurePosixPath` 不把反斜杠当分隔符，两者不等；`PureWindowsPath` 把两种分隔符解析为相同段序列。Windows **夹具契约**另将 `repo\docs` 分类为 `relative`，remainder 原样保留；既有 POSIX 输入契约则诊断反斜杠。 | 两个 `PurePosixPath` 比较为 `False`，两个 `PureWindowsPath` 比较为 `True`。Windows 分类实际为 `drive=root=anchor=""`、`kind="relative"`、`remainder="repo\docs"`、`is_absolute=False`；POSIX 诊断在 `offset=4` 返回 `backslash_not_allowed`。这三个结果属于不同契约，不能合并成“所有层都统一分隔符”。 | S1、S2、S3、S7 |
| 空 remainder 不会抹平 drive/root 差异 | Windows：`C:\`、`C:`、`\`；POSIX 对照：`/` | Windows **夹具契约**：依次为 `drive-absolute / is_absolute=True`、`drive-relative / False`、`rooted-without-drive / False`，三者 remainder 均为 `""`，anchor 分别为 `C:\`、`C:`、`\`。POSIX **纯路径候选预期**：`/` 是 root 且为绝对路径。 | 三个 Windows 分类均逐字段等于夹具；`PureWindowsPath` 的 parts 分别只有 `C:\`、`C:`、`\`，绝对性同上。`PurePosixPath("/")` 实际为 `drive=""`、`root=anchor="/"`、`parts=("/",)`、`is_absolute=True`。空 remainder 不是空输入，也不是统一 anchor。 | S1、S2、S7 |
| dot-segment 归一化需要先相对化，再恢复各实验的输出分隔符 | POSIX 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo/docs/./draft/../guide.md`；Windows 根 `C:\synthetic\work\repo`，候选 `C:\synthetic\work\repo\docs\.\draft\..\guide.md` | 两侧**夹具契约**均为 `allow / within_repository_root`；POSIX 的 `normalized_relative="docs/guide.md"`，Windows 为 `normalized_relative="docs\guide.md"`。该相同判定来自两套实验显式复用同一候选段规则，不是纯路径类自动消解 `..`。 | 两个入口均逐字段返回夹具结果。Windows 实现先以 `PureWindowsPath.relative_to` 取得根内相对输入，再调用 POSIX 归一化器并把 `/` 恢复为 `\`；POSIX 实现使用 `PurePosixPath` 并保留 `/`。本行不证明其他 Windows 语法也可安全套用该组合。 | S3、S4、S5、S7 |
| 未匹配前导 `..` 与“越界后看似重入”由候选严格策略拒绝 | POSIX：`/synthetic/work/repo/docs/../../outside.md` 与 `/synthetic/work/repo/../repo/docs.md`；Windows：`C:\synthetic\work\repo\docs\..\..\outside.md` 与 `C:\synthetic\work\repo\..\repo\docs.md`；根分别同上 | 两侧**夹具契约**均为 `reject / parent_directory_escape`。第一对的 normalized relative 分别为 `../outside.md`、`..\outside.md`；第二对分别为 `../repo/docs.md`、`..\repo\docs.md`。不以最终字符串看似回到根内为由放行。 | 四次调用均逐字段等于夹具。这里观察到的是本 Spike 的严格穿越历史策略，不是 `PurePosixPath` 或 `PureWindowsPath` 自己给出的安全裁决，也不是真实文件系统穿越测试。 | S4、S5、S7 |
| 相似字符串前缀不等于完整路径段包含 | POSIX 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo-other/secret.md`；Windows 根 `C:\synthetic\work\repo`，候选 `C:\synthetic\work\repo-other\secret.md` | 两侧**夹具契约**均为 `reject / outside_repository_root`、`normalized_relative=null`；候选虽以根字符串开头，却位于兄弟目录。 | 两个入口均逐字段返回上述拒绝。实现分别依靠 `PurePosixPath.relative_to` 和 `PureWindowsPath.relative_to` 的完整段关系，而非字符串 `startswith`；没有解析符号链接、重解析点或真实目录身份。 | S4、S5、S7 |
| 纯路径大小写比较与分类器的原样保留不是同一层 | POSIX：`/Repo/Docs` 对 `/repo/docs`；Windows：`C:\Repo\Docs` 对 `c:\repo\docs`；分类输入 `C:\` 与 `c:\` | **纯路径候选预期**：`PurePosixPath` 区分大小写，`PureWindowsPath` 的词法相等性折叠大小写。基线的**候选扩展**：分类器保留输入 drive 字母，不执行大小写折叠；这两条 `C:\`/`c:\` 分类不是既有七条夹具中的独立命名案例。 | 纯路径比较实际分别为 `False` 和 `True`。分类器对 `C:\` 返回 `drive="C:"、anchor="C:\"`，对 `c:\` 返回 `drive="c:"、anchor="c:\"`，其余分类字段相同。没有据此推断真实 Windows 文件系统是否区分大小写，也没有把分类器结果称为 canonical 等价。 | S1、S2、S7 |

矩阵中两侧相同的 allow/reject 只说明这些命名合成案例在当前候选实现中的结果相同，不表示 POSIX 与 Windows 的 anchor、分隔符、大小写或文件身份语义因此相同。

## 横切规范化层：不要误记为操作系统差异

下表比较任务 2.13 的 Pair 层与纯路径观察。它们用于暴露“调用方候选规范化”和“纯路径对象原生比较”的差别，不是额外的 Windows 文件系统证据。

| 规则 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 统一分隔符的 Pair canonical | 左 `C:\synthetic\work\repo\docs\guide.md`；右 `C:/synthetic/work/repo/docs/guide.md` | Pair **夹具契约**：`equivalent / canonical_match`，两侧 canonical 均为 `C:/synthetic/work/repo/docs/guide.md`。 | Pair 逐字段返回夹具结果。该结果来自 Pair 主动替换分隔符；不能据此宣称 POSIX 诊断入口接受反斜杠，或任一真实文件系统已确认文件身份。 | S3、S6、S7 |
| Unicode NFC/NFD | NFC `C:\synthetic\work\repo\docs\café.txt` 对 NFD `C:\synthetic\work\repo\docs\café.txt`；另比较无 drive 的 `docs/café.txt`、`docs/café.txt` 及对应反斜杠形式 | Pair **夹具契约**：NFC 后 `equivalent / canonical_match`，canonical 为 `C:/synthetic/work/repo/docs/café.txt`。纯路径对象没有被本 Spike 赋予 NFC 规范化语义。 | Pair 逐字段返回夹具结果；`PurePosixPath` 与 `PureWindowsPath` 对各自 NFC/NFD 输入的相等性实际均为 `False`。Pair 等价不能证明真实文件系统把两个名称视为同一文件。 | S6、S7 |
| percent-encoding | 左 `C:\synthetic\work\repo\docs\caf%C3%A9.txt`；右 `C:\synthetic\work\repo\docs\café.txt` | Pair **夹具契约**：严格 UTF-8 解码后 `equivalent / canonical_match`，canonical 为 `C:/synthetic/work/repo/docs/café.txt`。纯路径比较不做该解码。 | Pair 逐字段返回夹具结果；两个对应 `PureWindowsPath` 的直接比较实际为 `False`。现有 Pair 另行拒绝编码分隔符、畸形 `%` 和无效 UTF-8，但本行没有覆盖双重编码或完整 URI 规则。 | S6、S7 |

## 实际运行观察

- 本文“本地重放”的内联探测从仓库根目录以退出码 `0` 完成。它逐字段断言七条 Windows 分类、七条 POSIX 根边界、七条 Windows 根边界和三组 Pair 等价结果均等于各自夹具；矩阵中的其余纯路径字段、布尔比较和诊断也取自该次输出。
- 从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 39 tests in 0.489s` 和 `OK`，列出的 39 项测试均为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 本任务只新增本文，没有新增或修改原型、夹具和测试。上述 39 项既有测试不会因本文列出纯路径对照就自动变成真实 Windows 文件系统测试，也不验证本文所有候选扩展已成为产品契约。

## 限制

- 矩阵只覆盖所列合成字符串，不代表真实项目路径分布，也不证明完整 POSIX 标准、Windows API、UNC、URI 或文件系统语义符合性。
- `PureWindowsPath` 和 `PurePosixPath` 是纯词法工具。其字段、大小写比较和 `relative_to` 结果不等于在相应操作系统上执行了路径解析、文件访问或授权；当前 Linux 环境不能验证 Windows 实机行为。
- 六字段 Windows 分类只分类，不返回 allow/reject。仓库边界实验只验证七条同一 `C:` drive 的 drive-absolute 输入；drive-relative、有 root 无 drive、drive 不匹配和普通相对输入没有统一边界裁决。
- 两侧根边界案例的相同判定来自当前实验显式采用相似策略，不能推广为所有路径语法的算法等价。`allow` 不是文件访问授权，`equivalent` 也不是真实文件身份。
- Pair 是独立候选层，尚未与 Windows 分类器、诊断函数或仓库边界入口组合；调用顺序、冲突处理和异常输入在完整调用链中的行为未验证。
- 所有实现均为纯字符串处理，没有解析符号链接、重解析点、挂载点、权限、短文件名或真实目录身份。当前任务没有验证保留名称、末尾点/空格、NUL、device path、ADS、重复或末尾分隔符、双重 percent-encoding 及操作系统特定 Unicode 行为。
- 任务 2.11 生成的 POSIX、Windows 和 UNC mutation 只是可复现字符串模板；这些变体没有被本矩阵当作跨平台语义等价或 UNC 边界证据。

## 未验证假设与未决项

- **H01：** 假设 `PurePosixPath`/`PureWindowsPath` 的字段对照足以暴露本任务最小词法差异；它们是否适合长期解析责任、跨 Python 版本兼容或真实调用方输入尚未验证。
- **H02：** 假设分别保留 drive 字母、使用纯路径大小写比较、再由独立 canonical 层决定是否折叠，有助于隔离责任；大小写是否应进入跨平台 canonical 等价关系仍未决定，真实文件系统配置证据也未取得。
- **H03：** 根内相对化、dot-segment 归一化、输出分隔符恢复和严格穿越历史检查的当前组合只是候选实验。是否允许越界后重入、如何报告位置及各阶段责任归属均未批准。
- **H04：** 假设 Pair 的单次严格 UTF-8 percent decode、NFC 和分隔符规则可作为独立横切层；它与其他阶段的组合顺序、适用范围及冲突处理尚未验证。
- **H05：** 当前样本被认为足以暴露 separator、drive/root、空 remainder、根边界、大小写和 canonical 层的差异，但其代表性、故障发现能力和生产默认策略均未验证。
- **U01 仍未解决：** 缺少完整自有 anchor 的 Windows 输入应直接拒绝，还是结合显式 repository root、drive 或其他上下文处理，没有因本矩阵而确定；相应诊断码、位置和责任归属也仍未定义。
- 本文没有形成或暗示任何已批准的 Specry 长期架构。

## 本地重放

从仓库根目录运行以下命令。它只导入本地原型、命名夹具和 Python 标准库，输出用于核对“实现观察”列；候选预期没有被该命令宣称为已批准或已集成行为。

```sh
python - <<'PY'
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

spike = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike / "src"))
from posix_dot_segment_归一化 import diagnose_posix_path
from topic_01_pairwise_boundaries import compare_path_pair
from topic_01_repository_boundary import classify_repository_path
from topic_02_repository_boundary import classify_windows_repository_path
from windows_drive_与根目录语义 import classify_windows_drive_path


def load(name):
    with (spike / "fixtures" / name).open(encoding="utf-8") as stream:
        return json.load(stream)


def view(path_type, raw):
    path = path_type(raw)
    return {
        "drive": path.drive,
        "root": path.root,
        "anchor": path.anchor,
        "parts": list(path.parts),
        "is_absolute": path.is_absolute(),
    }


windows_valid = load("windows-drive-与根目录语义-valid.json")
windows_classes = {}
for case in windows_valid["cases"]:
    actual = classify_windows_drive_path(case["path"])
    assert actual == case["expected"]
    windows_classes[case["id"]] = actual

windows_boundary_fixture = load("topic-02-repository-boundary.json")
windows_boundary = {}
for case in windows_boundary_fixture["cases"]:
    actual = classify_windows_repository_path(
        windows_boundary_fixture["repository_root"], case["candidate"]
    )
    assert actual == case["expected"]
    windows_boundary[case["id"]] = actual

posix_boundary_fixture = load("topic-01-repository-boundary.json")
posix_boundary = {}
for case in posix_boundary_fixture["cases"]:
    actual = classify_repository_path(
        posix_boundary_fixture["repository_root"], case["candidate"]
    )
    assert actual == case["expected"]
    posix_boundary[case["id"]] = actual

pair_fixture = load("topic-02-pairwise-boundaries.json")
selected_pair_ids = {
    "windows-percent-utf8-equivalent",
    "windows-unicode-nfc-nfd-equivalent",
    "windows-uniform-separator-equivalent",
}
pairs = {}
for pair in pair_fixture["pairs"]:
    if pair["id"] not in selected_pair_ids:
        continue
    actual = compare_path_pair(pair["left"], pair["right"])
    assert actual == pair["expected"]
    pairs[pair["id"]] = actual

observations = {
    "windows_classification": windows_classes,
    "pure_path_anchors": {
        "posix_absolute": view(PurePosixPath, "/repo/docs"),
        "windows_absolute": view(PureWindowsPath, r"C:\repo\docs"),
        "windows_drive_relative": view(PureWindowsPath, r"C:repo\docs"),
        "windows_rooted_without_drive": view(PureWindowsPath, r"\repo\docs"),
        "windows_drive_root": view(PureWindowsPath, "C:\\"),
        "windows_drive_only": view(PureWindowsPath, "C:"),
        "windows_root_only": view(PureWindowsPath, "\\"),
        "posix_root_only": view(PurePosixPath, "/"),
    },
    "same_windows_text_as_posix": {
        "drive_relative": view(PurePosixPath, r"C:repo\docs"),
        "rooted_without_drive": view(PurePosixPath, r"\repo\docs"),
        "diagnostics": diagnose_posix_path(r"C:repo\docs"),
    },
    "separator_comparison": {
        "pure_posix_equal": PurePosixPath("repo/docs") == PurePosixPath(r"repo\docs"),
        "pure_windows_equal": PureWindowsPath("repo/docs") == PureWindowsPath(r"repo\docs"),
        "windows_classifier": classify_windows_drive_path(r"repo\docs"),
        "posix_backslash_diagnostics": diagnose_posix_path(r"repo\docs"),
    },
    "repository_boundary": {
        "posix": posix_boundary,
        "windows": windows_boundary,
    },
    "case": {
        "pure_posix_equal": PurePosixPath("/Repo/Docs") == PurePosixPath("/repo/docs"),
        "pure_windows_equal": PureWindowsPath(r"C:\Repo\Docs") == PureWindowsPath(r"c:\repo\docs"),
        "uppercase_drive_classification": classify_windows_drive_path("C:\\"),
        "lowercase_drive_classification": classify_windows_drive_path("c:\\"),
    },
    "pair_boundary": pairs,
    "pure_path_canonicalization_absent": {
        "percent_windows_equal": PureWindowsPath(r"C:\synthetic\work\repo\docs\caf%C3%A9.txt") == PureWindowsPath(r"C:\synthetic\work\repo\docs\café.txt"),
        "unicode_posix_equal": PurePosixPath("docs/café.txt") == PurePosixPath("docs/cafe\u0301.txt"),
        "unicode_windows_equal": PureWindowsPath(r"docs\café.txt") == PureWindowsPath("docs\\cafe\u0301.txt"),
    },
}
print(json.dumps(observations, ensure_ascii=False, indent=2))
PY
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```
