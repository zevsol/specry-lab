# Topic 01：percent-encoding、Unicode normalization 与 mixed separator 成对边界

本文只记录 Spike-07 任务 1.13 的可替换 Phase-0 合成实验。这里的规范化顺序、等价关系、拒绝理由和诊断字段都不是已批准的 Specry 架构、生产 API、URL 标准实现或仓库安全策略。

## 仓库观察与实验边界

- 证据基线 `docs/research/spike-07-path-linter-portability/topics/posix-dot-segment-归一化.md` 明确把 percent-encoding、Unicode normalization 和混合斜杠排除在原 POSIX dot-segment 函数之外；既有 Unicode 测试只验证逐字保留。
- 任务 1.12 的研究 `docs/research/spike-07-path-linter-portability/findings/topic-01-repository-boundary.md` 同样把这三类输入列为当时未验证范围。本任务新增独立成对比较，不改写上述函数或仓库根边界结果。
- 新实现为 `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py`，固定输入与完整预期位于 `spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json`，测试位于 `spikes/spike-07-path-linter-portability/tests/test_topic_01_pairwise_boundaries.py`。所有路径都是本地合成字符串，不对应真实文件。

## 候选成对比较契约

`compare_path_pair(left, right)` 对每个成员依次执行以下纯词法步骤：

