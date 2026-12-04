# Topic 02：兼容矩阵与边界收口

本文只汇总 Spike-07 任务 2.1 至 2.17 的可替换 Phase-0 证据，并记录任务 2.18 的复验结果。这里的“兼容”仅指本地原型或 Python 纯路径对象对固定合成字符串的观察，不是已批准的 Specry 架构、生产 API、Windows/POSIX 标准符合性结论、跨平台文件系统契约或仓库安全策略。

## 证据分层

- **仓库观察**：`docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md` 记录既有 Spike-02 的窄相对 POSIX 夹具契约、`PurePosixPath` 使用位置及历史未验证项。这些材料只支持“Windows drive/root 需要隔离验证”，不证明既有 linter 已支持或统一拒绝这些输入。
- **合成实验观察**：Windows 六字段分类、七条根边界、八对 Pair 边界、安全建议及 JSON/SARIF 行为均由本地命名夹具和 `unittest` 精确断言支持。`allow`、`equivalent` 和 `is_absolute` 都只在各自实验契约内有效。
- **一次性纯路径探测**：`PurePosixPath`/`PureWindowsPath` 的 anchor、parts、分隔符和大小写比较来自任务 2.14 的内联重放命令；本次完整测试通过不会把这些探测转化为真实 Windows 文件系统验证。
- **候选预期与未决规则**：部分 anchor 的后续处理、严格穿越历史策略、Pair 规范化顺序及输出字段映射仍是可替换实验选择，不是长期产品决定。

## 兼容矩阵

