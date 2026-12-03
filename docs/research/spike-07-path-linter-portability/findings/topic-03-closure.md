# Topic 03：兼容矩阵与边界收口

本文只汇总 Spike-07 任务 3.1 至 3.16 已有的可替换 Phase-0 证据，并记录任务 3.18 的复验结果。这里的“兼容”仅指本地原型或 Python 纯路径对象对固定合成字符串的观察，不是已批准的 Specry 架构、生产 API、完整 POSIX/Windows/UNC 标准符合性结论、真实文件系统契约、仓库安全策略或网络共享政策。

任务 3.17 在 `openspec/changes/spike-07-path-linter-portability/tasks.md:64` 中仍标为 `[!]`。当前没有本主题从路径解析到 JSON/SARIF 的端到端输入、实现、测试或 findings；本任务不补做该任务，也不把其他主题的 JSON/SARIF 测试或本次完整套件通过解释为任务 3.17 已验收。

## 证据分层

- **仓库观察**：`docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md` 记录既有 Spike-02 的命名夹具只接受窄的相对 POSIX 输入，并排除反斜杠和绝对路径。这支持“UNC 需要隔离验证”，不证明既有 linter 已支持 UNC，也不证明它已对任意运行时 UNC 输入建立稳定拒绝。
- **持久化合成实验**：四条 UNC 六字段识别、一条空 share 诊断、空串/长度/Unicode 边界、12 条 mutation、七条 UNC 根边界、八对 Pair、六条安全建议和三档规模结果均有本地命名输入或测试断言。`allow`、`equivalent` 和 `is_absolute` 只属于各自实验契约。
- **一次性或内联观察**：`PurePosixPath`/`PureWindowsPath` 字段、策略 B 诊断门禁，以及平台矩阵中的原边界入口跨 server/share 和大小写变体 anchor 观察来自文档内联命令，没有因此获得独立持久化测试。不同 server/share 后来在任务 3.16 经安全建议入口获得持久化覆盖，但这不回写扩大任务 3.14 的证据范围。
- **候选预期与未决规则**：UNC anchor 的长期等价比法、仓库边界责任、识别与诊断的组合方式、严格穿越历史策略、Pair 规范化顺序和长期输出 schema 均未批准。

## 兼容矩阵

