# Topic 05：兼容矩阵与边界收口

本文只汇总 Spike-07 任务 5.1 至 5.17 已有的可替换 Phase-0 证据，并记录任务 5.18 的复验结果。这里的“兼容”仅指本地原型或 Python 纯路径对象对固定合成字符串的观察，不是已批准的 Specry 架构、生产 API、完整 URI/RFC 3986 符合性结论、真实文件系统契约、路径身份规则或仓库安全策略。

## 证据分层

- **仓库观察**：`docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md` 记录既有 Pair 私有 `_canonicalize` 已采用严格 `%HH` 扫描、字节来源映射、编码 `/` 与 `\` 拒绝和严格 UTF-8 单次解码；既有 Spike-05 材料则记录 Phase-0 语义路径与 Spike-02 尚无共同解析、转义或归一化协议。这些来源支持隔离验证，不证明已有独立 URL 解码 API 或跨 Spike 协议。
- **持久化合成实验**：五个基础成功输入、一个基础无效输入、结构化诊断、空串/长度/Unicode 边界、15 条 mutation、七条 POSIX 根边界、八对 Pair、四条安全建议、两条 JSON/SARIF 和两组三档规模结果均有本地命名输入或测试断言。`decoded`、`allow`、`equivalent` 和空诊断列表只属于各自实验契约。
- **一次性或内联观察**：策略 B 的“拒绝残余 `%HH`”、`PurePosixPath`/`PureWindowsPath` 字段与比较、未解码候选直接送入 POSIX 边界的对照，以及大小写候选扩展来自比较文档中的内联命令，没有因此获得独立持久化测试。完整套件通过不回写扩大这些观察的证据范围。
- **候选预期与未决规则**：单次解码与残余 escape 拒绝仍并存；独立解码器、诊断函数、Pair、Unicode normalization、mixed-separator 处理、dot-segment 归一化、平台识别和仓库边界的组合责任、顺序及原始位置映射均未批准。

## 兼容矩阵

| 语义轴与固定输入 | 独立解码或组合入口观察 | POSIX/Windows/Pair/输出对照 | 证据状态与边界 |
| --- | --- | --- | --- |
| UTF-8、空格与字面 `+`：`docs/caf%C3%A9.txt`、`docs/a+b%20c.txt`、`共享/café.txt` | 分别得到 `docs/café.txt`、`docs/a+b c.txt` 和原样 Unicode；连续 escape 共同组成 UTF-8 字符，原始 `+` 不按 form encoding 转为空格。 | 两种纯路径对象不会自动把 `%C3%A9` 变为 `é`；Pair 对 `caf%C3%A9.txt` 与 `café.txt` 主动解码后返回 `equivalent / canonical_match`。 | 三个基础案例及对应 Pair 已测试；纯路径字段为内联观察。成功解码或 Pair 等价不证明 URL 有效、真实文件身份或仓库许可。 |
| 编码 dot segment：`docs/%2E%2E/guide.md` | 独立解码只返回 `docs/../guide.md`，不消解或允许 `..`；交给独立 POSIX dot-segment 函数的内联对照得到 `guide.md`。 | 原始纯路径段名为 `%2E%2E`，解码后才显示为 `..`；纯路径构造本身不提供本实验的归一化或安全裁决。 | 基础解码已测试；后续归一化和纯路径字段为内联观察。三个结果属于不同处理层。 |
| 双编码外形：`docs/%252Fguide.md` 与 `docs/%2525.txt` | 策略 A 只扫描原始输入，分别返回 `docs/%2Fguide.md` 和 `docs/%25.txt`，不再次解码或拒绝残余 `%HH`。 | 内联策略 B 在 A 成功后拒绝两例，位置均为解码结果 `decoded_path[5]`；它不区分分隔符与字面百分号内容。 | A 的前一例有持久化测试，后一例及 B 只有十例内联比较。B 的异常文本和解码后坐标不是稳定诊断，U01 未解决。 |
| 畸形 escape、无效 UTF-8、编码分隔符：`docs/bad%2.txt`、`docs/%FF.txt`、`docs%2Fguide.md`、`docs%5cguide.md` | 分别以 `malformed_percent_encoding / 8`、`invalid_percent_utf8 / 5`、`encoded_separator / 4`、`encoded_separator / 4` 拒绝，不返回部分 decoded。 | Pair 对对应三类边界分别定位到 `left[28]`、`left[25]`、`left[24]`；纯路径对象对未解码的 `%2F`/`%5c` 不自动分段。 | 独立拒绝及 Pair 已测试；纯路径观察为内联结果。共同拒绝是候选词法策略，不是完整 URL 保留字符或平台安全规则。 |
| 多诊断、空串与长度：`docs%2Fbad%2.txt%5c`、空串、4096/4097 个 code point | 多诊断依次得到偏移 4、10、16 的 `encoded_separator`、`malformed_percent_encoding`、`encoded_separator`；空串得到 `empty_path / 0`，4096 通过当前边界，4097 得到 `path_too_long / 4096`。 | 解码函数首错即抛出，诊断函数可聚合部分词法错误；词法诊断抑制 UTF-8 级联诊断，空串和超长诊断短路。 | 精确结果、重复调用和排序已测试。4096 是实验常量，偏移是原始 Python 字符串索引；两个入口尚未统一。 |
| Unicode 边界：`共享/e%CC%81/%F0%9F%93%81/認証/🚀` | 输出 `共享/é/📁/認証/🚀`，保留 `e` 加组合 acute accent 的两个 code point，不执行 NFC。 | Pair 对 NFC `café.txt` 与 NFD `café.txt` 返回等价，但对 `①.txt` 与 `1.txt` 返回 `reject / canonical_mismatch`；NFC 不是 NFKC。 | 独立 Unicode 边界及两对 Pair 已测试。不证明 macOS、Windows、Linux 的真实名称等价或碰撞行为。 |
| mutation：固定种子 `70511` | POSIX、Windows、UNC 各五条，共 15 条；只在受保护前缀之后把一个非 escape ASCII 字母改为 `%HH`，并逐例验证 `base_path` 与 `path` 的单次解码均等于 `expected_decoded`。 | 三类模板分别使用 `/`、`C:\repo\`、`\\server\share\repo\` 前缀；来源 ID 只用于溯源和唯一性，不产生跨 family 等价、诊断或 allow/reject。 | 生成、精确解码、溯源及独立进程字节一致已测试；不证明真实平台分布、跨 Python 版本稳定性或 UNC/Windows 语义兼容。 |
| 平台 anchor：三个 family 的 UTF-8 mutation | 解码只改变文件名中的 escape，不统一路径 anchor。 | 内联纯路径观察显示：前导 `/` 在 POSIX 为绝对，在 Windows 为无 drive 的 root 且非绝对；`C:\...` 仅由 Windows 纯路径识别 drive/root；UNC 仅由 Windows 纯路径识别 server/share anchor，POSIX 保留反斜杠为普通字符。 | 15 条解码已测试，anchor 字段为一次性探测。没有 Windows drive、drive-relative 或 UNC 的主题 5 仓库边界裁决，也没有 SMB 或真实文件身份验证。 |
| POSIX 根内 dot segment：根 `/synthetic/work/repo`，候选 `.../docs/%2E/draft/%2E%2E/guide.md` | 组合入口先分别解码根和候选，再复用 POSIX 相对化与段归一化，得到 `allow / within_repository_root`、`normalized_relative="docs/guide.md"`。 | 未解码候选直接交给原 POSIX 边界的内联对照也得到 `allow`，但相对结果保留 `%2E`/`%2E%2E`；相同 decision 不表示处理链语义相同。 | 七条边界中的允许案例已测试；直接边界对照只有内联观察。`allow` 只允许当前词法实验继续处理，不是访问授权。 |
| 父目录逃逸、看似重入与相似前缀：七条 POSIX 根边界案例 | 解码后的未匹配前导 `..` 以 `reject / parent_directory_escape` 拒绝；先越界再看似重入仍拒绝。根外 `repo-other` 兄弟目录以 `outside_repository_root` 拒绝且相对路径为 `null`，根内同名普通目录仍可允许。 | 未解码的前导 `%2E%2E` 在内联直接边界对照中曾被当作普通段而允许；编码相似前缀兄弟路径在两种对照中均拒绝。 | 七条案例为三条允许、四条拒绝，完整结果已测试。严格穿越历史与完整段包含是候选策略，不验证符号链接或真实目录身份。 |
| 分隔符与大小写：统一 `\` 对统一 `/`、单路径混用、`%44ocs/Guide.md` 对 `docs/guide.md` | 独立解码器保留原始分隔符与大小写，不生成 Pair canonical。 | Pair 对统一分隔符返回等价，对单路径混用以 `mixed_separator / left[30]` 拒绝；大小写候选扩展返回 `canonical_mismatch`。内联纯路径比较中 POSIX 区分大小写，Windows 词法比较折叠大小写。 | 两对 separator Pair 已测试；大小写扩展及纯路径比较只有内联观察。Pair 尚未与独立解码器或根边界集成，真实卷配置未验证。 |
| 拒绝建议：三条父目录逃逸和一条相似前缀兄弟路径 | 原结果保持 `reject`，建议固定为 `kind="manual"`、`action="choose_path_within_repository_root"`、`replacement_path=null`。 | 仅用于对照的危险改写在当前纯词法检查器中得到 `allow`，但原型不会自动发出或应用这些改写。 | 四条完整结果及危险改写对照已测试；只约束当前原型输出，不验证外部消费者行为，也不构成自动修复或安全架构。 |
| JSON/SARIF：三诊断输入与有效 Unicode/percent 输入 | JSON 保留完整诊断、输入和解码结果；有诊断时 `decoded_path=null`，有效输入保留组合字符并得到 `📁`。 | SARIF 的 `ruleId`、`artifactLocation.uri`、`charOffset`、消息和顺序与 JSON 对应字段一致，规则表排序去重；有效输入的 `results` 为空。 | 两条案例已序列化后重新解析并测试；未做外部 schema、真实消费者、实际文件 URI 或编码坐标验证，也没有独立落盘的 `.sarif` 结果文件。 |

矩阵的直接来源为 `docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md`、`docs/research/spike-07-path-linter-portability/comparisons/topic-05-platform-matrix.md`、`docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略.md` 及任务 5.11 至 5.17 的 findings。一次性探测和内联策略 B 没有因为本汇总而获得新的持久化覆盖。

## 输入与预期结果文件

下表列出本收口直接依赖的本地输入及预期结果载体；所有路径均相对仓库根目录。文件名中的“有效”“允许”或“等价”只描述合成契约，不表示真实 URL、文件系统或网络授权。

| 文件 | 内容与已观察结果范围 |
| --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json` | 五个 UTF-8、字面 `+`、Unicode、编码 dot segment 和双编码外形输入及精确单次解码预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json` | 一个畸形 `%` 输入及精确拒绝原因。 |
| `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json` | 固定种子 `70511` 的 15 条 POSIX、Windows、UNC 变体及各自解码预期；没有跨 family 等价或 linter 裁决。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json` | 七条同一 POSIX 根下的 percent-encoded 输入及完整 allow/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-05-pairwise-boundaries.json` | 八对 percent、Unicode、separator 输入及完整 equivalent/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-05-safety-suggestions.json` | 四条拒绝路径、危险改写对照及人工建议完整预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-05-diagnostic-outputs.json` | 两条 JSON/SARIF 输入、解码结果和规则/位置预期。 |
| `spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json` | 任务 5.9 落盘的 10、100、1000 条解码计数与结果摘要；不是性能报告。 |

## 结果证据与可重放输出

- `docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md` 保存十例策略 A/B 对照和完整内联命令；B 没有独立持久化实现或测试。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-05-platform-matrix.md` 保存 POSIX/Windows 纯路径字段、独立解码、直接与组合根边界、Pair 和大小写候选扩展的矩阵及内联重放命令。
- `docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略-scale.md` 与上述结果 JSON 记录基础解码三档计数：10 条为 8 changed/2 unchanged/17 escapes，100 条为 83/17/197，1000 条为 833/167/1997。
- `docs/research/spike-07-path-linter-portability/findings/topic-05-scale.md` 保存任务 5.15 的三档 linter 结果：10 条为 6 allow/4 reject，100 条为 50/50，1000 条为 500/500；理由计数为 `within_repository_root`、`parent_directory_escape` 和 `outside_repository_root`。生成器为 `spikes/spike-07-path-linter-portability/benchmarks/topic-05-scale.py`，CLI 输出聚合计数和完整结果 SHA-256，不落盘独立详细结果 JSON。
- `docs/research/spike-07-path-linter-portability/findings/topic-05-safety-suggestions.md` 保存四条拒绝结果只提供人工建议的观察：`replacement_path=null`，结果中不发出会被当前词法检查器允许的危险改写。
- `docs/research/spike-07-path-linter-portability/findings/topic-05-diagnostic-outputs.md` 保存 JSON/SARIF 对照。文本由 `spikes/spike-07-path-linter-portability/src/topic_05_diagnostic_outputs.py` 在测试中生成并重新解析；本主题没有引用未落盘的独立 `.sarif` 文件。
- 行为断言位于 `spikes/spike-07-path-linter-portability/tests/`；完整测试既读取上述夹具，也检查基础规模、mutation 和根边界规模的独立进程输出一致性。