| 语义轴与固定输入 | Windows 原型或纯路径观察 | POSIX/Pair/输出对照 | 证据状态与边界 |
| --- | --- | --- | --- |
| drive、root 与绝对性：`C:\repo\docs` 对 `/repo/docs` | Windows 分类逐字段得到 `drive="C:"`、`root="\"`、`anchor="C:\"`、`kind="drive-absolute"`、`remainder="repo\docs"`、`is_absolute=True`；`PureWindowsPath` 的 parts 以 `C:\` 开头。 | `PurePosixPath("/repo/docs")` 的 drive 为空、root/anchor 为 `/` 且为绝对路径。 | Windows 分类有持久化测试，POSIX 字段为一次性纯路径探测；词法绝对性不证明目标存在、可访问或位于仓库内。 |
| 部分 anchor 与空 remainder：`C:repo\docs`、`\repo\docs`、`C:`、`\` | 分类依次区分 `drive-relative`、`rooted-without-drive`、`drive-relative`、`rooted-without-drive`，均非绝对；空 remainder 不会抹平 drive/root 差异。 | 任务 2.8 的内联策略 B 对四个部分 anchor 案例给出实验性拒绝，策略 A 则保留分类；普通相对输入 `repo\docs` 不属于 B 的部分 anchor。 | 七条分类已测试；B 只有内联比较，没有独立持久化实现或测试。A 返回或 B 未拒绝都不是 linter 允许，U01 仍未解决。 |
| 分隔符：`repo/docs` 对 `repo\docs` | `PureWindowsPath` 的词法比较为相等；Windows 分类器把后者保留为 `relative`，remainder 仍为 `repo\docs`。 | `PurePosixPath` 比较为不等；`diagnose_posix_path` 对反斜杠在 `offset=4` 给出 `backslash_not_allowed`。Pair 对各自统一分隔符的 Windows 输入可判等价，对单路径内混用另行拒绝。 | 纯路径差异来自一次性探测，Windows 分类与 Pair 行为有测试；三个入口属于不同契约，不能合并为真实 OS 等价结论。 |
| 大小写：`C:\Repo\Docs` 对 `c:\repo\docs`，以及 `C:\` 对 `c:\` | `PureWindowsPath` 的词法相等性折叠大小写；分类器逐字保留 `C:` 或 `c:`，不生成 canonical 等价结果。 | `PurePosixPath("/Repo/Docs")` 与 `PurePosixPath("/repo/docs")` 比较为不等；Pair 当前也不负责决定真实文件系统大小写策略。 | 一次性纯路径/分类探测只暴露词法差异；真实卷配置、目录身份和跨平台碰撞未验证。 |
| 根内 dot segment：根 `C:\synthetic\work\repo`，候选 `C:\synthetic\work\repo\docs\.\draft\..\guide.md` | `classify_windows_repository_path` 得到 `allow / within_repository_root`，`normalized_relative="docs\guide.md"`；实现先相对化，再复用段归一化并恢复 `\`。 | 对应 POSIX 实验得到 `allow` 和 `docs/guide.md`。相同判定来自两套实验显式采用相似候选段规则，不是纯路径类自动消解 `..`。 | 两侧命名案例已测试；只允许当前词法实验继续处理，不是文件访问授权，也不能推广到其他 Windows 语法。 |
| 父目录穿越与看似重入：`docs\..\..\outside.md`、`..\repo\docs.md` 等七条 Windows 根边界案例 | 未匹配前导 `..` 以 `reject / parent_directory_escape` 拒绝；先越界再看似重入仍拒绝，并保留归一化后的相对路径供审阅。 | 对应 POSIX 严格策略也得到拒绝；相同结果不表示两种平台的所有路径算法等价。 | 七条 Windows 与七条 POSIX 案例已测试；严格穿越历史是本 Spike 的候选策略，未验证真实符号链接或重解析点。 |
| 相似前缀与不同 drive：`repo-other` 兄弟目录、`D:\synthetic\work\repo\secret.md` | 根外 `repo-other` 兄弟目录以 `outside_repository_root` 拒绝且 `normalized_relative=null`；根内同名普通目录仍可允许。不同 drive 案例在安全建议夹具中同样得到 `outside_repository_root`。 | 实现使用 `PureWindowsPath.relative_to` 的完整段关系，而非字符串 `startswith`；对应 POSIX 相似前缀案例也得到拒绝。 | 相似前缀属于七条主边界测试；不同 drive 只由五条安全建议案例覆盖，未形成完整 drive 矩阵。均不验证真实目录身份。 |
| percent-encoding：`caf%C3%A9.txt` 对 `café.txt` | 原 Windows 分类器不执行 percent-decoding，本主题没有为其赋予平台原生等价关系。 | 独立 Pair 严格 UTF-8 解码一次后返回 `equivalent / canonical_match`；畸形 `%`、无效 UTF-8 和编码分隔符分别以稳定理由拒绝。 | 八对 Pair 总夹具中的四类 percent 案例已测试；未覆盖双重编码、编码 dot segment、其他字符集或完整 URI 规则。 |
| Unicode normalization：NFC `café.txt` 对 NFD `café.txt`，以及 `①.txt` 对 `1.txt` | `PureWindowsPath` 的 NFC/NFD 直接比较为不等；分类器逐字保留 Unicode remainder。 | Pair 使用 NFC，前一对为 `equivalent / canonical_match`，后一对为 `reject / canonical_mismatch`；对应纯 POSIX 比较也不做 NFC 等价。 | Pair 已测试，纯路径比较为一次性探测；NFC 等价不是文件身份结论，NFKC、大小写折叠及平台特定 Unicode 行为未采用或未验证。 |
| mixed separator：单一路径在 `draft` 后混用 `/`，其余使用 `\` | 原 Windows 分类/根边界实验没有为该形态建立统一允许或拒绝结果。 | Pair 返回 `reject / mixed_separator`，诊断定位到左成员对应 Python 字符串偏移；各自统一使用 `\` 或 `/` 的对照对可等价。 | Pair 八对案例已测试；Pair 尚未与分类器或根边界入口组合，不能推断完整调用链行为。 |
| 空串、长度与诊断：空串、4096/4097 个 code point、`C:\repo\\docs\` | 空串得到 `empty_path`；4096 通过当前分类且诊断为空，4097 得到 `path_too_long`；混合无效例依次得到偏移 8 的 `empty_segment` 和偏移 13 的 `trailing_separator`。 | JSON/SARIF 案例复用相同诊断；有诊断时分类为 `null`，两种格式的规则码、路径、偏移、消息和顺序一致。 | 分类、边界和两条输出案例已测试；4096 是实验常量，偏移是 Python 字符串索引，不是 Windows 限制、字节偏移或 UTF-16 code unit。 |
| POSIX/Windows/UNC mutation：固定种子 `70211` | Windows 变体保留来源 anchor 并在 remainder 插入 `.` 或 `..`；UNC 仅以 `\\server\share\repo\` 模板生成字符串。 | POSIX、Windows、UNC 各七条，共 21 条，可溯源且重复生成字节一致；没有为变体赋予跨平台等价、诊断或仓库边界结果。 | 生成和字节确定性已测试；UNC 只有模板证据，不能据此宣称 UNC 语义、server/share 或越界行为兼容。 |

矩阵的直接来源为 `docs/research/spike-07-path-linter-portability/comparisons/topic-02-platform-matrix.md`、`docs/research/spike-07-path-linter-portability/findings/windows-drive-与根目录语义.md` 及任务 2.11 至 2.17 的 findings。一次性探测和内联策略 B 没有因为本汇总而获得新的持久化覆盖。

## 输入与预期结果文件

下表列出本收口直接依赖的本地输入及预期结果载体；所有路径均相对仓库根目录。文件名中的“有效”“允许”或“等价”只描述合成契约，不表示真实文件系统授权。

| 文件 | 内容与已观察结果范围 |
| --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json` | 七个 drive/root 输入及六字段分类预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json` | 一个末尾分隔符输入及精确拒绝原因。 |
| `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json` | 固定种子 `70211` 的 21 条 POSIX、Windows、UNC 变体；只有生成与溯源预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json` | 七个同一 `C:` drive 的 drive-absolute 根边界输入及完整 allow/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json` | 八对 percent、Unicode、separator 输入及完整 equivalent/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-02-safety-suggestions.json` | 五条拒绝路径、危险改写对照及人工建议完整预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-02-diagnostic-outputs.json` | 两条 JSON/SARIF 输入、分类结果和规则/位置预期。 |
| `spikes/spike-07-path-linter-portability/benchmarks/windows-drive-与根目录语义-results.json` | 任务 2.9 落盘的 10、100、1000 条分类计数与结果摘要；不是性能报告。 |

## 结果证据与可重放输出

- `docs/research/spike-07-path-linter-portability/comparisons/windows-drive-与根目录语义.md` 保存策略 A/B 的七例对照和完整内联命令；B 的四例部分 anchor 拒绝仅是当次实验结果。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-02-platform-matrix.md` 保存 POSIX/Windows 纯路径字段、分类、根边界与 Pair 的矩阵及内联重放命令。
- `docs/research/spike-07-path-linter-portability/findings/topic-02-scale.md` 保存任务 2.15 的三档结果：10 条为 6 allow/4 reject，100 条为 50/50，1000 条为 500/500；对应理由计数分别为 `within_repository_root`、`parent_directory_escape` 和 `outside_repository_root`。生成器为 `spikes/spike-07-path-linter-portability/benchmarks/topic-02-scale.py`，CLI 输出聚合计数和完整结果 SHA-256，不落盘独立详细结果文件。
- `docs/research/spike-07-path-linter-portability/findings/topic-02-safety-suggestions.md` 保存五条拒绝结果只提供人工建议的观察：`replacement_path = null`，结果中不发出会被当前词法检查器允许的危险改写。
- `docs/research/spike-07-path-linter-portability/findings/topic-02-diagnostic-outputs.md` 保存 JSON/SARIF 对照。文本由 `spikes/spike-07-path-linter-portability/src/topic_02_diagnostic_outputs.py` 在测试中生成并重新解析；本主题没有引用未落盘的独立 `.sarif` 文件。
- 行为断言位于 `spikes/spike-07-path-linter-portability/tests/`；完整测试既读取上述夹具，也检查 mutation、分类规模和根边界规模的独立进程输出一致性。