| 语义轴与固定输入 | UNC/Windows 原型或纯路径观察 | POSIX/Pair/输出对照 | 证据状态与边界 |
| --- | --- | --- | --- |
| 反斜杠 UNC：`\\server\share\docs\guide.md` | `recognize_unc_path` 逐字段得到 `server="server"`、`share="share"`、不带末尾分隔符的 `anchor="\\server\share"`、`remainder="docs\guide.md"`、`kind="unc-path"`、`is_absolute=True`。`PureWindowsPath` 另给出 drive `\\server\share`、root `\` 和带末尾分隔符的 anchor。 | `PurePosixPath` 不把反斜杠当分隔符：drive/root/anchor 均为空，完整输入是唯一 part，且非绝对路径。 | 六字段识别已测试；纯路径字段来自一次性探测。三个结果属于不同契约，`is_absolute=True` 不表示共享存在、可连接、可访问或位于仓库内。 |
| 正斜杠形式与 share 根：`//server/share/docs/guide.md`、`\\server\share` | `PureWindowsPath` 把正斜杠形式识别为 UNC；UNC 识别器的已测试有效输入仍只使用反斜杠。share 根的候选 anchor 不带末尾分隔符，remainder 为空且 `kind="unc-share-root"`。 | `PurePosixPath` 对正斜杠形式观察到 root/anchor 为 `//`，server/share 仍是普通后续段；Pair 可把各自统一使用 `\` 或 `/` 的固定 UNC 对判为等价。 | share 根识别和 Pair 已测试；纯路径字段为一次性观察。不能把 POSIX 的 `//` 当作已验证网络位置，也不能反推原 UNC 识别器接受正斜杠。 |
| 空 share 与诊断门禁：`\\server\\share` | 直接识别策略 A 仍返回 `share=""`、`remainder="share"` 的字段；独立诊断器返回 `empty_share`、`offset=9`。内联策略 B 先诊断并拒绝该输入。 | 本主题没有把该拒绝序列化为 JSON/SARIF；其他主题的输出实验不能代替这里的端到端验证。 | A 与诊断已测试，B 只有内联比较。A 返回字段不表示有效 UNC 或 linter 允许；B 只拦截当前诊断覆盖到的缺陷。 |
| 空段、末尾分隔符、空串与长度：`\\server\share\docs\\guide\`、空串、4096/4097 个 code point | 混合无效例依次得到偏移 20 的 `empty_segment` 和偏移 26 的 `trailing_separator`；空串得到 `empty_path`，4096 通过当前识别且诊断为空，4097 得到 `path_too_long`。五个实验诊断码按 `(offset, code, message)` 排序。 | 没有跨平台统一诊断或坐标等价结论。偏移是 Python 字符串索引，不是 UTF-8 字节、UTF-16 code unit 或编辑器列号。 | 已由本地测试精确断言；识别与诊断仍是分离入口。4096 是实验常量，不是 Windows、SMB 或生产限制，边界诊断存在短路。 |
| Unicode 与大小写：`\\Server\共享\目录\café.txt`，以及 `\\Server\Share\Docs` 对 `\\server\share\docs` | 识别器逐字保留 Unicode 和大小写，不执行 NFC 或大小写折叠；`PureWindowsPath` 对后一对的词法比较折叠大小写。 | `PurePosixPath` 对后一对比较为不等；Pair 不做大小写折叠，返回 `reject / canonical_mismatch`。Pair 的 NFC/NFD 等价只来自其主动 NFC 规范化。 | 识别和 Pair 的命名案例已测试；纯路径及 Pair 大小写对照有内联观察。任一层结果都不是真实文件身份或生产大小写策略。 |
| mutation 模板：`/server/share/...`、`C:\server\share\...`、`\\server\share\...` | 固定种子 `70313` 生成 POSIX、drive Windows、UNC 各四条，共 12 条；只有 UNC 将 server/share 两段保护为不可插入区域。每条只插入一个 `.` 或 `..`。 | 三种 family 是为实验构造的词法投影，不是跨平台等价路径；corpus 不产生归一化、诊断或 allow/reject 结果。 | 生成、溯源和独立进程字节一致已测试。含 dot segment 的 UNC 变体已超出原有效识别夹具的无 dot-segment 输入域。 |
| 根内 dot segment：根 `\\server\share\synthetic\work\repo`，候选 `...\repo\docs\.\draft\..\guide.md` | `classify_unc_repository_path` 得到 `allow / within_repository_root`、`normalized_relative="docs\guide.md"`；实现先以 `PureWindowsPath.relative_to` 相对化，再复用段归一化并恢复 `\`。 | 对应 POSIX 命名案例得到 `allow` 和 `docs/guide.md`。相同判定来自两套实验显式采用相似候选段规则，不是纯路径类自动提供安全裁决。 | 两侧命名案例已测试；只允许当前词法实验继续处理，不是文件或网络访问授权，也不能推广到任意 UNC 语法。 |
| 父目录逃逸、看似重入与相似前缀：七条 UNC 根边界案例 | 未匹配前导 `..` 以 `reject / parent_directory_escape` 拒绝；先越界再看似重入仍拒绝。根外 `repo-other` 兄弟目录以 `outside_repository_root` 拒绝且 `normalized_relative=null`，根内同名普通目录仍可允许。 | 对应 POSIX 实验也得到严格拒绝；实现使用完整路径段关系而非字符串 `startswith`。 | 七条 UNC 案例为三条允许、四条拒绝，完整结果已测试。严格穿越历史是候选策略，不验证符号链接、重解析点或真实目录身份。 |
| 不同 server/share 与大小写变体 anchor | 不同 server/share 在安全建议实验中均得到 `reject / outside_repository_root`。任务 3.14 的内联观察还显示，原边界入口对 `\\SERVER\SHARE\...` 大小写变体得到 `allow / within_repository_root`。 | 这些结果说明当前完整 anchor 参与 `relative_to`，且该纯路径操作折叠大小写；它们不规定长期仓库身份或跨共享策略。 | 不同 server/share 经任务 3.16 的建议入口有持久化测试；原边界入口跨 anchor 和大小写变体只有内联观察。U01 仍未解决。 |
| percent-encoding：`caf%C3%A9.txt` 对 `café.txt`，以及畸形 `%`、无效 UTF-8、编码分隔符 | 原 UNC 识别器不执行 percent-decoding，本主题没有为其赋予平台原生等价关系。 | Pair 严格 UTF-8 解码一次后，对有效等价对返回 `equivalent / canonical_match`；其余三类分别以 `malformed_percent_encoding`、`invalid_percent_utf8`、`encoded_separator` 拒绝并定位。 | 四对 percent 案例已测试；只改变 remainder，未验证编码 anchor、双重编码、编码 dot segment、其他字符集或完整 URI 规则。 |
| Unicode normalization：NFC `café.txt` 对 NFD `café.txt`，以及 `①.txt` 对 `1.txt` | 识别器逐字保留普通 Unicode 段，不生成 NFC 等价结果。 | Pair 使用 NFC，前一对为 `equivalent / canonical_match`，后一对为 `reject / canonical_mismatch`；NFC 不把 `①` 折叠为 `1`。 | 两对案例已测试；NFC 等价不是真实文件系统身份，NFKC、大小写折叠和 anchor Unicode 等价未采用或未验证。 |
| 分隔符与单路径混用：统一 `\` 对统一 `/`，以及左路径在 `draft` 后混用 `/` | 原 UNC 识别器的有效输入不接受正斜杠或 mixed separator；根边界实验也未因此获得统一输入验证能力。 | Pair 对统一分隔符的固定 UNC 对返回等价；单一路径内混用以 `reject / mixed_separator` 拒绝并定位到左成员偏移 45。 | 两对 Pair 案例已测试；Pair 尚未与识别、诊断或根边界组合，不能推断完整调用链行为。 |
| 拒绝建议：父目录逃逸、相似前缀、不同 server/share 共六条 | 原结果保持 `reject`，建议固定为 `kind="manual"`、`action="choose_path_within_repository_root"`、`replacement_path=null`；完整序列化结果不包含仅用于对照的危险改写。 | 对照危险改写在当前纯词法检查器中得到 `allow`，但原型不会自动发出或应用它们。 | 六条完整结果及危险改写对照已测试；只约束当前原型输出，不验证外部消费者行为，也不构成自动修复或安全架构。 |

矩阵的直接来源为 `docs/research/spike-07-path-linter-portability/comparisons/topic-03-platform-matrix.md`、`docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别.md` 及任务 3.11 至 3.16 的 findings。一次性探测没有因为本汇总而获得新的测试覆盖。

## 输入与预期结果文件

下表列出本收口直接依赖的本地输入及预期结果载体；所有路径均相对仓库根目录。文件名中的“有效”“允许”或“等价”只描述合成契约，不表示真实文件系统或网络授权。

| 文件 | 内容与已观察结果范围 |
| --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json` | 四个 UNC 输入及六字段识别预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json` | 一个空 share 输入及精确拒绝原因。 |
| `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-03.json` | 固定种子 `70313` 的 12 条 POSIX、Windows、UNC 变体；只有生成与溯源预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json` | 七条同一 UNC server/share 下的根边界输入及完整 allow/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-03-pairwise-boundaries.json` | 八对 percent、Unicode、separator 输入及完整 equivalent/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-03-safety-suggestions.json` | 六条拒绝路径、危险改写对照及人工建议完整预期。 |
| `spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json` | 任务 3.9 落盘的 10、100、1000 条识别计数与结果摘要；不是性能报告。 |

