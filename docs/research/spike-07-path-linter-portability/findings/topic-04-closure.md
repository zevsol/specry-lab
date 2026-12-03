# Topic 04：兼容矩阵与边界收口

本文只汇总 Spike-07 任务 4.1 至 4.17 已有的可替换 Phase-0 证据，并记录任务 4.18 的复验结果。这里的“兼容”仅指本地原型或 Python 纯路径对象对固定合成字符串的观察，不是已批准的 Specry 架构、生产 API、完整 POSIX/Windows/UNC 标准符合性结论、真实文件系统契约、路径身份规则或仓库安全策略。

## 证据分层

- **仓库观察**：`docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md` 记录既有 Spike-02 命名夹具只接受窄的相对 POSIX 输入并排除反斜杠；既有 Pair 比较器则拒绝单路径内混用分隔符。这些材料支持“混合斜杠需要隔离验证”，不证明既有 linter 已支持或统一拒绝任意混合输入。
- **持久化合成实验**：六条基础规范化、一条 NUL 无效输入、空串/长度/Unicode 边界、18 条 mutation、七条 POSIX 根边界、八对 Pair、四条安全建议、两条 JSON/SARIF 和两组三档规模结果均有本地命名输入或测试断言。`normalized`、`allow`、`equivalent` 和空诊断列表只属于各自实验契约。
- **一次性或内联观察**：策略 B 的“混合时拒绝”、`PurePosixPath`/`PureWindowsPath` 字段和大小写候选扩展来自比较文档中的内联命令，没有因此获得独立持久化测试。完整套件通过不回写扩大这些观察的证据范围。
- **候选预期与未决规则**：独立归一化与 Pair 的 `mixed_separator` 拒绝仍并存；它们与诊断、percent decode、Unicode normalization、平台识别和仓库边界的组合责任、顺序及原始位置映射均未批准。

## 兼容矩阵

