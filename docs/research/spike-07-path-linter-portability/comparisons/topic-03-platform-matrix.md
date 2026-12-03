# Topic 03：POSIX/Windows UNC 语义对比矩阵

本文只记录 Spike-07 任务 3.14 的可替换 Phase-0 比较。矩阵区分既有夹具预期、为暴露差异而写明的候选预期和本地实现观察；它们都不是已批准的 Specry 架构、生产 API、仓库安全策略、完整 POSIX/Windows 标准结论、真实 Windows 文件系统行为或网络共享政策。

## 范围、预期层级与来源

- **POSIX 侧**：使用 `PurePosixPath` 的纯词法字段和 `classify_repository_path` 的 POSIX 根边界实验。`PurePosixPath` 对 `//` 或反斜杠的处理只是当前 Python 标准库观察，不被提升为所有 POSIX 实现的统一行为。
- **Windows/UNC 侧**：使用 `recognize_unc_path` 的六字段候选识别、`PureWindowsPath` 的纯词法字段和 `classify_unc_repository_path` 的 UNC 根边界实验。识别器的 `anchor` 不带末尾分隔符，`PureWindowsPath.anchor` 带末尾分隔符；二者不是同一个输出契约。
- **Pair 层**：`compare_path_pair` 的 percent-decoding、NFC 和分隔符规则是独立候选规范化层，不代表任一操作系统的原生文件身份或等价关系，也尚未与识别器或仓库边界入口集成。
- 下表的“预期”若标为**夹具契约**，可由命名夹具和现有测试逐字段复核；若标为**纯路径候选预期**或**候选扩展**，只用于界定本次比较，不表示该规则已获产品批准。实际返回值只放在“实现观察”列。
- 所有输入都是本地合成字符串。本次运行环境为 Linux；没有访问这些字符串对应的真实文件或网络共享，也没有调用外部模型、付费 API 或公网服务。

以下来源代号只在本文内使用，矩阵每一行都给出对应来源：

| 代号 | 本地来源及其证据范围 |
| --- | --- |
| S1 | `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json:5-52`、`spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py:15-27` 与 `spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py:21-34`：四条 UNC 六字段预期、识别实现和精确断言。 |
| S2 | `spikes/spike-07-path-linter-portability/src/topic_03_mutations.py:13-25,52-80`、`spikes/spike-07-path-linter-portability/fixtures/mutations/topic-03.json:7-102` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_03_mutations.py:33-124`：POSIX、drive Windows、UNC 三类前缀、UNC 前两段保护和固定种子字符串生成；没有 linter 裁决。 |
| S3 | `spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_03_repository_boundary.py:6-31` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_03_repository_boundary.py:20-48`：七条 UNC 根边界预期、`PureWindowsPath.relative_to` 与严格前导 `..` 策略。 |
| S4 | `spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json:1-69`、`spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py:6-31` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_01_repository_boundary.py:20-39`：对应的七条 POSIX 根边界预期和实现。 |
| S5 | `spikes/spike-07-path-linter-portability/fixtures/topic-03-pairwise-boundaries.json:5-124`、`spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-19,54-67,84-108` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_03_pairwise_boundaries.py:17-77`：八组 UNC Pair 的 canonical、拒绝、定位预期和独立比较器。 |
| S6 | 本文“本地重放”中的内联 Python 探测：本次 `PurePosixPath`/`PureWindowsPath` 字段、UNC 识别、边界及 Pair 的实际返回值；没有新增持久化原型或修改夹具。 |
| S7 | `docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md:19-41` 与 `docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别.md:63-77`：候选识别契约、未验证假设及 U01 anchor 责任未决项。 |

## POSIX/Windows 差异矩阵

