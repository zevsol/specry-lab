# Topic 01：兼容矩阵与边界收口

本文只汇总 Spike-07 任务 1.1 至 1.17 的可替换 Phase-0 证据，并记录任务 1.18 的复验结果。这里的“兼容”仅指某个本地原型或 Python 纯路径对象对固定合成字符串的观察，不是已批准的 Specry 架构、生产 API、跨平台文件系统契约或仓库安全策略。

## 证据分层

- **仓库观察**：`docs/research/spike-07-path-linter-portability/topics/posix-dot-segment-归一化.md` 记录既有 Spike-02 只接受窄的相对 POSIX 夹具，且没有独立的 dot-segment 消解算法；这不证明既有 linter 已支持本主题。
- **合成实验观察**：下表标为“已测试”的行为由本地命名夹具和 `unittest` 精确断言支持；标为“纯路径探测”的行为来自任务 1.14 的一次性内联命令，不是持久化 Windows linter 测试。
- **候选预期**：Windows/UNC 的 anchor 保留、同构 dot-segment 处理和边界拒绝仍只是后续实验需要区分的语义，不是现有实现结果。

## 兼容矩阵

| 语义轴与固定输入 | POSIX 原型或纯路径观察 | Windows/UNC 观察 | Pair 或其他候选层 | 证据状态与边界 |
| --- | --- | --- | --- | --- |
| 分隔符：`docs/guide.md` 对 `docs\guide.md` | `PurePosixPath` 比较为不等；`diagnose_posix_path` 对反斜杠在 `offset = 4` 给出 `backslash_not_allowed`。 | `PureWindowsPath` 把两种分隔符解析为相等；这只是词法比较。 | 对各自分隔符统一的输入，`compare_path_pair` 返回 `equivalent / canonical_match`；单路径内混用如 `docs\draft/guide.md` 返回 `reject / mixed_separator`。 | POSIX 诊断和 Pair 已测试；Windows 为纯路径探测。三者是不同契约，不能相互冒充真实 OS 行为。 |
| dot segment：`capabilities/en/../ja/認証` 与 `C:\repo\capabilities\en\..\ja\認証` | POSIX 精确得到 `capabilities/ja/認証`；六个基础案例均验证精确输出和幂等性。 | `PureWindowsPath` 保留 `..`；原始 Windows 字符串直接交给 POSIX 归一化器会原样返回，因为没有按 `\` 分段。UNC 只有 mutation 字符串。 | 没有 Windows/UNC 归一化器；“保留 anchor 后采用同构段规则”仍是候选预期。 | POSIX 已测试；Windows 为纯路径探测；UNC 未实现语义处理。原样返回不表示通过 POSIX 诊断。 |
| drive、root 与 UNC anchor：`C:\repo\docs`、`C:repo\docs`、`\repo\docs`、`\\server\share\repo\docs` | POSIX 原型只识别以 `/` 开头的绝对 POSIX 路径，没有 drive 或 UNC 字段。 | 纯路径探测依次区分 drive-absolute、drive-relative、有 root 无 drive，以及 `\\server\share\` anchor；server/share 不应被当成普通可抵消段。 | 没有统一入口把这些类别映射为 allow/reject。 | 仅纯路径探测和候选解析边界；没有 Windows/UNC linter 结果或稳定诊断。 |
| 仓库根与父目录穿越：根 `/synthetic/work/repo`，候选 `docs/../../outside.md` 的绝对形式 | 七条命名案例精确验证：根内可抵消路径允许；未匹配前导 `..` 以 `parent_directory_escape` 拒绝；先越界再看似重入也拒绝。 | `PureWindowsPath` 保留 `..`，没有仓库边界裁决。UNC 同样没有裁决。 | 当前 `classify_repository_path` 固定使用 `PurePosixPath`，不能复用为 Windows/UNC 结论。 | 仅绝对 POSIX 严格词法策略已测试；allow 不是文件访问授权。 |
| 相似前缀：`repo-other` 对根名 `repo` | `/synthetic/work/repo-other/secret.md` 以 `outside_repository_root` 拒绝，`normalized_relative = null`；测试同时确认字符串 `startswith` 为真。 | 一次性探测中，`PureWindowsPath(r"C:\repo-other\secret.md").relative_to(r"C:\repo")` 抛出 `ValueError`。 | 使用完整路径段比较，而非字符串前缀，是本实验的候选边界规则。 | POSIX 已测试；Windows 仅纯路径探测；未验证真实目录身份、符号链接或重解析点。 |
| 大小写：`Docs/Guide.md` 对 `docs/guide.md` | `PurePosixPath` 比较为不等。 | `PureWindowsPath` 的词法相等性折叠大小写。 | Pair 不做大小写折叠，对 Windows 输入对返回 `reject / canonical_mismatch`。 | Pair 已测试，纯路径差异来自一次性探测；真实文件系统是否区分大小写未验证。 |
| percent-encoding：`docs/caf%C3%A9.txt` 对 `docs/café.txt` | 原 POSIX 归一化器保留 `%` 字面量，不执行 percent-decoding。 | 没有平台原生等价结论。 | Pair 严格 UTF-8 解码后返回等价；畸形 `%`、无效 UTF-8 及编码 `/`、`\` 分别以稳定理由拒绝。 | 八对 Pair 案例已测试；不覆盖双重编码、编码 dot segment 或完整 URI 规则。 |
| Unicode normalization：NFC `docs/café.txt` 对 NFD `docs/café.txt` | 原 POSIX 归一化器逐字保留普通 Unicode 段；纯 POSIX 路径对象不做 NFC 等价。 | `PureWindowsPath` 的该 NFC/NFD 对也比较为不等。 | Pair 使用 NFC，返回 `equivalent / canonical_match`；`①` 与 `1` 不因 NFC 折叠，返回 canonical mismatch。 | Pair 已测试；NFC 等价不是任何真实文件系统的文件身份结论，NFKC 和大小写折叠未采用。 |
| 空串与长度：空串、4096/4097 个 code point | 空串得到 `empty_path`；4096 通过，4097 得到 `path_too_long`。归一化器对空串和超长输入抛出精确 `ValueError`。 | 未验证对应 Windows/UNC 边界。 | 4096 是本 Spike 的实验常量，offset 使用 Python 字符串索引。 | POSIX 已测试；不是 `PATH_MAX`、UTF-8 字节限制或生产配置。 |
| JSON/SARIF：`/a\b\c` 与有效 Unicode/dot-segment 输入 | 无诊断时才归一化；有诊断时 `normalized_path = null`。 | 未覆盖其他平台输出。 | 两个案例中，JSON `code/path/offset` 与 SARIF `ruleId/artifactLocation.uri/charOffset`、消息和顺序一致；规则表排序去重。 | 已测试序列化后重新解析的结果；未做外部 SARIF schema 或消费工具验证。 |

矩阵的直接来源为 `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md`、`docs/research/spike-07-path-linter-portability/findings/posix-dot-segment-归一化.md` 和 `docs/research/spike-07-path-linter-portability/findings/topic-01-diagnostic-outputs.md`。其中一次性纯路径探测没有因为本汇总而获得新的测试覆盖。

## 输入与预期结果文件

下表列出本收口直接依赖的本地输入及预期结果载体；所有路径均相对仓库根目录。

| 文件 | 内容与已观察结果范围 |
| --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json` | 六个 POSIX 输入及 `expected_normalized`。 |
| `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json` | 一个绝对 POSIX 输入及精确拒绝原因。 |
| `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json` | 固定种子 `70111` 的 18 条变体，POSIX、Windows、UNC 各六条；只有生成与溯源预期，没有平台 linter 结果。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json` | 七个绝对 POSIX 根边界输入及完整 allow/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json` | 八对 percent、Unicode、separator 输入及完整 equivalent/reject 预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-safety-suggestions.json` | 四条拒绝路径、危险改写对照及人工建议完整预期。 |
| `spikes/spike-07-path-linter-portability/fixtures/topic-01-diagnostic-outputs.json` | 两条诊断输出输入、归一化结果和规则/位置预期。 |

## 结果证据与可重放输出

- `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md` 保存 POSIX/Windows 一次性纯路径探测的矩阵和完整内联重放命令。
- `docs/research/spike-07-path-linter-portability/findings/topic-01-scale.md` 保存 10、100、1000 路径的结果计数与摘要；对应生成器为 `spikes/spike-07-path-linter-portability/benchmarks/topic-01-scale.py`。既有观察分别为 6/4、50/50、500/500 个 allow/reject，这些比例只来自固定合成模板。
- `docs/research/spike-07-path-linter-portability/findings/topic-01-safety-suggestions.md` 保存拒绝结果只提供人工建议的观察：`replacement_path = null`，结果中不发出会被当前词法检查器允许的危险改写。
- `docs/research/spike-07-path-linter-portability/findings/topic-01-diagnostic-outputs.md` 保存 JSON/SARIF 对照。JSON/SARIF 文本由 `spikes/spike-07-path-linter-portability/src/topic_01_diagnostic_outputs.py` 在测试中生成并重新解析；本主题没有引用未落盘的独立 `.sarif` 文件。
- 行为断言位于 `spikes/spike-07-path-linter-portability/tests/`；完整测试既读取上述夹具，也检查 mutation 与规模命令的独立进程输出一致性。

## 观察结果

1. 在当前窄输入域内，POSIX dot-segment 归一化、严格根边界、Pair 规范化、安全建议和诊断输出都有固定合成案例支持；这些入口仍是分离实验，不是统一生产 linter。
2. Windows/UNC mutation corpus 的可重复生成不等于 Windows/UNC 语义兼容。现有 Windows 证据主要是 `PureWindowsPath` 词法观察，UNC 证据主要是模板和 anchor 探测。
3. `normalized_relative`、Pair canonical 值和 JSON/SARIF 输出使“词法转换结果”与“allow/reject 或 equivalent/reject 判定”可分别审阅；任一结果都不是真实文件系统授权。
4. 本任务从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，得到 `Ran 22 tests in 0.284s` 和 `OK`，列出的 22 项测试全部为 `ok`。耗时仅是本次环境观察，不是固定验收值。

## 限制

- 所有新增行为证据均来自本地合成字符串；没有真实项目路径分布、真实 Windows/macOS/Linux 文件系统、符号链接、重解析点、挂载点、权限或文件存在性验证。
- POSIX 原型的 4096 code point 上限、严格越界后重入拒绝、Pair 的单次 UTF-8 percent decode/NFC/分隔符规则，以及所有诊断字段都是候选实验约定。
- 未覆盖空段、重复或末尾分隔符、NUL、非字符串类型、DOS device path、ADS、保留名称、末尾点/空格、短文件名、双重 percent-encoding、编码 dot segment 和 Unicode 大小写折叠等完整输入域。
- Windows drive-relative、有 root 无 drive、UNC 越界与相似前缀没有统一 linter 结果或持久化行为测试；纯路径字段和相等性不能替代平台验证。
- JSON/SARIF 只覆盖两个输入；`path` 到 `artifactLocation.uri`、Python 字符串 `offset` 到 `charOffset` 的直接映射未经过外部 schema、真实消费者或编码坐标验证。
- 规模计数与哈希可重复不构成性能、扩展性或安全证明；本任务没有设置性能门槛。

## 未验证假设

- **H01：** 假设非空相对 POSIX 的窄输入域足以隔离最小归一化实验；真实调用方输入域尚未验证。
- **H02：** 假设“先完整段相对化，再拒绝未匹配前导 `..`”适合作为严格根边界实验；是否允许越界后重入及长期责任归属仍未决定。
- **H03：** 假设 Pair 的 percent-decoding、NFC 和分隔符规则可独立组合；它们与平台解析、根边界的先后顺序和冲突处理尚未验证。
- **H04：** 假设 `PurePosixPath`/`PureWindowsPath` 的字段对照足以暴露本主题最小词法差异；其跨 Python 版本适用性和长期解析责任未验证。
- **H05：** 假设当前结果字段、诊断排序、坐标和 JSON/SARIF 映射足够支持审阅；真实消费者需求与长期兼容性未验证。
- **H06：** 假设现有固定样本足以暴露本主题最小边界；样本代表性、故障发现能力及生产默认策略未验证。

## 未决项

- **U01：边界责任。** 未匹配前导 `..` 的长期处理责任仍未批准；任务 1.12 的严格 POSIX 组合只是一个可替换实验，不解决该问题。
- **U02：平台语义。** Windows/UNC 是否需要独立归一化器、anchor-aware 边界入口及对应稳定诊断仍待验证。
- **U03：组合与输出。** 独立诊断、归一化、Pair、根边界、安全建议和 JSON/SARIF 是否组合为长期入口，以及坐标/schema 如何演进，均无架构决定。

## 复现命令与文件验收

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v

test -f spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json
test -f spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-01-safety-suggestions.json
test -f spikes/spike-07-path-linter-portability/fixtures/topic-01-diagnostic-outputs.json
test -f spikes/spike-07-path-linter-portability/benchmarks/topic-01-scale.py
test -f spikes/spike-07-path-linter-portability/src/topic_01_diagnostic_outputs.py
test -f docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md
test -f docs/research/spike-07-path-linter-portability/findings/posix-dot-segment-归一化.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-01-scale.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-01-safety-suggestions.md
test -f docs/research/spike-07-path-linter-portability/findings/topic-01-diagnostic-outputs.md
```

验收要求为全部 `test -f` 退出码为 `0`，并且完整测试汇总为 `Ran 22 tests` 和 `OK`；不要求固定耗时。上述命令只读取本地文件、运行本地 Python 标准库代码，不调用外部模型、付费 API 或公网服务。
