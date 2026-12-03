# POSIX dot segment 归一化：Findings

本文汇总 Spike-07 任务 1.1 至 1.9 的支持证据，并记录任务 1.10 的实际复验结果。所有结论都限定于可替换的 Phase-0 本地合成原型；它们不是已批准的 Specry 架构、生产 API、诊断协议或仓库安全策略。

## 范围与受限结论

当前原型 `normalize_posix_dot_segments` 在非空、相对 POSIX 字符串的窄输入域内实现了确定性的纯词法处理：删除 `.`，抵消可匹配的普通段与 `..`，保留未匹配的前导 `..`，并以 `.` 表示空结果。现有测试支持六个固定案例的精确输出和幂等性，也支持四个实验诊断码及若干边界分支。

该结果不表示路径位于仓库根目录内，不表示文件存在或可访问，也不证明 POSIX 标准完整符合性、符号链接安全或跨平台文件系统等价性。尤其是保留 `../...` 只是当前词法策略 A 的返回结果，不是 linter 通过裁决。

## 支持证据

### 仓库观察

以下是对任务 1.1 基线所记录证据的归纳，不是本任务重新宣称的既有产品能力：

- `docs/research/spike-07-path-linter-portability/topics/posix-dot-segment-归一化.md:7-18` 汇总了 Spike-02 与 Spike-05 的来源路径。其中，`spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` 的既有夹具契约直接排除 `.` 和 `..` 段，因此不能作为既有 linter 已支持本主题输入的证据。
- `spikes/spike-02-path-linter/path_linter.py:26-31,34-56,59-64` 使用 `PurePosixPath` 和相对 POSIX 字符串，但基线没有找到独立的 `.`/`..` 消解算法。类型选择和相对路径表示本身不构成归一化或仓库边界语义。
- `docs/research/spike-05-integration-map/evidence-inventory.md:214-224` 的 OPEN-X04 记录跨 Spike 尚无共同解析、转义、归一化或改名协议。因此，本主题只能提供独立实验证据，不能宣称已分配长期集成责任。

这些仓库观察支持“需要隔离验证”的研究动机，不支持“既有实现已经能够归一化 dot segment”的结论。

### 本地合成实验观察

