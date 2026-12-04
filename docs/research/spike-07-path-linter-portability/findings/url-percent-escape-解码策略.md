# URL percent escape 解码策略：Findings

本文汇总 Spike-07 任务 5.1 至 5.9 的支持证据，并记录任务 5.10 的实际复验结果。所有结论都限定于可替换的 Phase-0 本地合成原型；它们不是已批准的 Specry 架构、生产 API、诊断协议、完整 URL 标准、路径等价规则、仓库安全策略或真实文件系统行为。

## 范围与受限结论

当前原型 `decode_url_percent_escapes` 在本实验声明的非空、原始输入不超过 4096 个 Unicode code point 的边界内，从左到右扫描原始字符串：每个 `%` 后必须恰好有两个 ASCII 十六进制数字；普通字符按 UTF-8 加入字节序列，合法 `%HH` 加入一个 octet；编码 `/` 与 `\` 被拒绝；完整字节序列按严格 UTF-8 解码一次。原始 `+` 不按 form encoding 转为空格，组合序列不做 NFC，解码所得 dot segment 不消解，残余 `%HH` 外形文本不再次解码。

固定合成测试支持上述精确输入上的输出、拒绝码、原始 `%` 位置、重复调用一致性及空串和长度边界行为。独立入口 `diagnose_url_percent_escape_path` 提供实验内结构化诊断；它与抛出异常的解码入口尚未组成统一验证流程。成功字符串或空诊断列表都不表示 URL 完整有效、路径存在、可访问、位于仓库内或应被 linter 允许。

现有证据不足以在“单次解码后保留残余 `%HH` 外形文本”和“保守拒绝所有残余 `%HH`”之间作长期选择，也不足以决定该检查及后续路径语义应由哪一层负责。

## 支持证据

### 仓库观察

以下是对任务 5.1 基线及对应源码的复核，不是对既有产品能力的新增声明：

- `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:14-52` 的既有私有 `_canonicalize` 已采用严格 `%HH` 扫描、字节来源映射、编码 `/` 与 `\` 拒绝及严格 UTF-8 解码；它在扫描原始输入后不再扫描解码结果。这证明成对比较器内部存在可复用的候选词法规则，不证明其已成为独立解码 API 或完整路径验证。
- `spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py:54-67` 显示该组合函数随后检查 mixed separator、执行 NFC 并替换反斜杠。独立本主题原型没有继承这些后续步骤，因此不能把成对比较器的 canonical 结果或等价裁决归给本主题解码器。
- `spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json:5-68` 与 `spikes/spike-07-path-linter-portability/tests/test_topic_01_pairwise_boundaries.py:16-65` 固定了 UTF-8 等价、畸形 `%`、无效 UTF-8 和编码分隔符等成对案例。它们是前序合成证据，不代表真实 URL、真实项目分布或单路径仓库边界行为。
- `docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md:20-43` 把本主题隔离为纯词法候选函数，并将残余 `%HH` 外形文本的检测责任记为 U01。候选契约不是既有独立实现观察或长期架构决定。
- `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` 要求命名本地合成夹具、稳定可定位诊断、清晰证据边界、可运行本地测试和无外部副作用；它没有预先选择 UTF-8、单次解码、编码分隔符拒绝或残余 escape 策略。

这些观察支持“隔离解码行为并保留组合责任差异”的研究动机，不支持“Specry 已批准某一 URL 解码管线”的结论。

### 本地合成实验观察

| 证据 | 实际观察 | 证据边界 |
| --- | --- | --- |
| `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json` 与 `spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py:24-33` | 五个命名案例逐字验证 `%C3%A9` 共同解为 `é`、`%20` 解为空格且原始 `+` 保留、无 escape 的 Unicode 不变、`%2E%2E` 只解为 `..`、`%252F` 一次解为残余 `%2F` 外形文本；每例重复调用一致且诊断列表为空。 | 仅为五个固定合成输入；文件名中的“有效”只表示符合当前候选输入约束，不表示完整 URL/平台语法有效、路径存在或通过 linter。 |
| `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json`、`spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py:28-69,81-155` 与 `spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py:35-115` | 无效夹具 `docs/bad%2.txt` 产生 `malformed_percent_encoding / offset = 8`；`docs/%FF.txt` 产生 `invalid_percent_utf8 / offset = 5`；`docs%2Fguide.md` 和 `docs%5cguide.md` 均产生 `encoded_separator / offset = 4`。多缺陷输入按偏移 4、10、16 返回三项有序诊断，测试精确比较完整字典及重复调用结果。 | 只覆盖这些错误形态和精确 Python 字符串位置。词法诊断存在时抑制 UTF-8 诊断，无词法诊断时也只报告首个 UTF-8 错误；不是全部缺陷的完备枚举。 |
| `spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py:1-17,72-100` 与 `spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py:117-183` | 空串产生精确 `ValueError` 和 `empty_path / offset = 0`；原始长度 4096 的合成输入通过，4097 产生 `path_too_long / offset = 4096`；Unicode 案例验证双字节及四字节 UTF-8、原始汉字和 emoji，并保持 `e` 加组合 acute accent 为两个 code point，不执行 NFC。 | 4096 是实验常量，不是操作系统或 URL 限制。偏移和长度使用 Python 零基 code point，不是 UTF-8 字节、UTF-16 code unit、行列号或显示列。空串和超长诊断短路返回。 |
| `docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md:14-54,56-169` | 任务 5.8 的已有记录显示：策略 A（单次严格解码）与内联策略 B（A 成功后拒绝残余 `%HH`）在十个固定输入中的八例观察相同；`docs/%252Fguide.md` 由 A 返回 `docs/%2Fguide.md`、由 B 拒绝，`docs/%2525.txt` 由 A 返回 `docs/%25.txt`、由 B 拒绝。 | 这是固定样本内的策略比较，不是全域等价、安全收益或误报率证明。B 只存在于该文的内联重放命令中，没有独立持久化实现或单元测试；其解码后偏移和异常文本不是稳定诊断契约。 |
| `spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py:15-128`、`spikes/spike-07-path-linter-portability/tests/test_bench_url_percent_escape_解码策略.py:15-157` 与 `spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json` | 10、100、1000 条路径三档均完成对应数量的单次解码，并输出六类模板计数、变化数、不变数、percent escape 数、唯一候选数和结果 SHA-256。测试断言精确计数、完整结果边界、两次报告一致以及两个独立 CLI 进程输出字节一致。 | 固定循环模板只验证该规模阶梯上的正确性、计数和确定性，不代表真实项目分布，也不构成耗时、吞吐量、内存、复杂度或跨平台结论。 |

规模结果的关键计数如下；SHA-256 是每档完整解码结果列表的摘要，完整值见上述结果 JSON。

| `path_count` | `decoding_count` | `changed_path_count` | `unchanged_path_count` | `percent_escape_count` | `unique_path_count` |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 10 | 8 | 2 | 17 | 10 |
| 100 | 100 | 83 | 17 | 197 | 100 |
| 1000 | 1000 | 833 | 167 | 1997 | 1000 |

### 本任务实际复验

从仓库根目录执行本文“复现命令”中的命令后，观察到：

- 两个 `python -m json.tool` 命令均以退出码 `0` 完成，有效与无效夹具均可解析；该结果只证明 JSON 语法，不单独证明解码行为。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际输出 `Ran 104 tests in 1.193s` 和 `OK`，退出码为 `0`，列出的 104 个测试全部为 `ok`。其中本主题的七个行为测试和三个规模测试均通过；耗时只是本次环境观察，不是后续重放的固定断言。
- 三档规模脚本以退出码 `0` 完成，输出上表所列计数以及已保存结果 JSON 中的三个 SHA-256。该脚本只产生确定性计数，不是性能测量。
- 本文列出的前序成对比较源码、夹具和测试，以及本主题两个夹具、实现、两个测试文件、规模脚本和结果 JSON，均通过本地 `test -f` 核对存在，组合命令退出码为 `0`。
- 复验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 所有行为证据都来自本地合成字符串，没有解析真实项目路径，没有真实项目路径分布、误报率、攻击样本有效性或跨平台文件身份证据。
- 当前处理是纯词法转换，不解析 URL scheme、authority、query 或 fragment，不采用 form `+` 规则，也不执行 Unicode normalization、大小写折叠、dot segment 消解、mixed-separator 处理、仓库边界检查或安全修复。
- 编码分隔符拒绝只覆盖 `%2F` 和 `%5C` 的大小写十六进制形式，不是完整 URL 保留字符规则、NUL/控制字符策略、Windows device/UNC 规则或路径穿越防护。原始 NUL、非字符串和 unpaired surrogate 没有在本主题测试中定义完整行为。
- 解码所得 `..`、残余 `%HH` 外形文本、变化计数和空诊断都不是 linter 允许、仓库边界通过或安全授权结论。不得把一次解码结果再次送入另一解码器后，仍声称遵循本原型的单次解码结果。
- 解码函数首错即抛出，诊断函数可聚合部分词法错误；空串和超长诊断又会短路。两个入口的错误优先级和结果形态不同，当前测试没有覆盖所有复合缺陷、相同偏移下不同诊断码的排序或其他坐标系映射。
- 五个有效案例及边界输入上的确定性不是对任意字符串的全域证明；完整测试套件通过也不表示任务 5.11 至 5.18 的 mutation、仓库根边界、成对编码边界、平台矩阵或诊断输出集成已经验证。
- 策略 B 只用于暴露残余 escape 裁决责任；其拒绝没有证明真实安全收益、合法字面百分号兼容性、调用方恢复能力或生产诊断适用性，完整测试套件通过不增加 B 的单元测试覆盖。
- 规模实验只测量确定性计数，没有设置耗时、吞吐量、内存或扩展性门槛。独立进程输出一致性只在当前 Linux 工作树和 Python 环境中验证，未声称在其他操作系统、Python 版本、硬件或 locales 下重放。

## 未验证假设

- **H01：** 假设严格 UTF-8、普通字符与 escape 共用字节序列且无回退解码，适合作为本 Spike 的最小公共实验编码；真实调用方是否存在其他字符集、URL 上下文或错误恢复需求尚未验证。
- **H02：** 假设在词法解码层拒绝编码 `/` 与 `\`、但不同时裁决其他解码后路径语义，有助于隔离本主题；其长期安全收益、兼容成本及责任归属尚未验证。
- **H03：** 假设单次解码能清楚暴露双编码边界；它没有证明残余 `%HH` 外形文本都是风险，也没有证明保留或拒绝策略适合真实输入意图和调用链。
- **H04：** 假设非空输入、4096 个原始 Unicode code point 及按完整输入计长适合暴露本实验边界；其生产必要性、合理数值、配置责任、解码膨胀处理及与操作系统限制的关系均未验证。
- **H05：** 假设 `ValueError` 与结构化诊断并行、五个实验错误码、四字段结构、原始 `%` 定位和 `(offset, code, message)` 排序足以服务本 Spike；长期结果类型、统一入口、坐标单位、聚合策略及跨工具兼容性尚未验证。
- **H06：** 假设五个有效案例、无效/拒绝诊断、空串、长度边界、Unicode 案例及六类固定模板足以提供最小可重放证据；它们对真实输入分布、完整字符集、合法字面 `%` 内容和错误发现能力的代表性未验证。

## 未决项

- **U01：残余 escape 与双编码检测责任。** 一次解码后仍呈合法 `%HH` 外形的文本应保留、全部拒绝还是按更具体的后续语义分类，仍未决定；检测应由解码器、独立检测层、后续 linter 还是其他组件负责也未定义。十例策略比较不足以替真实调用方作出该决策。
- **U02：处理顺序与位置映射。** 本主题与 Unicode normalization、mixed-separator 处理、dot segment 归一化、Windows drive/UNC 识别及仓库边界检查的先后顺序仍未定义；转换前原始偏移如何映射到解码后或 canonical 路径也未验证。
- **U03：URL 与路径输入域。** 是否支持完整 URL 上下文、query/form 的 `+` 规则、其他保留字符、NUL、非字符串、unpaired surrogate 和其他字符集，超出当前证据，不能从本实验成功返回反推。
- **U04：验证入口与长期诊断契约。** `decode_url_percent_escapes` 与 `diagnose_url_percent_escape_path` 是否应形成统一入口，以及首错、聚合、边界短路和 UTF-8 级联抑制如何协调，尚未验证或批准。
- **U05：外部语义与代表性。** POSIX/Windows 实机、真实文件身份、符号链接、重解析点、Unicode 等价、真实项目分布和性能均超出当前证据；后续实验不能把本 findings 当作这些问题的既定答案。

## 复现命令

以下命令均从仓库根目录运行，只读取本地文件并使用 Python 标准库。

### 夹具语法与完整单元测试

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json > /dev/null
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

重放通过条件是两个夹具均可解析，且当时工作树的全部测试显示 `ok` 并汇总为 `OK`；测试数量可能随后续任务变化，不断言固定数量或耗时。

### 三档规模实验

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_bench_url_percent_escape_解码策略.py' -v
```

第一条命令输出一份机器可读 JSON，包含 10、100、1000 三个规模及上表计数；第二条命令验证精确计数、解码边界和独立 CLI 输出一致。策略 A/B 的完整内联比较命令及其既有实际结果见 `docs/research/spike-07-path-linter-portability/comparisons/url-percent-escape-解码策略.md:56-169`；该比较命令不增加策略 B 的单元测试覆盖。

### 引用夹具与代码存在性

```sh
test -f spikes/spike-07-path-linter-portability/src/topic_01_pairwise_boundaries.py
test -f spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json
test -f spikes/spike-07-path-linter-portability/tests/test_topic_01_pairwise_boundaries.py
test -f spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json
test -f spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json
test -f spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/tests/test_bench_url_percent_escape_解码策略.py
test -f spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json
```

所有 `test -f` 命令退出码均为 `0` 才表示本文引用的夹具、代码和规模结果文件齐全；这不替代上面的行为测试。