| 语义轴与固定输入 | 独立规范化器或 POSIX 观察 | Windows/Pair/输出对照 | 证据状态与边界 |
| --- | --- | --- | --- |
| 混合相对路径：`docs\draft/guide.md` | 独立规范化器逐字得到 `docs/draft/guide.md`；`PurePosixPath` 只把 `/` 分段，保留首段中的反斜杠。 | `PureWindowsPath` 把两种字符都当分隔符；Pair 对同一成员内混用以 `mixed_separator` 拒绝。 | 六条基础规范和八对 Pair 已测试；纯路径字段及策略 B 为内联观察。三种结果属于不同契约，规范输出不证明 POSIX 文件身份或 linter 允许。 |
| 各自统一的分隔符：`synthetic\work\repo\docs\guide.md` 对全 `/` 写法 | 独立规范化器把左侧转换为全 `/`，右侧不变；`PurePosixPath` 直接比较为不等。 | `PureWindowsPath` 的词法比较为相等；Pair 返回 `equivalent / canonical_match`，canonical 均为 `synthetic/work/repo/docs/guide.md`。 | Pair 和规范化已测试；纯路径比较为一次性探测。任一层等价都不证明真实文件身份。 |
| drive/root：`C:\repo/docs\guide.md` | 输出 `C:/repo/docs/guide.md`，只保留 `C:` 文本，不分类；`PurePosixPath` 不因此获得 drive 或绝对性。 | `PureWindowsPath` 对原输入及规范输出均观察到 `C:` drive、root 和 `C:\` anchor。 | 基础转换已测试；anchor 字段为一次性纯路径观察。本主题没有 Windows drive 的混合斜杠仓库边界裁决。 |
| UNC 与 POSIX `//`：`\\server\share/repo\guide.md` | 输出 `//server/share/repo/guide.md`；当前 `PurePosixPath` 对规范输出观察到 root/anchor 为 `//`，server/share 仍是后续普通段。 | `PureWindowsPath` 对原输入及规范输出均识别 server/share anchor；本主题没有因此建立 UNC 根边界入口。 | 基础转换已测试；字段为一次性纯路径观察。POSIX `//` 不是已验证的 SMB 身份、共享可达性或网络授权。 |
| mutation：固定种子 `70411` | POSIX、Windows、UNC 各六条，共 18 条；只在受保护前缀之后翻转一个分隔符，并逐例检查 `expected_normalized`、等长和幂等。 | 三种 family 是不同语法模板，来源 ID 只用于溯源和构造唯一尾部，不产生跨 family 等价、诊断或 allow/reject。 | 生成、溯源、精确规范化及独立进程字节一致已测试；不证明真实平台分布或 UNC/Windows 语义兼容。 |
| 根内 dot segment：根 `/synthetic/work/repo`，候选 `/synthetic/work/repo\docs/./draft\../guide.md` | 组合入口先转换根和候选的分隔符，再复用 POSIX 相对化与段归一化，得到 `allow / within_repository_root`、`normalized_relative="docs/guide.md"`。 | 原始 `PurePosixPath.relative_to` 因 `repo\docs` 是单个普通段而抛出 `ValueError`；`PureWindowsPath` 虽可分段，仍不自动提供本实验的安全裁决。 | 七条边界中的允许案例已测试；原始纯路径观察为内联结果。`allow` 只允许当前词法实验继续处理，不是访问授权。 |
| 父目录逃逸、看似重入与相似前缀：七条 POSIX 根边界案例 | 未匹配前导 `..` 以 `reject / parent_directory_escape` 拒绝；先越界再看似重入仍拒绝。根外 `repo-other` 兄弟目录以 `outside_repository_root` 拒绝且相对路径为 `null`，根内同名普通目录仍可允许。 | 本主题没有对应 Windows drive 或 UNC 根边界预期；Pair 结果也未送入该入口。 | 七条案例为三条允许、四条拒绝，完整结果已测试。严格穿越历史与完整段包含是候选策略，不验证符号链接或真实目录身份。 |
| percent-encoding：有效 UTF-8、畸形 `%`、无效 UTF-8、编码分隔符 | 独立规范化器只替换已有反斜杠，不执行 percent-decoding，也不把 `%2F` 变成段结构。 | Pair 对 `caf%C3%A9.txt` 与 `café.txt` 返回等价；其余三类分别以 `malformed_percent_encoding`、`invalid_percent_utf8`、`encoded_separator` 拒绝并定位到左成员偏移 28、25、24。 | 四对 percent 案例已测试；只覆盖单次严格 UTF-8 解码，未验证双重编码、编码 dot segment、其他字符集或完整 URI 规则。 |
| Unicode normalization：NFC `café.txt` 对 NFD `café.txt`，以及 `①.txt` 对 `1.txt` | 独立规范化器逐字保留普通 Unicode、组合序列和重复 `//`，不生成 NFC 等价结果。 | Pair 使用 NFC，前一对为 `equivalent / canonical_match`，后一对为 `reject / canonical_mismatch`；NFC 不把 `①` 折叠为 `1`。 | 两对案例已测试；NFC 等价不是真实文件系统身份，NFKC 和平台特定 Unicode 行为未采用或未验证。 |
| 大小写：`Docs/Guide.md` 对 `docs/guide.md` 的统一反斜杠变体 | 独立规范化器保留大小写；`PurePosixPath` 比较为不等。 | `PureWindowsPath` 的词法比较折叠大小写；Pair 不折叠大小写，返回 `reject / canonical_mismatch`。 | 这是平台矩阵中的一次性候选扩展，不是新增命名夹具或持久化测试；真实卷配置和生产大小写策略未验证。 |
| 空串、长度与 NUL：空串、4096/4097 个 code point、含一个或三个 NUL 的输入 | 空串得到 `empty_path`；4096 通过当前规范化且诊断为空，4097 得到 `path_too_long`；NUL 分别得到偏移 11 或 0/12/18 的 `nul_character`。独立规范化器只主动检查空串和长度，不自动调用 NUL 诊断器。 | JSON/SARIF 端到端入口先诊断；有诊断时 `normalized_path=null`，无诊断时才规范化。 | 基础边界和诊断已测试；4096 是实验常量，偏移是 Python 字符串索引。空串和超长诊断短路，规范化与诊断仍不是统一通用验证入口。 |
| JSON/SARIF：三 NUL 输入与有效 Unicode/混合斜杠输入 | JSON 保留完整诊断、输入和规范化结果；有效输入得到 `共享/草稿//é/認証/🚀.md`，保留重复 `/` 和组合字符。 | SARIF 的 `ruleId`、`artifactLocation.uri`、`charOffset`、消息和顺序与 JSON 对应字段一致，规则表排序去重；有效输入的 `results` 为空。 | 两条案例已序列化后重新解析并测试；未做外部 schema、真实消费者、实际文件 URI 或编码坐标验证，也没有独立落盘的 `.sarif` 结果文件。 |
| 拒绝建议：三条父目录逃逸和一条相似前缀兄弟路径 | 原结果保持 `reject`，建议固定为 `kind="manual"`、`action="choose_path_within_repository_root"`、`replacement_path=null`。 | 仅用于对照的危险改写在当前纯词法检查器中得到 `allow`，但原型不会自动发出或应用这些改写。 | 四条完整结果及危险改写对照已测试；只约束当前原型输出，不验证外部消费者行为，也不构成自动修复或安全架构。 |