## 观察结果

1. 在当前窄输入域内，Windows drive/root 分类、严格根边界、Pair 规范化、安全建议和诊断输出都有固定合成案例支持；这些入口仍是分离实验，不是统一生产 linter。
2. 七条主根边界只覆盖同一 `C:` drive 的 drive-absolute 输入。drive-relative、有 root 无 drive 和普通相对路径虽有分类证据，却没有统一的仓库边界裁决；不同 drive 只在安全建议案例中出现。
3. `PureWindowsPath` 的词法相等性、分类器的原样保留和 Pair 的 canonical 等价属于不同层。任一层的 `is_absolute`、`allow` 或 `equivalent` 都不是真实文件身份或访问授权。
4. 固定规模计数、mutation 哈希及重复进程输出支持当前环境中的确定性复核，不支持真实样本代表性、性能、扩展性或安全性结论。
5. 本任务从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，得到 `Ran 46 tests in 0.670s` 和 `OK`，列出的 46 项测试全部为 `ok`。耗时仅是本次环境观察，不是固定验收值。
6. 本任务实际核对复现清单中的 21 个 `test -f` 路径均存在，文档内 18 个 `spikes/` 或 `docs/research/` 路径引用均可定位，且清单中的 8 份 JSON 输入/结果均可由 Python 标准库解析。

## 限制

