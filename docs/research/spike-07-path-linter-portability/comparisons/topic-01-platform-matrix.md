# Topic 01：POSIX/Windows 语义对比矩阵

本文只记录 Spike-07 任务 1.14 的可替换 Phase-0 比较。矩阵区分既有夹具预期、为暴露差异而写明的候选预期和本地实现观察；它们都不是已批准的 Specry 架构、生产 API、仓库安全策略或真实 Windows 文件系统合规结论。

## 范围、术语与来源

- **POSIX 原型**：`normalize_posix_dot_segments`、`diagnose_posix_path` 和 `classify_repository_path`。其输入契约与边界策略仅来自本 Spike。
- **Windows 纯路径观察**：本地 Python 标准库 `PureWindowsPath` 的词法解析和比较。当前没有对应的 Windows 归一化器或仓库边界入口；纯路径对象不访问 Windows 文件系统。
- **Pair 原型**：`compare_path_pair` 的 percent-decoding、NFC 和分隔符候选规则。它是独立的成对比较实验，不代表任一操作系统的原生等价关系。
- 下表的“预期”若标为**夹具契约**，可由命名夹具和现有测试直接复核；若标为**候选预期**，只用于说明后续实验需要区分的语义，不表示已经实现或批准。
- 所有输入都是本地合成字符串。本次运行环境为 Linux；没有访问这些字符串对应的真实文件，也没有调用外部模型、付费 API 或公网服务。

以下来源代号只在本文内使用，矩阵每一行都给出对应来源：

| 代号 | 本地来源及其证据范围 |
| --- | --- |
| S1 | `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json:5-34` 与 `spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py`：六条 POSIX 精确归一化预期及测试。 |
| S2 | `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22,34-78`：只按 `/` 分段，并独立诊断绝对 POSIX 路径和反斜杠。 |
| S3 | `spikes/spike-07-path-linter-portability/src/topic_01_mutations.py:12-16,43-67`、`spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json:56-149`：Windows/UNC 词法模板及固定输入；生成器不执行归一化。 |
| S4 | `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-19,54-67,84-108`、`spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json:5-124`：Pair 的精确预期和实现。 |
| S5 | `spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31`、`spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json`：仅使用 `PurePosixPath` 的严格 POSIX 根边界实验。 |
| S6 | 本文“本地重放”中的内联 Python 探测：本次 `PurePosixPath`/`PureWindowsPath` 观察及现有函数的实际返回值；没有新增持久化原型。 |