| 语义差异 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| 反斜杠 UNC 在 POSIX 纯路径中不是 server/share anchor | `\\server\share\docs\guide.md`，分别交给 UNC 识别器、`PurePosixPath` 和 `PureWindowsPath` | UNC **夹具契约**：`server="server"`、`share="share"`、`anchor="\\server\share"`、`remainder="docs\guide.md"`、`kind="unc-path"`、`is_absolute=True`。**纯路径候选预期**：POSIX 不把反斜杠当分隔符；Windows 纯路径把 server/share 作为 drive/anchor 的一部分。 | UNC 识别逐字段等于夹具。`PurePosixPath` 实际给出 `drive=root=anchor=""`、唯一 part 为完整原始字符串、`is_absolute=False`；`PureWindowsPath` 给出 `drive="\\\\server\\share"`、`root="\\"`、`anchor="\\\\server\\share\\"`、`parts=("\\\\server\\share\\", "docs", "guide.md")`、`is_absolute=True`。三个结果属于不同契约。 | S1、S6 |
| POSIX 的 `//` root 与 Windows 的 UNC drive 不能混为一谈 | `//server/share/docs/guide.md`，分别交给 `PurePosixPath` 和 `PureWindowsPath` | **纯路径候选预期**：`PurePosixPath` 可保留恰好两个前导 `/` 为 root，但 server/share 仍是后续普通段；`PureWindowsPath` 把同一正斜杠输入识别为 UNC。 | `PurePosixPath` 实际给出 `drive=""`、`root=anchor="//"`、`parts=("//", "server", "share", "docs", "guide.md")`、`is_absolute=True`；`PureWindowsPath` 将其规范显示为 `\\server\share\docs\guide.md`，drive 为 `\\server\share`、root 为 `\`。该 POSIX 纯路径结果没有被解释为网络位置或 SMB 身份。 | S6 |
| UNC share 根的两种候选 anchor 字段有不同末尾分隔符约定 | UNC：`\\server\share`；POSIX 对照：`/server/share` | UNC **夹具契约**：`anchor="\\server\share"`、`remainder=""`、`kind="unc-share-root"`、`is_absolute=True`。**纯路径候选预期**：`PureWindowsPath.anchor` 包含 root 分隔符；POSIX 对照只有 root `/`，server/share 是普通段。 | UNC 识别逐字段等于夹具；`PureWindowsPath` 实际给出 `drive="\\\\server\\share"`、`root="\\"`、`anchor="\\\\server\\share\\"`、唯一 part 为 `\\server\share\`，且字符串视图带末尾反斜杠。`PurePosixPath("/server/share")` 对应根 `/` 和普通段 `server`、`share`。不能把一个模型的 `anchor` 字段直接替换到另一个模型。 | S1、S6 |
| mutation 的 POSIX、Windows、UNC family 是不同语法模板，不是等价路径 | 三类 base path：`/server/share/docs/guide.md`、`C:\server\share\docs\guide.md`、`\\server\share\docs\guide.md`；UNC mutation：`\\Server\共享\目录\..\café.txt` | **生成器契约**：三类 family 分别使用 `/`、`C:\`、`\\` 前缀；只有 UNC 将 server/share 两段设为不可插入 mutation 的前缀。**纯路径候选预期**：第一类无 drive 且 root 为 `/`，第二类 drive 为 `C:`，第三类 drive 为完整 server/share。生成任务不预期归一化、等价或 allow/reject。 | 固定种子夹具实际保存 12 个不同变体，生成器仅对 UNC 使用 `protected_count=2`；测试确认插入位置不进入 server/share。纯路径探测分别观察到 `/`、`C:\`、`\\server\share\` 三种 anchor。`PureWindowsPath` 对 UNC mutation 仍保留 `..` 段；没有由 corpus 产生任何跨 family 等价或安全结论。 | S2、S6 |
| 根内 dot-segment 归一化保留各自 anchor 与输出分隔符 | POSIX 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo/docs/./draft/../guide.md`；UNC 根 `\\server\share\synthetic\work\repo`，候选 `\\server\share\synthetic\work\repo\docs\.\draft\..\guide.md` | 两侧**夹具契约**均为 `allow / within_repository_root`；POSIX 的 `normalized_relative="docs/guide.md"`，UNC 为 `normalized_relative="docs\\guide.md"`。相同判定来自两套实验显式复用候选段规则，不是纯路径类自动给出安全裁决。 | 两个入口均逐字段返回夹具结果。UNC 实现先以 `PureWindowsPath.relative_to` 取得根内相对输入，再调用 POSIX 归一化器并恢复 `\`；POSIX 实现使用 `PurePosixPath` 并保留 `/`。本行不证明任意 UNC 形态都可套用该组合。 | S3、S4、S6 |
| 未匹配前导 `..` 与“越界后看似重入”由候选严格策略拒绝 | POSIX：根同上，候选 `/synthetic/work/repo/../repo/docs.md`；UNC：根同上，候选 `\\server\share\synthetic\work\repo\..\repo\docs.md` | 两侧**夹具契约**均为 `reject / parent_directory_escape`；normalized relative 分别为 `../repo/docs.md` 与 `..\repo\docs.md`。不得仅因最终字符串看似回到根内而放行。 | 两个入口均逐字段返回上述拒绝。这里观察到的是本 Spike 的严格穿越历史策略，不是 `PurePosixPath`、`PureWindowsPath` 或真实文件系统给出的授权结论，也没有抵消 UNC server/share anchor。 | S3、S4、S6 |
| 相似字符串前缀不等于完整路径段包含 | POSIX 根 `/synthetic/work/repo`，候选 `/synthetic/work/repo-other/secret.md`；UNC 根 `\\server\share\synthetic\work\repo`，候选 `\\server\share\synthetic\work\repo-other\secret.md` | 两侧**夹具契约**均为 `reject / outside_repository_root`、`normalized_relative=null`；候选虽以根字符串开头，却位于兄弟目录。 | 两个入口均逐字段返回上述拒绝。实现分别依靠 `PurePosixPath.relative_to` 和 `PureWindowsPath.relative_to` 的完整段关系，而非字符串 `startswith`；没有解析符号链接、重解析点或真实目录身份。 | S3、S4、S6 |
| UNC 根边界还需比较完整 server/share，而非只比较 remainder | 根 `\\server\share\synthetic\work\repo`；候选扩展输入 `\\server\other\synthetic\work\repo\docs.md` 与 `\\other\share\synthetic\work\repo\docs.md` | **候选扩展**：若仓库身份包含完整 UNC anchor，则不同 share 或 server 都应在相对化前失败并报告 `outside_repository_root`。这两条不是既有七条边界夹具中的命名案例，本任务不批准长期诊断或策略。 | 当前 `classify_unc_repository_path` 对两者均实际返回 `reject / outside_repository_root`、`normalized_relative=null`，因为 `PureWindowsPath.relative_to` 不接受不同 drive/anchor。该内联观察没有新增持久化测试，也不证明 device path、SMB 身份或所有 anchor 形式的行为。 | S3、S6 |
| UNC 大小写在识别、纯路径、Pair 和边界入口中并不一致 | `\\Server\Share\Docs` 对 `\\server\share\docs`；边界根 `\\server\share\synthetic\work\repo`，候选扩展 `\\SERVER\SHARE\synthetic\work\repo\docs.md` | **纯路径候选预期**：`PurePosixPath` 区分原始字符串大小写，`PureWindowsPath` 的词法相等性折叠大小写。识别器按既有契约逐字保留；Pair **候选扩展**不折叠大小写，应报告 canonical mismatch。边界大小写变体不是命名夹具案例，只用于观察当前 `relative_to` 组合。 | 纯路径比较实际分别为 `False` 和 `True`；识别器保留 `Server`、`Share`、`Docs`。Pair 实际返回 `reject / canonical_mismatch`，canonical 分别为 `//Server/Share/Docs` 与 `//server/share/docs`。边界入口对大小写变体 anchor 实际返回 `allow / within_repository_root`、`normalized_relative="docs.md"`。这些差异不构成真实 Windows 文件身份或生产大小写策略。 | S1、S3、S5、S6 |

