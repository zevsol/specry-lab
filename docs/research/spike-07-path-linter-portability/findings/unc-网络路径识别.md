# UNC 网络路径识别：Findings

本文汇总 Spike-07 任务 3.1 至 3.9 的支持证据，并记录任务 3.10 的实际复验结果。所有结论都限定于可替换的 Phase-0 本地合成原型；它们不是已批准的 Specry 架构、生产 API、诊断协议、仓库安全策略、真实 Windows 文件系统行为或网络共享政策。

## 范围与受限结论

当前原型 `recognize_unc_path` 在非空、不超过实验长度上限且符合候选 `unc-lexical` 语法的窄输入域内，按开头两个反斜杠之后的 server、share 和 remainder 做确定性的纯词法拆分。它返回 `server`、`share`、`anchor`、`remainder`、`kind` 和 `is_absolute` 六个字段，区分 share 根与含 remainder 的路径，并逐字保留大小写和 Unicode 段。有效输入可由 `anchor` 与 `remainder` 精确重建。

在该候选模型内，完整传统 UNC 输入的 `is_absolute=True`。这不表示路径存在、可连接、可访问、位于仓库内或应被 linter 允许。独立的 `diagnose_unc_path` 目前为空串、超长输入、空 share、remainder 空段和末尾分隔符提供实验诊断；识别函数不会自动依据这些诊断拒绝输入，两者尚未组成完整语法验证或仓库边界裁决流程。

## 支持证据

### 仓库观察

以下来源归纳自任务 3.1 的证据基线，不是本任务重新宣称的既有产品能力：