## POSIX/Windows 差异矩阵

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| `/` 与 `\` 的分段地位 | POSIX 对：`docs/guide.md`、`docs\guide.md`；Windows 对使用相同两个字符串 | **纯路径候选预期**：`PurePosixPath` 不把反斜杠当分隔符，两者不等；`PureWindowsPath` 把两者解析为相同段序列。既有 POSIX 输入契约另行要求对反斜杠给出 `backslash_not_allowed`；Pair 夹具契约则要求统一分隔符后等价。 | 两个 `PurePosixPath` 比较为 `False`，两个 `PureWindowsPath` 比较为 `True`。`diagnose_posix_path("docs/guide.md")` 返回 `[]`，对 `docs\guide.md` 在 `offset = 4` 返回一条 `backslash_not_allowed`。`compare_path_pair("docs\\guide.md", "docs/guide.md")` 返回 `equivalent / canonical_match`，两侧 canonical 均为 `docs/guide.md`。因此 POSIX 诊断、纯 POSIX 解析和 Pair 是三个不同契约，不能互相冒充实测 OS 行为。 | S2、S4、S6 |
| drive、root 与“绝对”不是同一维度 | `/repo/docs`；`C:\repo\docs`；`C:repo\docs`；`\repo\docs` | **候选解析预期**：后续 Windows 实验至少需区分 drive-absolute、drive-relative 和“有 root 但无 drive”；不能只检查字符串是否以 `/` 开头。本任务不规定这些输入应 allow 还是 reject。 | 纯路径观察依次为：POSIX 输入 `drive=""`、`root="/"`、`is_absolute=True`；`C:\repo\docs` 为 `drive="C:"`、`root="\\"`、`anchor="C:\\"`、`is_absolute=True`；`C:repo\docs` 为 `drive="C:"`、`root=""`、`is_absolute=False`；`\repo\docs` 为 `drive=""`、`root="\\"`、`is_absolute=False`。现有 POSIX 诊断没有 drive 字段，不能提供这些区分。 | S2、S3、S6 |
| UNC server/share 是 anchor，不是普通可抵消段 | `\\server\share\repo\docs` | **候选解析预期**：保留 `\\server\share\` 为 anchor，把 `repo`、`docs` 作为后续段；不得让 dot-segment 算法把 server/share 当普通段弹出。本任务不给出 UNC 仓库边界的 allow/reject 契约。 | `PureWindowsPath` 实际给出 `drive="\\\\server\\share"`、`root="\\"`、`anchor="\\\\server\\share\\"`、`parts=("\\\\server\\share\\", "repo", "docs")`、`is_absolute=True`。现有 mutation 只把同一 UNC 前缀作为不透明模板添加，没有 UNC 归一化或安全结论。 | S3、S6 |
| `.`/`..` 的处理不能靠更换路径类自动完成 | POSIX：`capabilities/en/../ja/認証`；Windows：`C:\repo\capabilities\en\..\ja\認証` | POSIX **夹具契约**：精确输出 `capabilities/ja/認証`。Windows **候选预期**：只有另行采用同构段规则时，才应在保留 `C:\repo\` 的同时得到 `C:\repo\capabilities\ja\認証`；该 Windows 输出尚未实现或批准。 | POSIX 原型精确返回 `capabilities/ja/認証`。`PureWindowsPath` 对 Windows 输入仍保留 `parts` 中的 `..`；把原始 Windows 字符串直接传给 POSIX 归一化器则原样返回，因为它只按 `/` 分段。现有 Windows corpus 只证明字符串可重复生成，不证明上述候选输出。 | S1、S2、S3、S6 |
| 父目录穿越必须先确定平台 anchor 和相对输入 | POSIX 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo/docs/../../outside.md`；Windows 对照根 `C:\repo`，候选 `C:\repo\capabilities\..\..\outside` | POSIX **夹具契约**：`reject / parent_directory_escape`，`normalized_relative="../outside.md"`。Windows **候选预期**：若后续明确采用任务 1.12 的同构严格策略，则应在 drive-aware 相对化及归一化后拒绝未匹配前导 `..`；不能抵消 `C:\` 或把当前 POSIX 结果当作 Windows 结果。 | POSIX 入口实际返回上述精确拒绝字典。`PureWindowsPath` 对 Windows 对照输入仍保留 `..`，且没有 allow/reject 结果；当前 `classify_repository_path` 固定使用 `PurePosixPath`，所以没有产生 Windows 边界裁决。 | S2、S5、S6 |
| 相似字符串前缀不等于路径段包含 | POSIX：`/synthetic/work/repo-other/secret.md` 相对根 `/synthetic/work/repo`；Windows：`C:\repo-other\secret.md` 相对根 `C:\repo` | POSIX **夹具契约**：`reject / outside_repository_root`，`normalized_relative=null`。Windows **候选预期**：使用完整段比较时 `relative_to` 应失败；这不是字符串 `startswith` 检查。 | 现有 POSIX 测试精确得到上述拒绝。本次 `PureWindowsPath(r"C:\repo-other\secret.md").relative_to(r"C:\repo")` 实际抛出 `ValueError`，探测记录为 `REJECT: different complete segment`。两者都未访问文件系统，也未验证符号链接身份。 | S5、S6 |
| 大小写折叠在纯路径比较与 Pair 中不一致 | POSIX：`Docs/Guide.md` 对 `docs/guide.md`；Windows：`Docs\Guide.md` 对 `docs\guide.md` | **纯路径候选预期**：`PurePosixPath` 区分大小写，`PureWindowsPath` 的词法相等性折叠大小写。Pair 的现有规则不做大小写折叠，因此即使 Windows 纯路径相等，Pair 仍应报告 canonical mismatch。真实文件系统是否区分大小写不在预期内。 | 实际比较分别为 `False` 和 `True`。`compare_path_pair` 对 Windows 输入对返回 `reject / canonical_mismatch`，canonical 分别为 `Docs/Guide.md` 与 `docs/guide.md`。这暴露了候选层之间的差异，不构成真实 Windows 文件身份结论。 | S4、S6 |

## 横切规则：不要误记为平台差异

以下差异位于“纯路径/原 POSIX 原型”与 Pair 候选规范化层之间，而不是本次已证明的 POSIX/Windows 操作系统差异。

| 规则 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| Unicode NFC/NFD | NFC `docs/café.txt` 对 NFD `docs/café.txt` | Pair **夹具契约**：NFC 后得到 `equivalent / canonical_match`。纯路径相等性没有被本 Spike 赋予 NFC 规范化语义。 | `PurePosixPath` 与 `PureWindowsPath` 对各自 NFC/NFD 输入的相等性均为 `False`；Pair 返回 `equivalent`，两侧 canonical 均为 NFC `docs/café.txt`。这不能证明任一真实文件系统把两个名称视为同一文件。 | S4、S6 |
| percent-encoding | `docs/caf%C3%A9.txt` 对 `docs/café.txt` | Pair **夹具契约**：严格 UTF-8 解码后等价；原 POSIX 归一化器不定义 percent-decoding，应保留 `%` 字面量。 | Pair 实际返回 `equivalent / canonical_match`，canonical 为 `docs/café.txt`；POSIX 归一化器对编码输入原样返回 `docs/caf%C3%A9.txt`。Pair 另行拒绝编码 `/`、`\`、畸形 `%` 和无效 UTF-8，但不覆盖双重编码或所有 URI 规则。 | S2、S4、S6 |

## 实际运行观察

- 本文“本地重放”的内联探测从仓库根目录以退出码 `0` 完成，矩阵中的 pure-path 字段、诊断、归一化和 Pair 结果均取自该次输出。探测没有创建持久化原型或修改夹具。
- 从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 15 tests` 和 `OK`，列出的 15 项测试均为 `ok`。耗时只是本次环境观察，不是重放断言。
- 这 15 项既有测试验证 POSIX 归一化/诊断、mutation corpus、POSIX 根边界和 Pair 夹具；它们没有因为本文出现 Windows 纯路径观察就自动变成 Windows linter 或真实 Windows 文件系统测试。