矩阵的直接来源为 `docs/research/spike-07-path-linter-portability/comparisons/混合斜杠规范化.md`、`docs/research/spike-07-path-linter-portability/comparisons/topic-04-platform-matrix.md`、`docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化.md` 及任务 4.11 至 4.17 的 findings。一次性探测和内联策略 B 没有因为本汇总而获得新的持久化覆盖。

## 输入与预期结果文件

下表列出本收口直接依赖的本地输入及预期结果载体；所有路径均相对仓库根目录。文件名中的“有效”“允许”或“等价”只描述合成契约，不表示真实文件系统或网络授权。

| 文件 | 内容与已观察结果范围 |
| --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json` | 六个相对、drive、UNC、Unicode 和重复分隔符输入及精确规范化预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-invalid.json` | 一个含 NUL 输入及精确拒绝原因。 |
| `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json` | 固定种子 `70411` 的 18 条 POSIX、Windows、UNC 变体及各自规范化预期；没有跨 family 等价或 linter 裁决。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-04-repository-boundary.json` | 七条同一 POSIX 根下的混合斜杠输入及完整 allow/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json` | 八对 percent、Unicode、separator 输入及完整 equivalent/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-04-safety-suggestions.json` | 四条拒绝路径、危险改写对照及人工建议完整预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-04-diagnostic-outputs.json` | 两条 JSON/SARIF 输入、规范化结果和规则/位置预期。 |
| `spikes/spike-07-path-linter-portability/benchmarks/混合斜杠规范化-results.json` | 任务 4.9 落盘的 10、100、1000 条规范化计数与结果摘要；不是性能报告。 |

## 结果证据与可重放输出