矩阵中两侧相同的 allow/reject 只说明这些命名合成案例在当前候选实现中的结果相同，不表示 POSIX 与 Windows 的 anchor、分隔符、大小写、网络资源或文件身份语义因此相同。

## 横切规范化层：不要误记为操作系统差异

下表比较任务 3.13 的 Pair 层与纯路径/识别观察。它们用于暴露“调用方候选规范化”和“平台路径模型”的差别，不是额外的 Windows 文件系统或 SMB 证据。

| 规则 | 固定合成输入 | 预期 | 实现观察（本次实际结果） | 来源 |
| --- | --- | --- | --- | --- |
| percent UTF-8 解码后 canonical 匹配 | 左 `\\server\share\synthetic\work\repo\docs\caf%C3%A9.txt`；右 `\\server\share\synthetic\work\repo\docs\café.txt` | Pair **夹具契约**：`equivalent / canonical_match`，两侧 canonical 均为 `//server/share/synthetic/work/repo/docs/café.txt`。 | Pair 逐字段返回夹具结果。该结果来自 Pair 主动做一次严格 UTF-8 解码；UNC 识别器没有 percent-decoding，纯路径比较也未被赋予该规则。 | S1、S5、S6 |
| 畸形 percent-encoding 在 canonical 前拒绝并定位 | 左 `\\server\share\synthetic\work\repo\docs\bad%2.txt`；右 `\\server\share\synthetic\work\repo\docs\bad2.txt` | Pair **夹具契约**：`reject / malformed_percent_encoding`，canonical 均为 `null`，诊断 `member="left"`、`offset=43`。 | Pair 逐字段返回夹具结果，消息为 `left[43]: percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。`。偏移是 Python 字符串位置，不是字节、UTF-16 code unit 或编辑器列号。 | S5、S6 |
| 编码分隔符不会在解码后改变段结构 | 左 `\\server\share\synthetic\work\repo\docs%2Fguide.md`；右 `\\server\share\synthetic\work\repo\docs\guide.md` | Pair **夹具契约**：`reject / encoded_separator`，canonical 均为 `null`，诊断 `member="left"`、`offset=39`。 | Pair 逐字段返回夹具结果，明确拒绝引入 `/` 或 `\`；本任务没有据此宣称其他入口也具有该防护。 | S5、S6 |
| Unicode NFC/NFD 由 Pair 主动规范化 | NFC `\\server\share\synthetic\work\repo\docs\café.txt` 对 NFD `\\server\share\synthetic\work\repo\docs\café.txt` | Pair **夹具契约**：NFC 后 `equivalent / canonical_match`，canonical 为 `//server/share/synthetic/work/repo/docs/café.txt`。识别和纯路径对象没有被本 Spike 赋予 NFC 规范化语义。 | Pair 逐字段返回夹具结果。既有 UNC 识别测试只证明 Unicode 段逐字保留；Pair 等价不能证明真实文件系统把两个名称视为同一文件。 | S1、S5、S6 |
| NFC 不是兼容性折叠 | 左 `\\server\share\synthetic\work\repo\docs\①.txt`；右 `\\server\share\synthetic\work\repo\docs\1.txt` | Pair **夹具契约**：`reject / canonical_mismatch`，canonical 分别保留 `①.txt` 与 `1.txt`，诊断为 `null`。 | Pair 逐字段返回夹具结果；没有把兼容字符 `①` 改成 `1`，也没有把 canonical mismatch 转换成词法异常。 | S5、S6 |
| 统一分隔符与单路径混用分隔符是两种 Pair 结果 | 等价对：`\\server\share\synthetic\work\repo\docs\guide.md` 与 `//server/share/synthetic/work/repo/docs/guide.md`；拒绝对左 `\\server\share\synthetic\work\repo\docs\draft/guide.md`、右 `//server/share/synthetic/work/repo/docs/draft/guide.md` | Pair **夹具契约**：等价对返回 `equivalent / canonical_match`，canonical 为 `//server/share/synthetic/work/repo/docs/guide.md`；拒绝对因左侧自身混用分隔符返回 `reject / mixed_separator`、`offset=45`。 | 两次 Pair 调用均逐字段返回夹具结果。等价来自 Pair 的统一分隔符规则，不能反推 `PurePosixPath` 将反斜杠当分隔符，也不能反推 UNC 识别器接受正斜杠或混合斜杠输入。 | S1、S5、S6 |