| 证据 | 实际观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json` | 六个命名案例分别覆盖删除 `.`、抵消 `普通段/..`、保留未匹配前导 `..`、回到 `.`、连续父目录段和重复当前目录段。测试逐例断言 `expected_normalized`、空诊断列表和幂等性。 | 仅为六个固定合成输入；样本不构成真实项目分布或全输入域证明。 |
| `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json` | `/capabilities/./en` 在 `offset = 0` 产生精确的 `absolute_path` 诊断，字段为 `path`，消息与夹具中的拒绝原因一致。 | 只覆盖一个绝对路径无效案例；不表示其他无效输入已由归一化器自动拒绝。 |
| `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:34-78` | `diagnose_posix_path` 提供 `empty_path`、`path_too_long`、`absolute_path` 和 `backslash_not_allowed`，并按 `(offset, code, message)` 排序。`/a\b\c` 的测试断言偏移 `0`、`2`、`4` 的完整有序诊断及重复调用一致性。 | 四个码、消息、Python 字符串偏移和排序仅在本 Spike 的合成测试中稳定，不是长期兼容性承诺。 |
| `spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py:91-136` | 空串产生精确异常和 `empty_path`；4096 个 code point 原样通过，4097 个 code point 产生精确异常和 `path_too_long`；`e\u0301/./📁/認証/../🚀` 得到 `e\u0301/📁/🚀`，且结果幂等、普通 Unicode 段逐字保留。 | 4096 是实验常量，不是操作系统或 POSIX 限制；Unicode 案例不验证 NFC/NFD 等价或真实文件系统行为。 |
| `docs/research/spike-07-path-linter-portability/comparisons/posix-dot-segment-归一化.md:14-31` | 任务 1.8 记录：策略 A（保留）与内联策略 B（拒绝）在六个固定输入中的四例输出一致，两例含未匹配 `..` 的输入出现“返回前导 `..`”与“拒绝”的差异。 | 这是已有比较记录，不是本任务新增的全域等价证明。B 只存在于该文的内联重放命令中，没有独立持久化实现或单元测试。 |
| `spikes/spike-07-path-linter-portability/benchmarks/bench_posix_dot_segment_归一化.py:12-14,17-55` | 本任务实际运行脚本，16、128、1024 个输入段三档均退出成功，每档完成 200 次归一化，输出段数分别为 4、32、256；脚本同时输出输入/输出计数、SHA-256 和本次耗时。 | 固定模式 `a/./b/..` 只验证该规模阶梯的正确性与计数。耗时是当前环境观察，不是性能目标、复杂度证明或可复现的固定值。 |

实现主体位于 `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22`，测试位于 `spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py:20-136`。归一化函数目前只主动拒绝空串和超过实验长度上限的输入；绝对路径与反斜杠诊断仍由独立诊断函数产生，两者尚未整合成统一拒绝流程。

### 本任务实际复验

从仓库根目录执行本文“复现命令”中的命令后，观察到：

- 两个 `python -m json.tool` 命令均以退出码 `0` 完成，有效与无效夹具均可解析。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际输出 `Ran 7 tests in 0.001s` 和 `OK`，列出的七个测试全部为 `ok`。耗时只是本次观察，不是后续重放的固定断言。
- 三档规模脚本以退出码 `0` 完成，机器可读结果包含 `input_segments = 16, 128, 1024`，且每档 `normalizations_completed = 200`。
- 本文引用的两个 Spike-07 夹具、实现、测试和规模脚本均已通过本地 `test -f` 核对存在。

## 限制

- 所有新增行为证据都来自本地合成字符串，没有解析真实项目路径，没有调用外部模型、付费 API 或公网服务，也没有真实项目路径分布证据。
- 归一化是纯词法处理，不解析符号链接；词法上的 `a/..` 不保证与符号链接场景下的文件系统解析等价。
- 当前测试未覆盖空段、重复 `/`、末尾 `/`、NUL、`None` 或其他类型，也未覆盖 Windows drive、UNC、percent-encoding、Unicode normalization 或 mixed separator。
- 六个有效案例上的幂等性不是对任意字节串或任意 Unicode 字符串的全域证明；七个单元测试通过也不表示未完成主题或后续集成已验证。
- 策略 B 的比较只用于暴露未匹配 `..` 的责任边界，不构成安全收益、调用方恢复能力或生产诊断的验证。
- 规模脚本的计数和哈希可复核，但耗时随环境变化；本 Spike 没有据此设立性能门槛。

## 未验证假设

- **H01：** 假设把输入先限定为非空相对 POSIX 字符串，足以隔离本主题的最小确定性实验；该输入域是否满足真实调用方尚未验证。
- **H02：** 假设策略 A 保留未匹配前导 `..` 有助于分离词法归一化和边界检查；后续调用方是否一定执行必要检查尚未集成或测试。
- **H03：** 假设 4096 个 Unicode code point 是便于暴露上限两侧分支的实验边界；其生产必要性、合理数值、配置责任及与操作系统限制的关系均未验证。
- **H04：** 假设 `ValueError` 与结构化诊断并行、`path + offset` 定位及当前排序键足以服务本 Spike；长期结果类型、字节偏移、行列号和跨工具兼容性尚未验证。
- **H05：** 假设普通 Unicode 段逐字保留足以隔离 dot-segment 行为；这是否满足后续等价性、大小写或跨平台规则尚未验证。

## 未决项

- **U01：仓库根边界责任。** 未匹配前导 `..` 应由归一化器拒绝，还是由后续 linter 结合显式根目录拒绝，仍未决定；对应稳定诊断、位置和调用方恢复方式也仍未定义。策略 A/B 的六例比较不足以作出该决策。
- **U02：输入验证集成。** `normalize_posix_dot_segments` 与 `diagnose_posix_path` 是否应形成统一入口，以及空段、NUL、其他类型和更多无效语法如何处理，尚未验证或批准。
- **U03：长期诊断契约。** 四个实验码、异常消息、坐标单位和排序是否可跨 Spike 复用，尚无冲突检查、消费者验证或生产兼容性决策。
- **U04：外部语义与代表性。** 真实文件系统、符号链接、Windows/UNC、转义、Unicode 等价以及真实项目分布均超出当前证据；后续实验不能把本 findings 当作这些问题的既定答案。

## 复现命令

以下命令均从仓库根目录运行，只读取本地文件并使用 Python 标准库。

### 夹具语法与完整单元测试

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的复验通过条件是七个测试全部显示 `ok`，汇总为 `Ran 7 tests` 和 `OK`；不断言固定耗时。

### 三档规模实验

```sh
python spikes/spike-07-path-linter-portability/benchmarks/bench_posix_dot_segment_归一化.py
```

该命令输出一份 JSON，包含 16、128、1024 三个规模及每档 200 次完成计数。策略 A/B 的完整内联比较命令及其既有实际结果见 `docs/research/spike-07-path-linter-portability/comparisons/posix-dot-segment-归一化.md:50-107`；该比较命令不增加策略 B 的单元测试覆盖。

### 引用夹具与代码存在性

```sh
test -f spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json
test -f spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py
test -f spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_posix_dot_segment_归一化.py
```

所有 `test -f` 命令退出码均为 `0` 才表示本 findings 直接依赖的夹具与代码文件齐全；这不替代上面的行为测试。