## 观察结果

1. 在当前窄输入域内，单次严格 UTF-8 percent decode、实验诊断、严格 POSIX 根边界、Pair 规范化、安全建议和诊断输出都有固定合成案例支持；这些入口仍是分离或局部组合的实验，不是统一生产 linter。
2. 独立解码器保留残余 `%HH`、Unicode 组合序列和 mixed separator，Pair 则有自己的 NFC 与分隔符规则，内联策略 B 又额外拒绝残余 `%HH`。这些差异仍是未决契约，完整测试通过不表示策略冲突已解决。
3. Windows drive 与 UNC 形态只有解码、mutation 和纯路径字段证据；本主题没有为它们建立统一仓库边界裁决。POSIX 根组合入口的 `allow` 不能推广为 Windows/UNC 结果。
4. 固定规模计数、mutation 哈希及重复进程输出支持当前环境中的确定性复核，不支持真实样本代表性、性能、扩展性或安全性结论。
5. 本任务从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，得到 `Ran 120 tests in 1.508s` 和 `OK`，列出的 120 项测试全部为 `ok`。耗时仅是本次环境观察，不是固定验收值。
6. 本任务实际核对上表八份 JSON 输入/结果均存在且可由 Python 标准库解析，复现清单中的 `test -f` 路径也均存在。文件齐全不等于契约外输入、真实文件系统行为或未实现的组合链路已验证。

