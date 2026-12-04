# Topic 02：Windows drive 的 percent-encoding、Unicode normalization 与 mixed separator 成对边界

本文只记录 Spike-07 任务 2.13 的可替换 Phase-0 合成实验。这里的规范化顺序、等价关系、拒绝理由和诊断字段都不是已批准的 Specry 架构、生产 API、Windows 标准实现或仓库安全策略。

## 仓库观察与实验边界

- `docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md` 的候选输入契约明确排除 percent-encoding、Unicode normalization 和 mixed separator；既有 `classify_windows_drive_path` 只分类 drive/root，不执行这些转换。
- `docs/research/spike-07-path-linter-portability/findings/topic-02-repository-boundary.md` 将这三类输入列为任务 2.12 的未覆盖范围。本任务不修改该仓库边界入口，也不把成对等价解释为仓库边界允许。
- `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py` 已有独立的 `compare_path_pair(left, right)` 纯词法比较器。本任务直接复用该函数，不复制实现、不新增生产抽象，也不改变主题 1 的输入或结果。
- 新增固定输入 `spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json` 和测试 `spikes/spike-07-path-linter-portability/tests/test_topic_02_pairwise_boundaries.py`。八对路径均以合成的 `C:` drive 和根分隔符开头，不对应真实文件。

## 候选成对比较契约

复用函数对每个成员先严格校验并解码一次 percent-encoding，再拒绝同一成员内混用 `/` 与 `\`，随后执行 Unicode NFC，并把反斜杠替换为正斜杠。两个 canonical 字符串相同则为 `equivalent / canonical_match`；有效但不同则为 `reject / canonical_mismatch`；转换失败则为 `reject` 并给出具体原因、失败成员、Python 字符串偏移和完整消息。

测试对八对路径逐字段比较完整结果字典，并重复调用检查确定性。等价对还交换左右输入重跑；每个等价对明确断言 canonical 值相同，每个拒绝对明确断言拒绝原因，以及 canonical mismatch 或定位诊断。另一项测试断言八对 ID 唯一、所有输入具有 `C:` drive/root 前缀，并且三类边界各自同时包含等价对与拒绝对。

## 合成实验观察

| 案例 ID | 成对输入差异 | 实测判定 |
| --- | --- | --- |
| `windows-percent-utf8-equivalent` | `caf%C3%A9.txt` 与 `café.txt` | `equivalent / canonical_match`；两侧均为 `C:/synthetic/work/repo/docs/café.txt`。 |
| `windows-percent-malformed-rejected` | `bad%2.txt` 与 `bad2.txt` | `reject / malformed_percent_encoding`；诊断指向 `left[31]` 的 `%`。 |
| `windows-percent-invalid-utf8-rejected` | `%FF.txt` 与 `.txt` | `reject / invalid_percent_utf8`；诊断指向 `left[28]` 的 `%FF` 起始位置。 |
| `windows-percent-encoded-separator-rejected` | `docs%2Fguide.md` 与 `docs\guide.md` | `reject / encoded_separator`；诊断指向 `left[27]`，不把编码斜杠变成分段。 |
| `windows-unicode-nfc-nfd-equivalent` | NFC `café.txt` 与 NFD `café.txt` | `equivalent / canonical_match`；两侧 NFC 后均为 `C:/synthetic/work/repo/docs/café.txt`。 |
| `windows-unicode-compatibility-mismatch-rejected` | `①.txt` 与 `1.txt` | `reject / canonical_mismatch`；NFC 不把兼容字符 `①` 折叠为 `1`。 |
| `windows-uniform-separator-equivalent` | 全部使用 `\` 与全部使用 `/` 的同一 drive-absolute 文本 | `equivalent / canonical_match`；两侧均为 `C:/synthetic/work/repo/docs/guide.md`。 |
| `windows-mixed-within-one-path-rejected` | 左路径在 `draft` 后使用 `/`，其余分隔符为 `\`；右路径统一使用 `/` | `reject / mixed_separator`；诊断指向 `left[33]`。 |

## 实际运行观察

- 修改前，从仓库根目录运行指定完整 `unittest` 命令，实际为 `Ran 37 tests in 0.477s`、`OK`。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json > /dev/null` 退出码为 `0`。
- 新增八对命名案例和两项测试后，聚焦 discovery 命令实际为 `Ran 2 tests in 0.001s`、`OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际为 `Ran 39 tests in 0.476s`、`OK`，列出的 39 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 两项新增测试分别验证每一对的完整等价/拒绝结果和三类 Windows drive 边界的成对覆盖。测试输出中的八个 `subTest` 归入所属测试方法，不另外增加 unittest 汇总的方法计数。
- 实验只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 观察只覆盖表中八对 `C:` drive 合成字符串，不证明真实项目路径分布、完整 Windows 输入域、URI 标准符合性或跨平台文件系统身份。
- 本任务没有测试 drive 字母大小写、不同 drive、drive-relative、有 root 无 drive、普通相对路径、UNC/device 前缀、ADS、保留设备名、NUL、重复或末尾分隔符。
- 这是当前 Linux 环境上的纯词法比较，不访问 Windows 实机或文件系统，不解析符号链接、重解析点、短文件名或真实目录身份。
- percent-encoding 实验只做一次严格 UTF-8 解码并拒绝编码分隔符；双重编码、编码 dot segment、其他字符集及完整保留字符规则仍未验证。
- NFC 等价和统一分隔符等价仅是本实验的候选词法关系。`equivalent` 不表示仓库边界允许、文件访问授权或真实文件身份；`canonical_mismatch` 也不表示某条路径单独无效。
- 新测试直接复用主题 1 比较器，没有把它与 Windows drive 分类器或任务 2.12 仓库根边界组合，因此没有验证这些阶段的集成顺序或组合结果。
- 畸形输入只报告首先遇到的左/右成员错误；偏移是 Python 字符串索引，不是 UTF-8 字节偏移、UTF-16 code unit 或显示列号。

## 未验证假设

- 假设 NFC、单次严格 UTF-8 percent decode、拒绝编码分隔符，以及“各自分隔符统一时可等价、单路径内混用时拒绝”适合作为本实验边界；这些候选策略尚未经过产品决策或真实调用方验证。
- 假设在主题 2 中直接复用主题 1 的通用纯词法比较器足以隔离本任务；未来若引入 Windows 大小写、drive 或文件系统语义，是否需要不同比较器仍未验证。
- 假设 `equivalent/reject`、现有原因码和诊断结构足以表达这八对结果；字段的长期兼容性和消费者需求均未验证。
- 假设八对固定案例满足本任务的最小成对覆盖；样本代表性、错误发现能力和生产默认策略均未验证。
- 本实验没有解决证据基线中的 U01，也没有把探索性规则提升为已批准的 Specry 架构。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_02_pairwise_boundaries.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的实测通过条件为 JSON 命令退出码 `0`、两项专项测试通过，以及完整套件 `Ran 39 tests`、`OK`；不断言固定耗时。