## 限制

- 矩阵只覆盖所列合成字符串，不代表真实项目路径分布，也不证明完整 POSIX 标准、Windows API、UNC、URI 或文件系统语义符合性。
- `PureWindowsPath` 是纯词法工具。其大小写比较、drive/root 解析和 `..` 保留不等于在 Windows 上执行了解析、访问或授权；当前 Linux 环境不能验证 Windows 文件系统行为。
- 所有实现都是纯字符串处理，没有解析符号链接、重解析点、挂载点、权限、短文件名、真实目录身份或文件存在性。allow/equivalent 均不是安全授权。
- Windows drive-relative、有 root 无 drive、UNC 越界和 Windows 相似前缀目前只有解析观察或候选预期，没有统一 Windows linter 结果、稳定诊断码或持久化单元测试。
- 本比较未验证保留名称、末尾点/空格、NUL、DOS device path、ADS（alternate data streams）、重复或末尾分隔符、双重 percent-encoding、Unicode 大小写折叠及不同操作系统的规范化行为。

## 未验证假设与未决项

- **H01：** 假设用 `PurePosixPath`/`PureWindowsPath` 的字段对照足以暴露本任务最小词法差异；它们是否适合长期解析责任或跨 Python 版本兼容尚未验证。
- **H02：** Windows dot-segment 输出和父目录穿越拒绝采用“保留 anchor 的同构规则”只是候选预期；是否允许越界后重入、如何报告位置及由哪一层负责仍未决定。
- **H03：** 假设 Pair 的分隔符统一、NFC 和 percent-decoding 可作为独立横切实验层；它与 POSIX/Windows 调用方的组合顺序、适用范围和冲突处理尚未验证。
- **H04：** 大小写是否应进入跨平台 canonical 等价关系仍未决定。`PureWindowsPath` 的词法折叠不能替代真实文件系统配置证据。
- **H05：** 当前样本被认为足以暴露 separator、anchor、dot segment、根边界和 canonical 层的差异，但其代表性、故障发现能力和生产默认策略均未验证。
- 证据基线 U01 仍未解决：未匹配前导 `..` 的长期责任归属没有因本矩阵而确定，也没有形成 Specry 架构决定。