## 限制

- 所有新增行为证据均来自本地合成字符串；没有真实项目路径分布、真实 Windows/macOS/Linux 文件系统、Windows 实机、网络共享、凭据、权限、符号链接、重解析点、挂载点、短文件名或文件存在性验证。
- 独立解码器不是完整 URL 或平台路径解析器；不处理 scheme、authority、query、fragment、form `+`、NUL、非字符串、unpaired surrogate、其他字符集、全部保留字符或完整控制字符策略。编码分隔符拒绝只覆盖 `%2F` 与 `%5C` 的十六进制大小写形式。
- 4096 code point 上限、严格 UTF-8、单次解码、严格越界后重入拒绝、Pair 的 NFC/分隔符规则，以及所有诊断、建议和输出字段都是候选实验约定。
- 解码与诊断是不同入口，首错、聚合、级联抑制和边界短路并不一致；偏移是 Python 字符串索引，转换后位置、UTF-8 字节、UTF-16 code unit、行列号及显示列的通用映射未验证。
- 七条主根边界只覆盖同一 POSIX 根且全部能成功解码；根自身编码、解码失败与边界诊断的组合、drive-relative、有 root 无 drive、Windows drive 和 UNC 根没有本主题统一边界矩阵。
- Pair 尚未与独立解码器、诊断或根边界组成完整调用链；双重编码、编码 anchor、其他字符集、大小写折叠、真实跨平台碰撞和各阶段冲突处理未覆盖。
- JSON/SARIF 只覆盖两个输入；`path` 到 `artifactLocation.uri`、Python 字符串 `offset` 到 `charOffset` 的直接映射未经过外部 schema、真实消费者或编码坐标验证。
- 安全测试只证明原型返回的建议不含自动替换路径，不验证外部调用方、编辑器或未来修复器不会自行计算并应用危险改写。
- 规模计数与哈希可重复不构成性能或安全证明；本任务没有设置性能门槛，也没有跨 Python 版本或跨操作系统重放证明。