1. 校验每个 `%` 后恰好有两个十六进制数字，将原始字符和 percent-encoded 字节统一组成字节序列，再按严格 UTF-8 解码。畸形 `%` 得到 `malformed_percent_encoding`；无效 UTF-8 得到 `invalid_percent_utf8`。编码后的 `/` 或 `\` 直接以 `encoded_separator` 拒绝，不在本实验中改变路径分段。
2. 同一成员若同时含原始 `/` 与 `\`，以 `mixed_separator` 拒绝，位置指向与首个分隔符种类不同的那个字符。只含反斜杠的成员随后把反斜杠替换为 `/`。
3. 使用 Python 标准库 `unicodedata.normalize("NFC", ...)` 做 Unicode NFC 规范化；不使用 NFKC，不做大小写折叠。
4. 两个规范化字符串相同则返回 `decision = equivalent`、`reason = canonical_match`，并给出相同的 `left_canonical` 与 `right_canonical`。两个有效结果不同则返回 `decision = reject`、`reason = canonical_mismatch`，保留两个不同结果；这里的拒绝仅表示该对路径在本候选规则下不等价，不表示其中某个路径天然无效或越过仓库边界。
5. 任一成员在转换中失败时返回 `decision = reject`、具体 `reason` 和一个诊断。诊断包含失败成员 `left`/`right`、从零开始的 Python 字符串 `offset` 及带同一位置的完整 `message`；此类结果的两个 canonical 字段均为 `null`，不暴露部分比较结果。

测试对八对路径逐字段比较完整结果字典，并重复调用检查确定性。等价对还交换左右输入重跑，断言得到同一结果；每个等价对明确断言两个 canonical 值相等，每个无效输入拒绝对明确断言成员、偏移和消息，canonical mismatch 对明确断言两个结果不同。

## 合成案例与实际观察

| 案例 ID | 左路径 | 右路径 | 实测判定 |
| --- | --- | --- | --- |
| `percent-utf8-equivalent` | `docs/caf%C3%A9.txt` | `docs/café.txt` | `equivalent / canonical_match`；两侧均为 `docs/café.txt`。 |
| `percent-malformed-rejected` | `docs/bad%2.txt` | `docs/bad2.txt` | `reject / malformed_percent_encoding`；诊断指向 `left[8]` 的 `%`。 |
| `percent-invalid-utf8-rejected` | `docs/%FF.txt` | `docs/.txt` | `reject / invalid_percent_utf8`；诊断指向 `left[5]` 的 `%FF` 起始位置。 |
| `percent-encoded-separator-rejected` | `docs%2Fguide.md` | `docs/guide.md` | `reject / encoded_separator`；诊断指向 `left[4]`，不把编码斜杠变成分段。 |
| `unicode-nfc-nfd-equivalent` | `docs/café.txt`（NFC） | `docs/café.txt`（NFD） | `equivalent / canonical_match`；两侧 NFC 后均为 `docs/café.txt`。 |
| `unicode-compatibility-mismatch-rejected` | `docs/①.txt` | `docs/1.txt` | `reject / canonical_mismatch`；NFC 不把兼容字符 `①` 折叠为 `1`。 |
| `mixed-uniform-separator-equivalent` | `docs\guide.md` | `docs/guide.md` | `equivalent / canonical_match`；统一分隔符后两侧均为 `docs/guide.md`。 |
| `mixed-within-one-path-rejected` | `docs\draft/guide.md` | `docs/draft/guide.md` | `reject / mixed_separator`；诊断指向 `left[10]`，即首个与先前反斜杠不同的 `/`。 |

## 实际运行观察

- 修改前运行指定完整套件，实际为 `Ran 13 tests`、`OK`。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json > /dev/null` 退出码为 `0`。
- 新增原型、八对命名案例和两项测试后，从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际为 `Ran 15 tests in 0.103s`、`OK`，列出的 15 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言。
- 两项新增测试分别验证每一对的完整等价/拒绝结果和三类边界各自同时具有等价对与拒绝对。测试输出中的八个 `subTest` 归入所属测试方法，不另外增加 unittest 汇总的方法计数。
- 实验只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 观察只覆盖表中八对字符串，不证明真实项目路径分布、完整输入域、URI/RFC 3986 符合性或跨平台文件系统身份。
- 这是单次 percent decode 的严格 UTF-8 实验，不处理双重编码、编码后的 dot segment、NUL、其他字符集或所有保留字符规则；除编码分隔符外，不能把这些未列输入推断为已经验证可接受。
- NFC 等价是本实验的词法候选关系，不表示 macOS、Windows、Linux 或任何真实文件系统一定把两个名称视为同一文件。NFC 与 NFKC 的差异只由一个兼容字符案例展示。
- 统一反斜杠与正斜杠的等价仅覆盖两个各自分隔符种类一致的路径；本实验拒绝单路径内混用两种分隔符，但没有验证重复分隔符、首尾分隔符、Windows drive、UNC 或根目录语义。
- `canonical_mismatch` 是成对比较结果，不是 linter 对单条路径的无效判定；`equivalent` 也不是仓库边界允许、文件访问授权或安全证明。
- 畸形输入只报告首先遇到的左/右成员错误，不提供双成员错误聚合。偏移是 Python 字符串索引，不是 UTF-8 字节偏移或显示列号。
- 本任务没有修改既有 POSIX 归一化器或任务 1.12 的仓库边界组合，也没有建立后续平台矩阵。

## 未验证假设

- 假设 NFC 而非其他 Unicode normalization form 适合作为本实验等价基准；真实调用方、文件系统和跨平台要求尚未验证。
- 假设 percent-encoding 必须表示 UTF-8，且编码 `/`、`\` 应拒绝而非参与分段；这是候选策略，不是已批准的 URL 或路径规范。
- 假设允许“统一反斜杠”与“统一正斜杠”成对等价、同时拒绝单路径内混用分隔符，有助于暴露边界；其调用方价值、安全收益及与 Windows 语义的关系仍未验证。
- 假设 `equivalent/reject`、四个具体转换错误码、`canonical_mismatch` 和当前诊断结构足以表达本实验；这些字段尚未经过消费者验证或长期兼容性决策。
- 假设八对固定案例满足本任务的最小成对覆盖；样本代表性、错误发现能力和生产默认策略均未验证。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的实测通过条件为 JSON 命令退出码 `0`，以及完整套件 `Ran 15 tests`、`OK`；不断言固定耗时。
