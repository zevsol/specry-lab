# Topic 04：混合斜杠规范化的 percent-encoding、Unicode normalization 与 mixed separator 成对边界

本文只记录 Spike-07 任务 4.13 的可替换 Phase-0 合成实验。这里的处理顺序、等价关系、拒绝理由和诊断字段都不是已批准的 Specry 架构、生产 API、URL 标准实现、仓库安全策略或真实文件系统行为。

## 仓库观察与实验边界

- 独立 `normalize_mixed_separators` 只把 `\` 替换为 `/`，不执行 percent decoding 或 Unicode normalization；任务 4.12 的仓库边界组合也未覆盖这三类成对输入。
- `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py` 已有独立纯词法 `compare_path_pair(left, right)`。本任务直接复用该函数，不复制实现、不新增生产抽象，也不修改独立混合斜杠规范化器或任务 4.12 的仓库边界入口。
- 新增固定输入 `spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json` 和测试 `spikes/spike-07-path-linter-portability/tests/test_topic_04_pairwise_boundaries.py`。八对路径都使用合成的 `synthetic/work/repo/` 词法前缀，不对应真实仓库、文件或目录。
- 独立规范化器允许把单路径内的混合分隔符转换为 `/`，既有成对比较器却拒绝这种输入。本任务保留并测试比较器的现有候选行为，不把两个实验层合并，也不解决证据基线中的 U01。

## 候选成对比较契约

复用函数对每个成员先严格校验并解码一次 percent-encoding，再拒绝同一成员内混用 `/` 与 `\`，随后执行 Unicode NFC，并把反斜杠替换为正斜杠。两个 canonical 字符串相同则为 `equivalent / canonical_match`；有效但不同则为 `reject / canonical_mismatch`；转换失败则为 `reject` 并给出具体原因、失败成员、Python 字符串偏移和完整消息。

测试对八对路径逐字段比较完整结果字典，并重复调用检查确定性。等价对还交换左右输入重跑；每个等价对明确断言 canonical 值相同，每个拒绝对明确断言拒绝原因，以及 canonical mismatch 或定位诊断。另一项测试断言八对 ID 唯一、所有输入具有相同的合成词法前缀，并且三类边界各自同时包含等价对与拒绝对。

## 合成实验观察

| 案例 ID | 成对输入差异 | 实测判定 |
| --- | --- | --- |
| `mixed-percent-utf8-equivalent` | `caf%C3%A9.txt` 与 `café.txt` | `equivalent / canonical_match`；两侧均为 `synthetic/work/repo/docs/café.txt`。 |
| `mixed-percent-malformed-rejected` | `bad%2.txt` 与 `bad2.txt` | `reject / malformed_percent_encoding`；诊断指向 `left[28]` 的 `%`。 |
| `mixed-percent-invalid-utf8-rejected` | `%FF.txt` 与 `.txt` | `reject / invalid_percent_utf8`；诊断指向 `left[25]` 的 `%FF` 起始位置。 |
| `mixed-percent-encoded-separator-rejected` | `docs%2Fguide.md` 与 `docs\guide.md` | `reject / encoded_separator`；诊断指向 `left[24]`，不把编码斜杠变成分段。 |
| `mixed-unicode-nfc-nfd-equivalent` | NFC `café.txt` 与 NFD `café.txt` | `equivalent / canonical_match`；两侧 NFC 后均为 `synthetic/work/repo/docs/café.txt`。 |
| `mixed-unicode-compatibility-mismatch-rejected` | `①.txt` 与 `1.txt` | `reject / canonical_mismatch`；NFC 不把兼容字符 `①` 折叠为 `1`。 |
| `mixed-uniform-separator-equivalent` | 全部使用 `\` 与全部使用 `/` 的同一相对文本 | `equivalent / canonical_match`；两侧均为 `synthetic/work/repo/docs/guide.md`。 |
| `mixed-within-one-path-rejected` | 左路径在 `draft` 后使用 `/`，其余分隔符为 `\`；右路径统一使用 `/` | `reject / mixed_separator`；诊断指向 `left[30]`。 |

## 实际运行观察

- 修改前，从仓库根目录运行指定完整 `unittest` 命令，实际为 `Ran 85 tests in 0.943s`、`OK`。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json > /dev/null` 退出码为 `0`。
- 新增八对命名案例和两项测试后，聚焦 discovery 命令实际为 `Ran 2 tests in 0.001s`、`OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际为 `Ran 87 tests in 0.946s`、`OK`，列出的 87 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 两项新增测试分别验证每一对的完整等价/拒绝结果和三类边界的成对覆盖。测试输出中的八个 `subTest` 归入所属测试方法，不另外增加 unittest 汇总的方法计数。
- 实验只使用 Python 标准库和本地合成数据，没有访问真实文件系统或网络，也没有调用外部模型、付费 API 或公网服务。

## 限制

- 观察只覆盖表中八对相对合成字符串，不证明真实项目路径分布、完整输入域、URI/RFC 3986 符合性、跨平台文件系统身份或真实 POSIX 对反斜杠文件名字符的处理。
- 这是单次严格 UTF-8 percent decode 实验，不处理双重编码、编码后的 dot segment、NUL、其他字符集或完整保留字符规则；除编码分隔符外，不能推断未列输入已经验证可接受。
- NFC 等价仅是本实验的词法候选关系，不表示 macOS、Windows、Linux 或任何真实文件系统一定把两个名称视为同一文件；NFC 与 NFKC 的差异只由一个兼容字符案例展示。
- 统一反斜杠与正斜杠的等价只覆盖两个各自分隔符种类一致的路径；单路径内混用分隔符在本比较器中被拒绝，但独立规范化器和任务 4.12 的组合入口采用不同候选行为。
- `canonical_mismatch` 只表示成对不等价，不表示某条路径单独无效；`equivalent` 也不表示仓库边界允许、文件访问授权或安全证明。本任务没有把这些成对结果送入仓库根边界检查。
- 畸形输入只报告首先遇到的左/右成员错误，不聚合双成员错误。偏移是当前实现使用的 Python 字符串索引；这些案例没有验证 percent decoding 与 mixed-separator 组合时的原始输入位置重映射。
- 本任务没有修改既有混合斜杠规范化器、Windows/UNC 识别器或仓库边界组合，也没有建立后续 POSIX/Windows 平台矩阵。

## 未验证假设

- 假设 NFC、单次严格 UTF-8 percent decode、拒绝编码分隔符，以及“各自分隔符统一时可等价、单路径内混用时拒绝”适合作为本实验边界；这些候选策略尚未经过产品决策或真实调用方验证。
- 假设在主题 4 中直接复用主题 1 的通用纯词法比较器足以隔离本任务；未来是否应改用独立规范化器、如何组合仓库边界及由谁解决策略冲突仍未验证。
- 假设 `equivalent/reject`、现有原因码和诊断结构足以表达这八对结果；字段的长期兼容性和消费者需求均未验证。
- 假设八对固定案例满足本任务的最小成对覆盖；样本代表性、错误发现能力和生产默认策略均未验证。
- 本实验没有解决证据基线中的 U01，也没有把探索性规则提升为已批准的 Specry 架构。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-pairwise-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_04_pairwise_boundaries.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的实测通过条件为 JSON 命令退出码 `0`、两项专项测试通过，以及完整套件 `Ran 87 tests`、`OK`；不断言固定耗时。
