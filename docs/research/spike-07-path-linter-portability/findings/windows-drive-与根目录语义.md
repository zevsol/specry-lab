# Windows drive 与根目录语义：Findings

本文汇总 Spike-07 任务 2.1 至 2.9 的支持证据，并记录任务 2.10 的实际复验结果。所有结论都限定于可替换的 Phase-0 本地合成原型；它们不是已批准的 Specry 架构、生产 API、诊断协议、仓库安全策略或真实 Windows 文件系统行为。

## 范围与受限结论

当前原型 `classify_windows_drive_path` 在非空、不超过实验长度上限的窄输入域内，按开头 ASCII drive 和紧随其后的反斜杠 root 进行确定性的纯词法分类。它区分 `drive-absolute`、`drive-relative`、`rooted-without-drive` 和 `relative`，返回 `drive`、`root`、`anchor`、`kind`、`remainder`、`is_absolute` 六个字段，并逐字保留 drive 字母和 remainder。

在该候选模型内，只有 drive 与 root 同时存在时 `is_absolute=True`。这不表示路径存在、可访问、位于仓库内或应被 linter 允许。独立的 `diagnose_windows_drive_path` 目前为空串、超长输入、remainder 末尾分隔符和连续反斜杠产生的空段提供实验诊断；分类函数与诊断函数尚未组成完整输入验证或仓库边界裁决流程。

## 支持证据

### 仓库观察

以下是对任务 2.1 基线所记录证据的归纳，不是本任务重新宣称的既有产品能力：

- `docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md:7-18` 汇总了相关来源。其中，`spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` 的既有夹具契约排除 Windows drive、反斜杠和绝对路径输入，因此不能作为既有 linter 已支持本主题输入的证据。
- `spikes/spike-02-path-linter/path_linter.py:26-48,59-64` 使用 `PurePosixPath` 和相对 POSIX 字符串，但基线没有找到 Windows drive/root 分类分支。类型选择本身不构成 Windows 输入的解析、拒绝或安全裁决。
- `docs/research/spike-02-path-linter/findings.md:72-89` 将 Windows 分隔符、盘符、UNC 和各平台绝对路径规则列为未验证。这是历史限制声明，不是 Windows 实机实测结果。
- `docs/research/spike-07-path-linter-portability/comparisons/topic-01-platform-matrix.md:24-34,45-57,68-150` 记录了一次本地 `PureWindowsPath` 纯词法探测，区分 drive-absolute、drive-relative 和有 root 无 drive 输入；该记录没有建立统一 Windows linter、稳定诊断或真实文件系统验证。

这些观察支持“需要隔离验证”的研究动机，不支持“既有实现已经能够处理 Windows drive/root”的结论。

### 本地合成实验观察