## 实际运行观察

- 本文“本地重放”的内联探测从仓库根目录以退出码 `0` 完成。它逐字段断言四条 UNC 识别、七条 UNC 根边界、七条 POSIX 根边界和八组 Pair 结果均等于各自夹具；矩阵中的纯路径字段、不同 server/share、大小写变体和诊断也取自该次输出。
- 从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 64 tests in 0.657s` 和 `OK`，列出的 64 项测试均为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 本任务只新增本文，没有新增或修改原型、夹具和测试。不同 server/share、大小写变体 anchor 和 Pair 大小写对照只存在于内联探测，不因完整套件通过就获得独立持久化测试覆盖。
- 比较和测试均只使用本地源码与合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 矩阵只覆盖所列合成字符串，不代表真实项目路径分布，也不证明完整 POSIX 标准、Windows API、UNC、SMB、URI 或文件系统语义符合性。
- `PureWindowsPath` 和 `PurePosixPath` 是纯词法工具。其字段、大小写比较和 `relative_to` 结果不等于在相应操作系统上执行了路径解析、文件访问或授权；当前 Linux 环境不能验证 Windows 实机或真实网络共享行为。
- `PurePosixPath` 对恰好两个前导 `/` 的保留只是当前 Python 观察；本文没有验证不同 POSIX 实现对 `//` 的实现定义语义，也没有把 `//server/share` 认定为 POSIX 网络路径标准。
- UNC 识别器不是完整语法验证器。正斜杠、混合斜杠、device/extended UNC、缺失前缀、空 server、NUL、dot segment、保留名称、ADS 和其他契约外输入不能由本矩阵推得稳定识别或拒绝行为。
- 根边界实验的七条命名夹具只覆盖同一 `\\server\share` anchor 下的输入。不同 server/share 和大小写变体只有本次内联观察；长期允许/拒绝策略、诊断码、位置和跨 anchor 规则仍未验证。
- Pair 是独立候选层，尚未与 UNC 识别器、诊断函数或仓库边界入口组合；调用顺序、冲突处理、双重编码和完整调用链行为未验证。`equivalent` 不是文件身份，`allow` 不是文件访问或网络授权。
- 所有实现均为纯字符串处理，没有解析 DNS/NetBIOS 名称、SMB 连接、共享资源、凭据、权限、符号链接、重解析点、挂载点、短文件名或真实目录身份。
- mutation corpus 只验证可重复字符串生成和 UNC 前两段保护，不证明 POSIX、drive Windows 与 UNC 变体语义等价，也不证明所有 dot-segment 输入已经由 UNC linter 处理。