- `docs/research/spike-07-path-linter-portability/comparisons/混合斜杠规范化.md` 保存六例策略 A/B 对照和完整内联命令；B 没有独立持久化实现或测试。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-04-platform-matrix.md` 保存 POSIX/Windows 纯路径字段、规范化、根边界、Pair 和大小写候选扩展的矩阵及内联重放命令。
- `docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化-scale.md` 与上述结果 JSON 记录基础规范化三档计数：10 条为 8 changed/2 unchanged/13 replacements，100 条为 83/17/148，1000 条为 833/167/1498。
- `docs/research/spike-07-path-linter-portability/findings/topic-04-scale.md` 保存任务 4.15 的三档 linter 结果：10 条为 6 allow/4 reject，100 条为 50/50，1000 条为 500/500；理由计数为 `within_repository_root`、`parent_directory_escape` 和 `outside_repository_root`。生成器为 `spikes/spike-07-path-linter-portability/benchmarks/topic-04-scale.py`，CLI 输出聚合计数和完整结果 SHA-256，不落盘独立详细结果 JSON。
- `docs/research/spike-07-path-linter-portability/findings/topic-04-safety-suggestions.md` 保存四条拒绝结果只提供人工建议的观察：`replacement_path=null`，结果中不发出会被当前词法检查器允许的危险改写。
- `docs/research/spike-07-path-linter-portability/findings/topic-04-diagnostic-outputs.md` 保存 JSON/SARIF 对照。文本由 `spikes/spike-07-path-linter-portability/src/topic_04_diagnostic_outputs.py` 在测试中生成并重新解析；本主题没有引用未落盘的独立 `.sarif` 文件。
- 行为断言位于 `spikes/spike-07-path-linter-portability/tests/`；完整测试既读取上述夹具，也检查基础规模、mutation 和根边界规模的独立进程输出一致性。

## 观察结果

1. 在当前窄输入域内，混合斜杠逐字符规范化、实验诊断、严格 POSIX 根边界、Pair 规范化、安全建议和诊断输出都有固定合成案例支持；这些入口仍是分离或局部组合的实验，不是统一生产 linter。
2. 独立规范化器允许转换单路径混合分隔符，Pair 却拒绝同类输入；任务 4.12 的边界入口采用先转换再检查的顺序。该差异仍是 U01，完整测试通过不表示策略冲突已解决。
3. Windows drive 与 UNC 形态只有词法转换、mutation 和纯路径字段证据；本主题没有为它们建立统一仓库边界裁决。POSIX `//`、Windows UNC anchor 和 Pair canonical 是不同输出契约。
4. 固定规模计数、mutation 哈希及重复进程输出支持当前环境中的确定性复核，不支持真实样本代表性、性能、扩展性或安全性结论。
5. 本任务从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，得到 `Ran 94 tests in 1.083s` 和 `OK`，列出的 94 项测试全部为 `ok`。耗时仅是本次环境观察，不是固定验收值。
6. 本任务实际核对上表八份 JSON 输入/结果均存在且可由 Python 标准库解析，复现清单中的 `test -f` 路径也均存在。文件齐全不等于契约外输入、真实文件系统行为或未实现的组合链路已验证。

## 限制

- 所有新增行为证据均来自本地合成字符串；没有真实项目路径分布、真实 Windows/macOS/Linux 文件系统、Windows 实机、网络共享、凭据、权限、符号链接、重解析点、挂载点、短文件名或文件存在性验证。
- 真实 POSIX 文件名中的反斜杠可以是普通字符；独立规范化器把它转换为 `/` 可能改变名称含义。本实验只适用于显式把两种字符都视为分隔符的候选模型。
- 独立规范化器不是完整 POSIX、Windows 或 UNC 语法验证器；规范化与诊断没有组成统一通用入口。NUL、device/extended path、ADS、保留名称、末尾点/空格和其他契约外输入不能从本矩阵推得完整稳定行为。
- 4096 code point 上限、严格越界后重入拒绝、Pair 的单次 UTF-8 percent decode/NFC/分隔符规则，以及所有诊断、建议和输出字段都是候选实验约定。
- 七条主根边界只覆盖同一 POSIX 根；drive-relative、有 root 无 drive、Windows drive 和 UNC 根没有本主题统一边界矩阵。Pair 尚未与独立规范化器、诊断或根边界组成完整调用链。
- percent-encoding 和 Unicode Pair 案例不覆盖双重编码、编码 dot segment、其他字符集、完整 URI 规则、NFKC、大小写折叠或真实跨平台碰撞；错误位置和转换后位置的通用重映射未验证。
- JSON/SARIF 只覆盖两个输入；`path` 到 `artifactLocation.uri`、Python 字符串 `offset` 到 `charOffset` 的直接映射未经过外部 schema、真实消费者或编码坐标验证。
- 安全测试只证明原型返回的建议不含自动替换路径，不验证外部调用方、编辑器或未来修复器不会自行计算并应用危险改写。
- 规模计数与哈希可重复不构成性能或安全证明；本任务没有设置性能门槛，也没有跨 Python 版本或跨操作系统重放证明。