- 所有新增行为证据均来自本地合成字符串；没有真实项目路径分布、真实 Windows/macOS/Linux 文件系统、per-drive 当前目录、符号链接、重解析点、挂载点、权限或文件存在性验证。
- Windows 分类器与诊断器尚未组成完整输入验证入口；分类结果不自动包含所有诊断，策略 B 也只是内联比较。部分 anchor、普通相对输入和 drive 不匹配没有完整边界矩阵。
- 根边界的严格越界后重入拒绝、4096 code point 上限、Pair 的单次 UTF-8 percent decode/NFC/分隔符规则，以及所有诊断字段都是候选实验约定。
- 未完整覆盖 UNC/device path、ADS、保留设备名、末尾点/空格、短文件名、NUL、重复或末尾分隔符、双重 percent-encoding、编码 dot segment、Unicode 大小写折叠及操作系统特定行为。
- Pair 尚未与 Windows 分类、诊断或根边界组合；各阶段调用顺序、冲突处理、异常输入和安全建议在完整调用链中的行为未验证。
- JSON/SARIF 只覆盖两个输入；`path` 到 `artifactLocation.uri`、Python 字符串 `offset` 到 `charOffset` 的直接映射未经过外部 schema、真实消费者或编码坐标验证。
- 规模计数与哈希可重复不构成性能或安全证明；本任务没有设置性能门槛，也没有跨 Python 版本或跨操作系统重放证明。

## 未验证假设

- **H01：** 假设六字段分类和 `is_absolute = (drive 与 root 同时存在)` 足以隔离最小词法实验；真实调用方输入域、长期结果类型及平台政策尚未验证。
- **H02：** 假设当前 `ValueError`、结构化诊断、长度边界、定位单位和排序足以支持本 Spike 审阅；生产必要性、配置责任及跨工具兼容性未验证。
- **H03：** 假设“先完整段相对化，再拒绝未匹配前导 `..`”适合作为严格根边界实验；是否允许越界后重入及长期责任归属仍未决定。
- **H04：** 假设 Pair 的 percent-decoding、NFC 和分隔符规则可独立组合；它们与平台解析、分类和根边界的先后顺序及冲突处理尚未验证。
- **H05：** 假设 `path`、`offset`、分类结果及 JSON/SARIF 映射足够支持当前审阅；真实消费者、URI 语义和长期诊断兼容性未验证。
- **H06：** 假设现有固定样本和规模模板足以暴露本主题最小边界；样本代表性、故障发现能力及生产默认策略未验证。

## 未决项

- **U01：部分 anchor 的上下文与边界责任。** `C:repo\docs`、`C:`、`\repo\docs` 和 `\` 应直接拒绝，还是结合显式 repository root、drive 或其他调用方上下文处理，仍未决定；相应诊断、位置和责任归属也未定义。
- **U02：输入验证与组合。** 分类、诊断、Pair、根边界和安全建议是否组合为长期入口，以及 mixed separator、NUL、UNC/device 和其他语法如何处理，尚未验证或批准。
- **U03：平台与文件身份。** 大小写、Unicode、不同 drive、真实目录身份及外部文件系统语义需要哪些独立策略，没有因本矩阵而确定。
- **U04：长期输出与证据 schema。** 当前诊断码、坐标、JSON/SARIF 字段、规模计数和摘要是否可复用，仍需消费者验证和独立决策。

## 复现命令与文件验收

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
python spikes/spike-07-path-linter-portability/benchmarks/topic-02-scale.py

test -f spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json
test -f spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-02-safety-suggestions.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-02-diagnostic-outputs.json
test -f spikes/spike-07-path-linter-portability/benchmarks/windows-drive-与根目录语义-results.json
test -f spikes/spike-07-path-linter-portability/benchmarks/topic-02-scale.py
test -f spikes/spike-07-path-linter-portability/src/topic_02_diagnostic_outputs.py
test -f docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md
test -f docs/research/spike-07-path-linter-portability/comparisons/windows-drive-与根目录语义.md
test -f docs/research/spike-07-path-linter-portability/comparisons/topic-02-platform-matrix.md
test -f docs/research/spike-07-path-linter-portability/findings/windows-drive-与根目录语义.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-mutations.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-repository-boundary.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-pairwise-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-safety-suggestions.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-diagnostic-outputs.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-02-closure.md
```

验收要求为全部 `test -f` 退出码为 `0`，并且完整测试汇总为 `Ran 46 tests` 和 `OK`；不要求固定耗时。规模脚本用于重放既有计数，不属于本任务新增性能门槛。上述命令只读取本地文件、运行本地 Python 标准库代码，不调用外部模型、付费 API 或公网服务。