## 未验证假设与未决项

- **H01：** 假设 `PurePosixPath`/`PureWindowsPath` 的字段对照足以暴露本任务最小词法差异；它们是否适合长期解析责任、跨 Python 版本兼容或真实调用方输入尚未验证。
- **H02：** 假设 UNC 识别器的不带末尾分隔符 anchor 与 `PureWindowsPath.anchor` 的带分隔符形式可以在明确转换后共存；长期 canonical 字段、重建规则和序列化契约尚未决定。
- **H03：** 根内相对化、dot-segment 归一化、输出分隔符恢复和严格穿越历史检查的当前组合只是候选实验。是否允许越界后重入、不同 server/share 如何诊断、大小写是否影响仓库身份及各阶段责任归属均未批准。
- **H04：** 假设 Pair 的单次严格 UTF-8 percent decode、NFC 和分隔符规则可作为独立横切层；它与其他阶段的组合顺序、适用范围及冲突处理尚未验证。
- **H05：** 假设当前样本能暴露 separator、anchor、dot segment、根边界、大小写和 canonical 层差异；样本代表性、故障发现能力和生产默认策略均未验证。
- **U01 仍未解决：** UNC anchor 应由哪一层、依据什么上下文参与仓库边界与等价裁决仍未确定。是否允许 UNC 仓库根、server/share 大小写等价、跨 anchor 拒绝诊断和调用方责任均未因本矩阵而解决。
- 本文没有形成或暗示任何已批准的 Specry 长期架构。

## 本地重放

从仓库根目录运行以下命令。它只导入本地原型、命名夹具和 Python 标准库，输出用于核对“实现观察”列；候选扩展没有被该命令宣称为已批准或已集成行为。