## 未验证假设

- **H01：** 假设严格 UTF-8、普通字符与 escape 共用字节序列、无回退解码，足以隔离最小 percent decode 实验；真实 URL 上下文、字符集和错误恢复需求尚未验证。
- **H02：** 假设拒绝编码 `/` 与 `\`、但不同时裁决其他解码后路径语义，有助于隔离本主题；长期安全收益、兼容成本及责任归属尚未验证。
- **H03：** 假设非空输入、4096 个原始 code point、当前结构化诊断和原始 `%` 定位足以支持本 Spike 审阅；生产限制、统一入口、聚合策略、坐标单位和跨工具兼容性未验证。
- **H04：** 假设“先分别解码根和候选，再复用 POSIX 根边界”适合作为局部组合实验；其平台适用范围、调用方预期、原始位置映射和严格穿越历史策略均未批准。
- **H05：** 假设 Pair 的 percent-decoding、NFC 和分隔符规则可作为独立横切层；它与独立解码器、诊断和根边界的组合顺序、冲突处理及适用范围尚未验证。
- **H06：** 假设当前固定样本、mutation、规模模板、人工建议和 JSON/SARIF 映射足够支持审阅；样本代表性、真实消费者、长期 schema、URI/坐标语义和兼容需求未验证。

## 未决项

- **U01：残余 escape 与双编码检测责任。** 一次解码后仍呈 `%HH` 外形的文本应保留、全部拒绝还是按后续语义分类，以及如何避免不同调用方重复解码，仍未决定。
- **U02：输入验证与处理顺序。** percent decode、Unicode normalization、mixed-separator 处理、dot-segment 归一化、平台 anchor 识别和根边界的先后顺序、异常输入行为及原始位置映射尚未验证或批准。
- **U03：URL 与路径输入域。** 完整 URL 上下文、query/form、其他保留字符、NUL、非字符串、unpaired surrogate、其他字符集和合法字面 `%` 内容需要何种策略，超出当前证据。
- **U04：长期诊断与输出契约。** 解码/诊断入口、首错与聚合、JSON/SARIF 字段、URI/坐标、安全建议和规模摘要是否可复用，仍需消费者验证和独立决策。
- **U05：平台与仓库边界。** Windows drive、UNC、大小写、真实目录身份及外部文件系统语义需要哪些独立策略，没有因本矩阵而确定。

## 复现命令与文件验收

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/topic-05-scale.py

python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-pairwise-boundaries.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-safety-suggestions.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-diagnostic-outputs.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json > /dev/null

test -f spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json
test -f spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-05-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-05-safety-suggestions.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-05-diagnostic-outputs.json
test -f spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/benchmarks/topic-05-scale.py
test -f spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py
test -f spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py
test -f spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py
test -f spikes/spike-07-path-linter-portability/src/topic_05_mutations.py
test -f spikes/spike-07-path-linter-portability/src/topic_05_repository_boundary.py
test -f spikes/spike-07-path-linter-portability/src/topic_05_safety_suggestions.py
test -f spikes/spike-07-path-linter-portability/src/topic_05_diagnostic_outputs.py
test -f docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md
test -f docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md
test -f docs/research/spike-07-path-linter-portability/comparisons/topic-05-platform-matrix.md
test -f docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略.md
test -f docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略-diagnostics.md
test -f docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-mutations.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-repository-boundary.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-pairwise-boundaries.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-safety-suggestions.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-diagnostic-outputs.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-05-closure.md
```

验收要求为全部 `test -f` 退出码为 `0`，八份 JSON 输入/结果可由标准库解析，并且本次完整测试汇总为 `Ran 120 tests` 和 `OK`；不要求固定耗时。规模脚本用于重放既有计数，不属于本任务新增性能门槛。上述命令只读取本地文件、运行本地 Python 标准库代码，不调用外部模型、付费 API 或公网服务。