## 结果证据与可重放输出

- `docs/research/spike-07-path-linter-portability/comparisons/unc-网络路径识别.md` 保存五个固定输入上策略 A/B 的对照和完整内联命令；B 没有独立持久化实现或测试。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-03-platform-matrix.md` 保存 POSIX/Windows 纯路径字段、UNC 识别、根边界与 Pair 的矩阵及内联重放命令。
- `docs/research/spike-07-path-linter-portability/findings/topic-03-scale.md` 保存任务 3.15 的三档 UNC linter 结果：10 条为 6 allow/4 reject，100 条为 50/50，1000 条为 500/500；对应理由计数为 `within_repository_root`、`parent_directory_escape` 和 `outside_repository_root`。生成器为 `spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py`，CLI 输出聚合计数和完整结果 SHA-256，不落盘独立详细结果 JSON。
- `docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别.md` 与上述保存的识别结果 JSON 记录三档识别计数和摘要；固定模板与哈希只支持当前环境中的确定性复核。
- `docs/research/spike-07-path-linter-portability/findings/topic-03-safety-suggestions.md` 保存六条拒绝结果只提供人工建议的观察：`replacement_path=null`，结果中不发出会被当前词法检查器允许的危险改写。
- 行为断言位于 `spikes/spike-07-path-linter-portability/tests/`；完整测试既读取上述夹具，也检查 mutation、识别规模和根边界规模的独立进程输出一致性。
- 本主题没有任务 3.17 的 JSON/SARIF 端到端结果文件。本文不引用不存在的 `.sarif`、诊断输出夹具或实现，也不以完整套件通过掩盖这一缺口。

## 观察结果

1. 在当前窄输入域内，UNC 六字段识别、五个实验诊断、严格根边界、Pair 规范化、安全建议和规模计数都有固定合成案例支持；这些入口仍是分离实验，不是统一生产 linter。
2. UNC 识别器的 anchor、`PureWindowsPath.anchor` 和 Pair canonical 是不同输出契约。`is_absolute`、`allow` 或 `equivalent` 都不是真实文件身份、SMB 可达性或访问授权。
3. 七条主根边界只覆盖同一 `\\server\share` anchor。不同 server/share 的拒绝后来在安全建议入口得到测试，但 anchor 大小写变体和原边界入口跨 anchor 行为仍主要是内联观察，长期策略未确定。
4. 固定规模计数、mutation 哈希及重复进程输出支持当前环境中的确定性复核，不支持真实样本代表性、性能、扩展性或安全性结论。
5. 本任务从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，得到 `Ran 69 tests in 0.796s` 和 `OK`，列出的 69 项测试全部为 `ok`。耗时仅是本次环境观察，不是固定验收值；通过范围不包含不存在的任务 3.17 端到端测试。
6. 本任务实际核对复现清单中的 `test -f` 路径均存在，且上述七份 JSON 输入/结果均可由 Python 标准库解析。文件齐全不等于契约外输入、真实 UNC/SMB 行为或未实现输出格式已验证。

## 限制

- 所有新增行为证据均来自本地合成字符串；没有真实项目路径分布、真实 Windows/macOS/Linux 文件系统、Windows 实机、DNS/NetBIOS、SMB 连接、共享资源、凭据、权限、符号链接、重解析点、挂载点、短文件名或文件存在性验证。
- 当前识别器不是完整 UNC 语法验证器，识别与诊断没有组成统一入口。缺失前缀、空 server、缺失 share、正斜杠或混合斜杠、device/extended UNC、dot segment、NUL、普通段冒号、保留名称、ADS 和其他契约外输入不能从本矩阵推得稳定识别或拒绝行为。
- 根边界的严格越界后重入拒绝、显式共享同一 UNC anchor 的实验前提、4096 code point 上限、Pair 的单次 UTF-8 percent decode/NFC/分隔符规则，以及所有诊断和建议字段都是候选实验约定。
- 七条主根边界只覆盖同一 server/share；不同 server/share 的原边界入口和大小写变体没有完整持久化矩阵。Pair 尚未与识别、诊断或根边界组合，各阶段调用顺序、冲突处理和异常输入行为未验证。
- percent-encoding 和 Unicode Pair 案例只改变 remainder；编码或规范化 anchor、双重编码、编码 dot segment、Unicode 大小写折叠及真实跨平台碰撞未覆盖。
- 本主题没有 JSON/SARIF 端到端场景，任务 3.17 仍为失败标记。规则码与定位跨格式一致、URI 映射、外部 schema 和真实消费者行为均未由本主题验证。
- 规模计数与哈希可重复不构成性能或安全证明；本任务没有设置性能门槛，也没有跨 Python 版本或跨操作系统重放证明。
- 安全测试只证明原型返回的建议不含自动替换路径，不验证外部调用方、编辑器或未来修复器不会自行计算并应用危险改写。

## 未验证假设

- **H01：** 假设六字段识别结果、不带末尾分隔符的候选 anchor 和 `is_absolute=True` 足以隔离最小 UNC 词法实验；真实调用方输入域、长期结果类型和平台政策尚未验证。
- **H02：** 假设五个诊断码、4096 上限、Python 字符串偏移、短路和排序足以支持本 Spike 审阅；生产必要性、配置责任、坐标和跨工具兼容性未验证。
- **H03：** 假设“先按完整 UNC anchor 和路径段相对化，再拒绝未匹配前导 `..`”适合作为严格根边界实验；是否允许 UNC 根、越界后重入及长期责任归属仍未决定。
- **H04：** 假设 Pair 的 percent-decoding、NFC 和分隔符规则可独立组合；它们与 UNC 解析、诊断和根边界的先后顺序、anchor 处理和冲突处理尚未验证。
- **H05：** 假设当前固定样本、mutation 和规模模板足以暴露本主题最小边界；样本代表性、故障发现能力及生产默认策略未验证。
- **H06：** 假设当前结果字段、人工建议和规模摘要足够支持审阅；真实消费者、长期 schema、JSON/SARIF 坐标和兼容需求未验证。

## 未决项

- **U01：UNC anchor 的上下文与边界责任。** 应直接拒绝 UNC 仓库根，还是允许显式共享 server/share anchor，仍未决定；server/share 大小写等价、跨 anchor 诊断、位置和调用方责任也未解决。
- **U02：输入验证与组合。** 识别、诊断、Pair、根边界和安全建议是否组合为长期入口，以及混合斜杠、device/extended UNC、NUL、dot segment 和其他语法如何处理，尚未验证或批准。
- **U03：端到端输出。** 任务 3.17 的 JSON/SARIF 场景尚未验收；规则码、定位、URI 和长期输出 schema 不能沿用其他主题结果直接推定。
- **U04：平台、网络与文件身份。** 大小写、Unicode、跨 server/share、真实目录身份、SMB 和外部文件系统语义需要哪些独立策略，没有因本矩阵而确定。

## 复现命令与文件验收

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py

test -f spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json
test -f spikes/spike-07-path-linter-portability/fixtures/mutations/topic-03.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-03-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-03-safety-suggestions.json
test -f spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py
test -f spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py
test -f spikes/spike-07-path-linter-portability/src/topic_03_repository_boundary.py
test -f spikes/spike-07-path-linter-portability/src/topic_03_safety_suggestions.py
test -f docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md
test -f docs/research/spike-07-path-linter-portability/comparisons/unc-网络路径识别.md
test -f docs/research/spike-07-path-linter-portability/comparisons/topic-03-platform-matrix.md
test -f docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别.md
test -f docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别-diagnostics.md
test -f docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-mutations.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-repository-boundary.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-pairwise-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-safety-suggestions.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-03-closure.md
```

验收要求为全部 `test -f` 退出码为 `0`，七份 JSON 可由标准库解析，并且完整测试汇总为 `Ran 69 tests` 和 `OK`；不要求固定耗时。规模脚本用于重放既有计数，不属于本任务新增性能门槛。上述命令只读取本地文件、运行本地 Python 标准库代码，不调用外部模型、付费 API 或公网服务。