- `docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md:7-17` 汇总了相关来源。其中，`spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` 的既有夹具契约要求相对 POSIX 输入并排除反斜杠和绝对路径，因此不能作为既有 linter 已支持 UNC 的证据。
- `docs/research/spike-02-path-linter/findings.md:72-89` 将 Windows 分隔符、盘符、UNC 和各平台绝对路径规则列为未验证。这是历史限制声明，不是 UNC 的实测分类或 Windows 实机验证。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md:26-30,45-57,84-93,111-117` 记录了 Linux 上 `PureWindowsPath` 对 UNC 输入的一次纯词法探测；它没有建立持久化 UNC linter 测试、仓库边界 allow/reject 或稳定诊断。
- `docs/research/spike-07-path-linter-portability/findings/topic-01-closure.md:5-18,50-62,75-79` 明确记录当时没有 UNC 归一化器、统一边界入口或稳定诊断。既有 UNC mutation 字符串生成也不能替代 server/share 识别和 anchor-aware 边界验证。

这些观察支持“需要隔离验证”的研究动机，不支持“既有实现已经能够处理 UNC 网络路径”的结论。

### 本地合成实验观察

| 证据 | 实际观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json` 与 `spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py:21-34` | 四个命名案例覆盖有无 remainder、大小写与 Unicode 原样保留，以及 server/share 中的连字符、数字和点号。测试逐例断言六字段结果、精确重建、重复调用一致和空诊断列表。 | 仅为四个固定合成输入；文件名中的“有效”不表示路径存在、可访问、位于仓库内或通过 linter。 |
| `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json` 与 `spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py:36-52` | `\\server\\share` 产生一项 `empty_share`：字段为 `path`、Python 字符串偏移为 `9`，完整消息与夹具中的预期拒绝原因一致。 | 只覆盖一个空 share 案例；不表示其余候选输入约束均已实现诊断或由识别入口自动拒绝。 |
| `spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py:15-27,39-110` 与 `spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py:54-82` | 识别器保留六字段词法结果；诊断器提供 `empty_path`、`path_too_long`、`empty_share`、`empty_segment` 和 `trailing_separator`。合成输入 `\\server\share\docs\\guide\` 的测试精确断言偏移 `20` 的 `empty_segment` 先于偏移 `26` 的 `trailing_separator`，且两次调用结果相同。 | 五个码、完整消息、Python 字符串偏移和 `(offset, code, message)` 排序仅在本 Spike 的合成测试中稳定，不是长期兼容性承诺。空 share 等短路分支不会继续报告后续缺陷。 |
| `spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py:84-154` | 空串产生精确异常和 `empty_path`；总长 4096 个 code point 的输入通过识别且诊断为空，4097 个 code point 产生精确异常和 `path_too_long`；Unicode 案例逐字保留组合 acute accent、非 BMP 字符和汉字，不执行 Unicode normalization。 | 4096 是实验常量，不是 Windows、SMB 或操作系统限制；Unicode 案例不验证 NFC/NFD 等价、大小写等价或真实文件身份。 |
| `docs/research/spike-07-path-linter-portability/comparisons/unc-网络路径识别.md:14-30` | 任务 3.8 的既有记录显示：策略 A（直接识别）与内联策略 B（诊断门禁后识别）在四个有效案例返回相同字典；空 share 案例中 A 仍返回字段，而 B 在返回前拒绝。 | 这是五个固定输入上的已有比较记录，不是全域等价证明。B 只存在于该文的内联重放命令中，没有独立持久化实现或单元测试；A 返回或 B 未拒绝都不表示 linter 允许。 |
| `spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py:12-21,29-59,69-97` 与 `spikes/spike-07-path-linter-portability/tests/test_bench_unc_网络路径识别.py` | 本任务实际运行 10、100、1000 个路径三档规模实验，三档均完成对应数量的识别并输出机器可读计数和 SHA-256。完整测试还验证固定计数、精确重建、重复报告一致以及独立 CLI 输出字节一致。 | 固定模板只验证规模阶梯上的正确性、计数和确定性，不代表真实项目分布，也不构成性能、内存或复杂度结论。 |

本任务运行规模脚本的实际结果如下；哈希字段是每档完整识别结果列表的 `results_sha256`，不是整份报告的哈希。保存结果位于 `spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json`。

| `path_count` | `recognition_count` | share 根 | 含 remainder 的 `unc-path` | `absolute_count` | 唯一路径数 | `results_sha256` |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 3 | 7 | 10 | 10 | `aed1950382658a5d578ab397db70f93ab957be969b3ab446e2583f418064283d` |
| 100 | 100 | 25 | 75 | 100 | 100 | `5d9ce289158eca8d8d868bcccc628c88e44c935bc545a954427c687f5b504cd5` |
| 1000 | 1000 | 250 | 750 | 1000 | 1000 | `5c542dc929368a2a0aea881b40e739af35ba415325f729dbd49e4011849e3ef8` |

### 本任务实际复验

从仓库根目录执行本文“复现命令”中的命令后，观察到：

- 两个 `python -m json.tool` 命令均以退出码 `0` 完成，有效与无效夹具均可解析。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际输出 `Ran 55 tests in 0.775s` 和 `OK`，列出的 55 个测试全部为 `ok`。其中本主题的六个行为测试和三个规模测试均通过；耗时只是本次环境观察，不是后续重放的固定断言。
- 三档规模脚本以退出码 `0` 完成，输出上表所列计数与哈希。
- 本文直接依赖的两个 Spike-07 夹具、识别实现、两个测试文件、规模脚本和保存结果均通过本地 `test -f` 核对存在，所有存在性命令退出码为 `0`。

## 限制

- 所有新增行为证据都来自本地合成字符串，没有解析真实项目路径，没有调用外部模型、付费 API 或公网服务，也没有真实项目路径分布证据。
- 当前实现不是完整 `unc-lexical` 语法验证器。缺失 UNC 前缀、空 server、缺失 share、正斜杠或混合斜杠、device/extended UNC、dot segment、NUL、percent-encoding、普通段中的 `:`、保留名称和 ADS 等未被本主题完整验证或稳定拒绝；部分契约外输入可能误分类、返回字段或抛出非诊断异常。
- 纯词法识别不解析 DNS/NetBIOS 名称、SMB 连接、共享资源、凭据、权限、符号链接、重解析点、挂载点、短文件名或真实目录身份；`is_absolute=True` 和空诊断列表都不是仓库边界、文件访问或授权结论。
- 大小写与 Unicode 段的逐字保留不验证大小写折叠、NFC/NFD 等价或跨平台碰撞。偏移是 Python 字符串位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。
- 四个有效案例上的重复调用一致性不是对任意字符串的全域证明；当前完整套件通过也不表示后续 mutation、UNC 仓库根边界、成对编码边界或诊断输出集成已经验证。
- 策略 B 的比较只用于暴露识别与诊断的责任边界，其 `ValueError` 和 `REJECT:` 文本不是稳定诊断契约，也不构成安全收益、完整语法验证或调用方恢复能力验证。
- 规模脚本不测量耗时、吞吐量或内存，也不设性能门槛；计数和哈希可复核，但固定模板不能证明真实输入代表性或跨平台性能。
- 所有复验仅发生在当前 Linux 工作树和 Python 环境，没有声称已在 Windows 实机、其他 Python 版本、真实 SMB 共享或不同 locales 下重放。

## 未验证假设

- **H01：** 假设六字段字典及不带末尾分隔符的候选 `anchor` 足以隔离本主题的最小确定性实验；它是否适合长期 API、JSON/SARIF 或其他 Spike 尚未验证。
- **H02：** 假设把完整传统 UNC 与 share 根都标为候选模型内的绝对路径有助于最小分类；真实调用方是否采用该定义尚未验证，它也不是已批准的 Specry 可移植性或网络访问政策。
- **H03：** 假设 4096 个 Unicode code point 是便于暴露上限两侧分支的实验边界；其生产必要性、合理数值、配置责任及与操作系统限制的关系均未验证。
- **H04：** 假设 `ValueError` 与结构化诊断并行、`path + offset` 定位、诊断短路及当前排序键足以服务本 Spike；长期结果类型、坐标单位、首错/多错策略和跨工具兼容性尚未验证。
- **H05：** 假设逐字保留 server、share 和普通 Unicode remainder 足以隔离识别阶段；这是否满足后续大小写等价、Unicode normalization、跨平台碰撞或输出要求尚未验证。
- **H06：** 假设四类固定模板和 10/100/1000 规模足以为本任务提供可审阅证据；样本代表性、错误发现能力以及是否需要更多 UNC 形态或更大规模仍未验证。

## 未决项

- **U01：UNC anchor 的等价与仓库边界责任。** 后续 linter 应直接拒绝 UNC 仓库根，还是允许显式 `repository_root` 与候选路径共享 `\\server\share` anchor，仍未决定；server/share 大小写等价、不同 server/share 的拒绝诊断、位置和调用方责任也未定义。`is_absolute=True` 不能替代该决策。
- **U02：输入验证集成。** 识别函数与诊断函数是否应形成统一入口，以及缺失前缀、空 server、缺失 share、混合斜杠、device/extended UNC、NUL、dot segment 和其他无效语法如何处理，尚未验证或批准。五例策略比较不足以选择长期调用契约。
- **U03：长期诊断契约。** 五个实验码、异常消息、字段结构、坐标单位、短路和排序是否可跨 Spike 复用，尚无冲突检查、消费者验证或生产兼容性决策。
- **U04：外部语义与代表性。** Windows 实机、真实 SMB 共享、权限、文件系统身份、符号链接/重解析点、转义、Unicode 等价以及真实项目分布均超出当前证据；后续实验不能把本 findings 当作这些问题的既定答案。

## 复现命令

以下命令均从仓库根目录运行，只读取本地文件并使用 Python 标准库。

### 夹具语法与完整单元测试

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的实际复验为 55 个测试全部 `ok`，汇总为 `Ran 55 tests` 和 `OK`。重放通过条件是当时工作树的全部测试通过；测试数量可能随其他任务变化，不断言固定数量或耗时。

### 三档规模实验

```sh
python spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py
```

该命令输出一份 JSON，包含 10、100、1000 三个规模及每档识别计数和结果哈希，不要求固定耗时或性能阈值。策略 A/B 的完整内联比较命令及其既有实际结果见 `docs/research/spike-07-path-linter-portability/comparisons/unc-网络路径识别.md:50-107`；该比较命令不增加策略 B 的单元测试覆盖。

### 引用夹具与代码存在性

```sh
test -f spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json
test -f spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/tests/test_unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/tests/test_bench_unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py
test -f spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json
```

所有 `test -f` 命令退出码均为 `0` 才表示本 findings 直接依赖的 Spike-07 夹具、代码和结果文件齐全；这不替代上面的行为测试。