```sh
python - <<'PY'
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import sys

spike = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike / "src"))
from topic_01_pairwise_boundaries import compare_path_pair
from topic_01_repository_boundary import classify_repository_path
from topic_03_repository_boundary import classify_unc_repository_path
from unc_网络路径识别 import recognize_unc_path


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


unc_valid = load("unc-网络路径识别-valid.json")
for case in unc_valid["cases"]:
    assert recognize_unc_path(case["path"]) == case["expected"]

unc_boundary_fixture = load("topic-03-repository-boundary.json")
posix_boundary_fixture = load("topic-01-repository-boundary.json")
for case in unc_boundary_fixture["cases"]:
    assert classify_unc_repository_path(
        unc_boundary_fixture["repository_root"], case["candidate"]
    ) == case["expected"]
for case in posix_boundary_fixture["cases"]:
    assert classify_repository_path(
        posix_boundary_fixture["repository_root"], case["candidate"]
    ) == case["expected"]

pair_fixture = load("topic-03-pairwise-boundaries.json")
for pair in pair_fixture["pairs"]:
    assert compare_path_pair(pair["left"], pair["right"]) == pair["expected"]

selected_unc_ids = {
    "allow-dot-segments-staying-inside",
    "reject-parent-escape-before-apparent-reentry",
    "reject-similar-prefix-sibling",
}
selected_posix_ids = selected_unc_ids
selected_pair_ids = {
    "unc-percent-utf8-equivalent",
    "unc-percent-malformed-rejected",
    "unc-unicode-nfc-nfd-equivalent",
    "unc-uniform-separator-equivalent",
    "unc-mixed-within-one-path-rejected",
}
unc_root = unc_boundary_fixture["repository_root"]
posix_root = posix_boundary_fixture["repository_root"]
observations = {
    "unc_recognition": {
        case["id"]: recognize_unc_path(case["path"])
        for case in unc_valid["cases"]
    },
    "pure_path_forms": {
        "backslash_unc_as_posix": view(PurePosixPath, r"\\server\share\docs\guide.md"),
        "backslash_unc_as_windows": view(PureWindowsPath, r"\\server\share\docs\guide.md"),
        "forward_unc_as_posix": view(PurePosixPath, "//server/share/docs/guide.md"),
        "forward_unc_as_windows": view(PureWindowsPath, "//server/share/docs/guide.md"),
        "unc_share_root_as_windows": view(PureWindowsPath, r"\\server\share"),
        "posix_share_pair": view(PurePosixPath, "/server/share"),
        "posix_absolute": view(PurePosixPath, "/server/share/docs/guide.md"),
        "windows_drive_absolute": view(PureWindowsPath, r"C:\server\share\docs\guide.md"),
        "unc_with_parent_as_windows": view(PureWindowsPath, "\\\\Server\\共享\\目录\\..\\café.txt"),
    },
    "repository_boundary": {
        "unc": {
            case["id"]: classify_unc_repository_path(unc_root, case["candidate"])
            for case in unc_boundary_fixture["cases"]
            if case["id"] in selected_unc_ids
        },
        "posix": {
            case["id"]: classify_repository_path(posix_root, case["candidate"])
            for case in posix_boundary_fixture["cases"]
            if case["id"] in selected_posix_ids
        },
        "unc_different_share": classify_unc_repository_path(
            unc_root, r"\\server\other\synthetic\work\repo\docs.md"
        ),
        "unc_different_server": classify_unc_repository_path(
            unc_root, r"\\other\share\synthetic\work\repo\docs.md"
        ),
        "unc_case_variant_anchor": classify_unc_repository_path(
            unc_root, r"\\SERVER\SHARE\synthetic\work\repo\docs.md"
        ),
    },
    "case": {
        "pure_posix_equal": PurePosixPath(r"\\Server\Share\Docs") == PurePosixPath(r"\\server\share\docs"),
        "pure_windows_equal": PureWindowsPath(r"\\Server\Share\Docs") == PureWindowsPath(r"\\server\share\docs"),
        "recognition_preserves_case": recognize_unc_path(r"\\Server\Share\Docs"),
        "pair_comparison": compare_path_pair(r"\\Server\Share\Docs", r"\\server\share\docs"),
    },
    "pair_boundary": {
        pair["id"]: compare_path_pair(pair["left"], pair["right"])
        for pair in pair_fixture["pairs"]
        if pair["id"] in selected_pair_ids
    },
}
print(json.dumps(observations, ensure_ascii=False, indent=2))
PY
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```