## 未验证假设

- **H01：** 假设以 `/` 为统一输出、逐字符替换且保持等长、确定和幂等，足以隔离最小混合斜杠实验；真实 POSIX 反斜杠文件名、Windows 输入接受策略及长期 canonical 契约尚未验证。
- **H02：** 假设空串/长度异常、结构化 NUL 诊断、Python 字符串偏移和当前排序足以支持本 Spike 审阅；生产限制、统一入口、坐标单位和跨工具兼容性未验证。
- **H03：** 假设“先规范化根和候选，再复用 POSIX 根边界”适合作为局部组合实验；其平台适用范围、调用方预期、原始位置映射和严格穿越历史策略均未批准。
- **H04：** 假设 Pair 的 percent-decoding、mixed-separator 检查、NFC 和分隔符统一可作为独立横切层；它与独立规范化器、诊断和根边界的组合顺序、冲突处理及适用范围尚未验证。
- **H05：** 假设当前固定样本、mutation 和规模模板足以暴露本主题最小边界；样本代表性、故障发现能力及生产默认策略未验证。
- **H06：** 假设当前结果字段、人工建议、规模摘要和 JSON/SARIF 映射足够支持审阅；真实消费者、长期 schema、URI/坐标语义和兼容需求未验证。

## 未决项

- **U01：归一化与混合拒绝的责任归属。** 单路径混合分隔符应由独立词法层归一化，还是由 Pair 或其他调用层以 `mixed_separator` 拒绝，以及各入口如何组合，仍未决定。
- **U02：输入验证与处理顺序。** 规范化、诊断、Pair、percent decode、Unicode normalization、平台识别和根边界的先后顺序、异常输入行为及原始位置映射尚未验证或批准。
- **U03：平台与仓库边界。** Windows drive、UNC、大小写、真实目录身份及外部文件系统语义需要哪些独立策略，没有因本矩阵而确定。
- **U04：长期输出与修复契约。** 当前诊断码、坐标、JSON/SARIF 字段、人工建议和规模摘要是否可复用，仍需消费者验证和独立决策。

## 复现命令与文件验收

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/topic-04-scale.py

test -f spikes/spike-02-path-linter/tests/test_fixtures.py
test -f spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-invalid.json
test -f spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-04-repository-boundary.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-04-safety-suggestions.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-04-diagnostic-outputs.json
test -f spikes/spike-07-path-linter-portability/benchmarks/混合斜杠规范化-results.json
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_混合斜杠规范化.py
test -f spikes/spike-07-path-linter-portability/benchmarks/topic-04-scale.py
test -f spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py
test -f spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py
test -f spikes/spike-07-path-linter-portability/src/topic_04_mutations.py
test -f spikes/spike-07-path-linter-portability/src/topic_04_repository_boundary.py
test -f spikes/spike-07-path-linter-portability/src/topic_04_safety_suggestions.py
test -f spikes/spike-07-path-linter-portability/src/topic_04_diagnostic_outputs.py
test -f docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md
test -f docs/research/spike-07-path-linter-portability/comparisons/混合斜杠规范化.md
test -f docs/research/spike-07-path-linter-portability/comparisons/topic-04-platform-matrix.md
test -f docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化.md
test -f docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化-diagnostics.md
test -f docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-mutations.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-repository-boundary.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-pairwise-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-safety-suggestions.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-diagnostic-outputs.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-04-closure.md
```

验收要求为全部 `test -f` 退出码为 `0`，八份 JSON 输入/结果可由标准库解析，并且本次完整测试汇总为 `Ran 94 tests` 和 `OK`；不要求固定耗时。规模脚本用于重放既有计数，不属于本任务新增性能门槛。上述命令只读取本地文件、运行本地 Python 标准库代码，不调用外部模型、付费 API 或公网服务。