## 本地重放

从仓库根目录运行以下命令。它只导入本地原型和 Python 标准库，输出用于核对“实现观察”列；Windows 候选预期没有被该命令宣称为已实现。

```sh
python - <<'PY'
import json
from pathlib import PurePosixPath, PureWindowsPath
import sys

sys.path.insert(0, "spikes/spike-07-path-linter-portability/src")
from posix_dot_segment_归一化 import diagnose_posix_path, normalize_posix_dot_segments
from topic_01_pairwise_boundaries import compare_path_pair
from topic_01_repository_boundary import classify_repository_path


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


windows_dot = r"C:\repo\capabilities\en\..\ja\認証"
try:
    PureWindowsPath(r"C:\repo-other\secret.md").relative_to(r"C:\repo")
    windows_prefix = "ALLOW"
except ValueError:
    windows_prefix = "REJECT: different complete segment"

observations = {
    "separators": {
        "pure_posix_equal": PurePosixPath("docs/guide.md") == PurePosixPath(r"docs\guide.md"),
        "pure_windows_equal": PureWindowsPath("docs/guide.md") == PureWindowsPath(r"docs\guide.md"),
        "posix_diagnostics": diagnose_posix_path("docs/guide.md"),
        "windows_diagnostics_in_posix_contract": diagnose_posix_path(r"docs\guide.md"),
        "pair_comparison": compare_path_pair(r"docs\guide.md", "docs/guide.md"),
    },
    "anchors": {
        "posix_absolute": view(PurePosixPath, "/repo/docs"),
        "windows_drive_absolute": view(PureWindowsPath, r"C:\repo\docs"),
        "windows_drive_relative": view(PureWindowsPath, r"C:repo\docs"),
        "windows_rooted_without_drive": view(PureWindowsPath, r"\repo\docs"),
        "windows_unc": view(PureWindowsPath, r"\\server\share\repo\docs"),
    },
    "dot_segments": {
        "input": windows_dot,
        "pure_windows": view(PureWindowsPath, windows_dot),
        "posix_normalizer_on_raw_windows": normalize_posix_dot_segments(windows_dot),
        "posix_fixture_result": normalize_posix_dot_segments("capabilities/en/../ja/認証"),
    },
    "repository_boundary": {
        "posix_parent_escape": classify_repository_path(
            "/synthetic/work/repo", "/synthetic/work/repo/docs/../../outside.md"
        ),
        "pure_windows_parent": view(
            PureWindowsPath, r"C:\repo\capabilities\..\..\outside"
        ),
        "windows_similar_prefix": windows_prefix,
    },
    "case": {
        "posix_equal": PurePosixPath("Docs/Guide.md") == PurePosixPath("docs/guide.md"),
        "windows_equal": PureWindowsPath(r"Docs\Guide.md") == PureWindowsPath(r"docs\guide.md"),
        "pair_comparison": compare_path_pair(r"Docs\Guide.md", r"docs\guide.md"),
    },
    "unicode": {
        "posix_equal": PurePosixPath("docs/café.txt") == PurePosixPath("docs/cafe\u0301.txt"),
        "windows_equal": PureWindowsPath(r"docs\café.txt") == PureWindowsPath("docs\\cafe\u0301.txt"),
        "pair_comparison": compare_path_pair("docs/café.txt", "docs/cafe\u0301.txt"),
    },
    "percent_encoding": {
        "pair_comparison": compare_path_pair("docs/caf%C3%A9.txt", "docs/café.txt"),
        "posix_normalizer_preserves_literal": normalize_posix_dot_segments("docs/caf%C3%A9.txt"),
    },
}
print(json.dumps(observations, ensure_ascii=False, indent=2))
PY
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```
