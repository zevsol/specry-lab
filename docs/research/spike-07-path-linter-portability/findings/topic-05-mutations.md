# Topic 05：固定种子 URL percent escape mutation corpus

本文只记录 Spike-07 任务 5.11 的可替换 Phase-0 合成实验。生成器、平台模板、字段、mutation 操作和预期解码值都不是已批准的 Specry 架构、生产 API、URL 标准、跨平台路径语义或仓库安全策略。

## 仓库观察与实验契约

- 来源夹具 `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json` 含五个本地合成案例，覆盖 UTF-8 多字节 escape、空格与字面 `+`、无 escape 的 Unicode、编码 dot segment 和双编码分隔符外形。本任务只读取 `id`、`path` 与 `expected_decoded` 字段，不访问真实文件或 URL。
- 既有原型 `spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py` 提供严格 UTF-8 的单次 percent decode。测试复用该函数检查 mutation 前后的解码结果，但不据此决定双重编码检测、路径归一化或仓库边界策略。
- `openspec/changes/spike-07-path-linter-portability/tasks.md:100` 要求将 POSIX、Windows、UNC 变体写入 `fixtures/mutations/topic-05.json` 且重复生成字节一致。本任务没有修改该任务文件或其勾选状态。
- 生成器 `spikes/spike-07-path-linter-portability/src/topic_05_mutations.py` 使用实验常量 `SEED = 70511` 和局部 `random.Random` 实例。输出按 `posix`、`windows`、`unc` 及来源夹具顺序排列，不读取时钟、环境随机数、网络数据或真实文件系统路径。
- 三种词法模板分别使用 `/`、`C:\repo\` 和 `\\server\share\repo\` 前缀。每条例外加入来源案例 ID 作为可溯源路径段，再将来源路径中的 `/` 投影为该平台模板的分隔符；这些投影不声明平台间语义等价或真实路径转换。
- 生成器保护平台前缀、来源 ID 及其尾随分隔符，只在来源路径部分选择尚未处于 `%HH` 内的 ASCII 字母。固定种子决定所选偏移；mutation 将该字母替换为大写十六进制 `%HH`，操作名为 `percent-encode-ascii-letter`。因此每次只替换一个原字符，输出长度增加两个 code point，既有 escape、原始 Unicode 和 `+` 均保留。
- 每条输出保留稳定 ID、平台族、来源案例 ID、操作名、零基 Python 字符串偏移、mutation 前的 `base_path`、mutation 后的 `path` 和 `expected_decoded`。后者由同一平台前缀、来源 ID 和来源 `expected_decoded` 构造，不是新的 linter allow/reject 裁决。
- JSON 使用固定数组顺序、两个空格缩进、UTF-8 和末尾换行，不包含时间戳。

## 合成实验观察

- 实际生成 `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json`：POSIX、Windows、UNC 各 5 条，共 15 条；ID 和最终 `path` 均唯一，每条均可通过 `source_case_id` 溯源。无既有 escape 的 Unicode 来源案例也得到一个新 `%HH` 变体。
- 测试逐例检查 mutation 偏移位于受保护前缀之后且不处于既有 `%HH` 内，并精确验证单个 ASCII 字母到 `%HH` 的替换。现有 `%C3%A9`、`%20`、`%2E%2E`、`%252F` 和字面 `+` 均保留。
- 对全部 15 条案例，现有单次解码函数对 `base_path` 和 `path` 的实际返回都等于该条 `expected_decoded`。双编码来源案例仍只解码一次，所得 `%2F` 外形文本没有被再次解码。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json > /dev/null` 退出码为 `0`。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_05_mutations.py -v` 实际报告 `Ran 4 tests in 0.078s` 和 `OK`。四项测试分别检查落盘夹具与固定种子生成结果一致、三平台各五条且可溯源、每条 mutation 精确保留解码结果，以及两个独立 CLI 进程输出与落盘夹具逐字节相同。
- 从仓库根目录连续两次运行默认生成命令，`sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json` 均报告 `452cb956d4d4c6e5105e09ec6068326c6204dd1d436bd06814622a0cde5cec46`。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 108 tests in 1.297s` 和 `OK`。耗时只是本次观察，不是性能门槛。
- 上述命令只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些案例是纯词法字符串变体，不是 POSIX、Windows 或 UNC 的完整语义模型。生成器没有验证真实文件系统、当前 drive、当前目录、server/share 可达性、SMB、保留名称、大小写、符号链接或重解析点行为。
- POSIX/Windows/UNC 模板及来源 ID 路径段只是为了构造可区分、可溯源的合成输入；不同平台族的同名案例不具备已验证的语义等价关系，也不是真实 URL 或路径转换结果。
- 本 corpus 只包含保持单次解码结果的 ASCII 字母编码变体，不包含畸形 escape、无效 UTF-8、直接编码分隔符或其他拒绝语料。每平台及来源组合只 mutation 一次，不能代表真实项目路径分布，也不构成覆盖率、性能或安全性证明。
- `expected_decoded` 只描述本 Spike 的候选单次解码。它不执行第二次解码、Unicode normalization、mixed-separator 处理、dot-segment 归一化或仓库边界检查；解码成功不表示路径存在、可访问、位于仓库内或通过 linter。
- 字节一致性只在当前 Linux 工作区和 Python 环境实测。测试证明本环境中的重复函数调用和独立 CLI 进程一致，不证明不同 Python 版本、实现、操作系统或 locale 的输出相同。

## 未验证假设

- 假设 `70511`、当前字段名及数组顺序适合作为后续 Spike 的实验输入契约；它们尚未经过消费者验证或长期兼容性决策。
- 假设 Python `random.Random` 的当前调用方式足以支持本任务复现；跨 Python 版本、跨实现的序列稳定性尚未验证，不能仅凭固定种子推断跨环境字节一致。
- 假设保护平台前缀和来源 ID、只 mutation 来源路径中的非 escape ASCII 字母，有助于隔离 percent-encoding 词法实验；该边界是否满足真实调用方或后续 linter 的需求仍未验证。
- 假设以来源 ID 和三种固定前缀构造投影足以为五个来源案例提供最小跨平台字符串材料；这些模板是否代表真实调用方输入尚未验证。
- 假设每个来源案例在每个平台族执行一次等价 mutation 足以构成任务 5.11 的最小语料；所需样本量、操作种类、拒绝案例分布和故障发现能力均未验证。

## 复现命令

从仓库根目录运行：

```sh
python spikes/spike-07-path-linter-portability/src/topic_05_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json > /dev/null
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json
python spikes/spike-07-path-linter-portability/src/topic_05_mutations.py
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-05.json
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_05_mutations.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

两次哈希相等是重放要求；本次完整套件报告 108 项测试通过。测试还在本 Spike 的 `fixtures/mutations/` 下创建并自动清理临时目录，以独立进程精确比较字节，不断言固定耗时。