| 证据 | 实际观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json` | 七个命名案例覆盖四种 `kind`、有无 remainder 以及 drive/root 各自为空的组合。本任务完整测试通过；行为测试逐例断言六字段结果、`anchor == drive + root`、`anchor + remainder == path`、重复调用一致和空诊断列表。 | 仅为七个固定合成输入；文件名中的“有效”不表示路径存在、可访问、位于仓库内或通过 linter。 |
| `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json` | `C:\repo\` 的 remainder 为 `repo\`。测试精确断言 `trailing_separator`、字段 `path`、Python 字符串偏移 `7` 和与夹具拒绝原因一致的完整消息。 | 只覆盖一个末尾分隔符无效案例；不表示其余候选输入约束均已实现验证。 |
| `spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py:15-45,57-116` | 分类器保留六字段词法结果；诊断器提供 `empty_path`、`path_too_long`、`trailing_separator` 和 `empty_segment`，并按 `(offset, code, message)` 排序。合成输入 `C:\repo\\docs\` 的测试断言偏移 `8` 的 `empty_segment` 先于偏移 `13` 的 `trailing_separator`，且重复调用结果相同。 | 四个码、完整消息、Python 字符串偏移和排序仅在本 Spike 的合成测试中稳定，不是长期兼容性承诺；分类器不会自动依据所有诊断拒绝输入。 |
| `spikes/spike-07-path-linter-portability/tests/test_windows_drive_与根目录语义.py:93-165` | 空串产生精确异常和 `empty_path`；总长 4096 个 code point 的输入通过分类且诊断为空，4097 个 code point 产生精确异常和 `path_too_long`；Unicode 案例逐字保留组合 acute accent、非 BMP 字符和汉字，不执行 Unicode normalization。 | 4096 是实验常量，不是 Windows 或操作系统限制；Unicode 案例不验证 NFC/NFD 等价、大小写等价或真实文件身份。 |
| `docs/research/spike-07-path-linter-portability/comparisons/windows-drive-与根目录语义.md:14-49` | 任务 2.8 的既有记录显示：策略 A（保留分类）与内联策略 B（部分 anchor 即拒绝）在七个固定输入中的三例返回相同字典，四个 drive-relative/rooted-without-drive 案例由 B 拒绝。 | 这是已有比较记录，不是本任务新增的全域等价证明。B 只存在于该文的内联重放命令中，没有独立持久化实现或单元测试；A 返回或 B 未拒绝都不表示 linter 允许。 |
| `spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py:12-29,61-90` 与 `spikes/spike-07-path-linter-portability/tests/test_bench_windows_drive_与根目录语义.py:15-149` | 本任务实际运行 10、100、1000 个路径三档规模实验，三档均完成对应数量的分类并输出机器可读计数和 SHA-256。完整测试还断言固定计数、两次报告相等以及独立 CLI 输出字节一致。 | 固定模板只验证规模阶梯上的正确性、计数和确定性，不代表真实项目分布，也不构成性能、内存或复杂度结论。 |

本任务运行规模脚本的实际结果如下；哈希字段是每档分类结果列表的 `results_sha256`，不是整份报告的哈希。

| `path_count` | `classification_count` | drive 数量 | root 数量 | `absolute_count` | `results_sha256` |
| ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 6 | 5 | 3 | `08bdb26dc90c3286edc3d5d4000ef2f9fb7c663e5794c6c8111a4f9b45ba8ad5` |
| 100 | 100 | 50 | 50 | 25 | `fb46e7c8c44320105b47c7ce47178b7c40e07c2ac409f666f09de98fe66e2f3c` |
| 1000 | 1000 | 500 | 500 | 250 | `d70b25a1560e1b8ade0b6a5160d8faf9e1a3b3caf1cc8bbcf5c161cbc63c0094` |

### 本任务实际复验

从仓库根目录执行本文“复现命令”中的命令后，观察到：

- 两个 `python -m json.tool` 命令均以退出码 `0` 完成，有效与无效夹具均可解析。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际输出 `Ran 31 tests in 0.376s` 和 `OK`，列出的 31 个测试全部为 `ok`。其中本主题的六个行为测试和三个规模测试均通过；耗时只是本次环境观察，不是后续重放的固定断言。
- 三档规模脚本以退出码 `0` 完成，输出上表所列计数与哈希。
- 本文直接依赖的两个 Spike-07 夹具、实现、两个测试文件和规模脚本均通过本地 `test -f` 核对存在，所有命令退出码为 `0`。

## 限制

- 所有新增行为证据都来自本地合成字符串，没有解析真实项目路径，没有调用外部模型、付费 API 或公网服务，也没有真实项目路径分布证据。
- 当前实现不是完整 `windows-drive-lexical` 语法验证器。混合斜杠、remainder 中的 `:`、NUL、`.`/`..` 段、普通段其他约束，以及 UNC/device 前缀、percent-encoding、保留设备名和 ADS 均未由本主题完整验证或拒绝。
- 纯词法分类不读取当前 drive、per-drive 当前目录或当前工作目录，不解析符号链接、重解析点、挂载点、短文件名或真实目录身份；`is_absolute` 和任何诊断结果都不是仓库边界或授权结论。
- drive 字母和 Unicode remainder 的逐字保留不验证大小写折叠、NFC/NFD 等价或跨平台碰撞。偏移是 Python 字符串位置，不是字节偏移、UTF-16 code unit 或显示列号。
- 七个有效案例上的重复调用一致性不是对任意字符串的全域证明；当前完整套件通过也不表示后续 mutation、仓库根边界、成对编码边界或诊断输出集成已经验证。
- 策略 B 只用于暴露部分 anchor 的责任边界，其 `ValueError` 和 `REJECT:` 文本不是稳定诊断契约，也不构成安全收益或调用方恢复能力验证。
- 规模脚本不设耗时或性能门槛；计数和哈希可复核，但固定模板不能证明真实输入代表性。

## 未验证假设

- **H01：** 假设六字段字典足以隔离本主题的最小确定性实验；它是否适合长期 API、JSON/SARIF 或其他 Spike 尚未验证。
- **H02：** 假设 `is_absolute = (drive 与 root 同时存在)` 适合作为本 Spike 的候选分类规则；真实调用方是否采用该定义尚未验证，它也不是已批准的 Specry 可移植性政策。
- **H03：** 假设 4096 个 Unicode code point 是便于暴露上限两侧分支的实验边界；其生产必要性、合理数值、配置责任及与操作系统限制的关系均未验证。
- **H04：** 假设 `ValueError` 与结构化诊断并行、`path + offset` 定位及当前排序键足以服务本 Spike；长期结果类型、坐标单位和跨工具兼容性尚未验证。
- **H05：** 假设逐字保留 drive 字母和普通 Unicode 段足以隔离本主题；这是否满足后续规范化、大小写等价或跨平台输出要求尚未验证。

## 未决项

- **U01：部分 anchor 的上下文与边界责任。** `C:repo\docs`、`C:`、`\repo\docs` 和 `\` 应直接拒绝，还是结合显式 `repository_root`、drive 或其他调用方上下文再处理，仍未决定；对应诊断、位置和责任归属也未定义。七例策略比较不足以作出该决策。
- **U02：输入验证集成。** 分类函数与诊断函数是否应形成统一入口，以及混合斜杠、NUL、其余普通段约束和其他无效语法如何处理，尚未验证或批准。
- **U03：长期诊断契约。** 四个实验码、异常消息、坐标单位和排序是否可跨 Spike 复用，尚无冲突检查、消费者验证或生产兼容性决策。
- **U04：外部语义与代表性。** Windows 实机、per-drive 当前目录、真实文件系统、UNC/device 路径、符号链接、转义、Unicode 等价以及真实项目分布均超出当前证据；后续实验不能把本 findings 当作这些问题的既定答案。

## 复现命令

以下命令均从仓库根目录运行，只读取本地文件并使用 Python 标准库。

### 夹具语法与完整单元测试

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的实际复验为 31 个测试全部 `ok`，汇总为 `Ran 31 tests` 和 `OK`。重放通过条件是当时工作树的全部测试通过；测试数量可能随其他任务变化，不断言固定数量或耗时。

### 三档规模实验

```sh
python spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py
```

该命令输出一份 JSON，包含 10、100、1000 三个规模及每档分类计数和结果哈希。策略 A/B 的完整内联比较命令及其既有实际结果见 `docs/research/spike-07-path-linter-portability/comparisons/windows-drive-与根目录语义.md:51-101`；该比较命令不增加策略 B 的单元测试覆盖。

### 引用夹具与代码存在性

```sh
test -f spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json
test -f spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py
test -f spikes/spike-07-path-linter-portability/tests/test_windows_drive_与根目录语义.py
test -f spikes/spike-07-path-linter-portability/tests/test_bench_windows_drive_与根目录语义.py
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py
```

所有 `test -f` 命令退出码均为 `0` 才表示本 findings 直接依赖的 Spike-07 夹具与代码文件齐全；这不替代上面的行为测试。
