# Spike-07：路径检查器可移植性

本目录包含可替换的 Phase-0 合成实验材料，不代表已批准的 Specry 架构、生产 API 或仓库安全策略。当前包含“POSIX dot segment 归一化”的有效/无效输入夹具与候选归一化实现、“Windows drive 与根目录语义”的有效/无效输入夹具、“UNC 网络路径识别”的有效/无效输入夹具、“混合斜杠规范化”的有效/无效输入夹具、“URL percent escape 解码策略”的有效/无效输入夹具，以及“Unicode NFC 与 NFD 等价性”的有效/无效输入夹具。

## Unicode NFC 与 NFD 等价性有效夹具（任务 6.2）

`fixtures/unicode-nfc-与-nfd-等价性-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/unicode-nfc-与-nfd-等价性.md` 中 Acceptance 的六个候选预期例。这里的 `N` 仅指该基线定义的纯词法 NFC 候选函数；本任务不实现 `N`。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `unicode_normalization` | 候选 canonical 形式，目前固定为 `NFC`。 |
| `pairs` | 本地合成路径对数组；每对独立描述一次候选 NFC 规范化与词法等价比较。 |
| `pairs[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `pairs[].left` | 左侧有效输入字符串；非空、可按 UTF-8 编码且不含 NUL。 |
| `pairs[].right` | 右侧有效输入字符串，输入约束与 `left` 相同。 |
| `pairs[].expected` | 本案例的候选预期输出与关系，不是当前实现的观察结果。 |
| `pairs[].expected.left_canonical` | 候选函数 `N(left)` 的精确预期 canonical NFC 字符串。 |
| `pairs[].expected.right_canonical` | 候选函数 `N(right)` 的精确预期 canonical NFC 字符串。 |
| `pairs[].expected.equivalent` | 两侧 canonical 字符串逐字相等时为 `true`，否则为 `false`。 |

### 字段关系

对每个案例，后续实现应验证 `N(left) == expected.left_canonical`、`N(right) == expected.right_canonical`，并验证重复调用结果相同及两个输出各自的幂等性。`expected.equivalent` 必须等于 `expected.left_canonical == expected.right_canonical`；这里的等价仅指 `N(left) == N(right)` 的纯词法关系。

六条案例覆盖 Latin-1 预组成字符与分解序列、Hangul 预组成音节与 Jamo 序列、已是 NFC 的输入、兼容性字符不经 NFKC 折叠、大小写保持显著，以及字面 `%2F` 不经 percent decoding。前两条等价案例的原始 `left` 与 `right` 必须不同，后三条不等价案例仍分别具有确定的 NFC 输出。JSON 中的 `\uXXXX` 是对应 code point 的转义，不是输入中的字面反斜杠和 `u`。

### 观察结果

本任务只新增本地合成 JSON 和本说明，没有创建或运行 `N` 原型及行为测试。六条 `expected` 值来自上述证据基线的候选预期，不是已观察到的实现输出。从仓库根目录实际运行下方本地验证命令，退出码为 `0` 并输出格式化 JSON；这只是语法解析观察。

### 限制

文件名中的“有效”只表示每个 `left` 和 `right` 属于候选输入域，不表示所有路径对都等价，也不表示路径存在、可访问、位于仓库根目录内或通过 linter。夹具不访问文件系统或网络，不执行 NFKC/NFKD、大小写折叠、percent decoding、斜杠替换、dot-segment 消解、仓库边界检查或碰撞裁决。NFC canonical 相等不证明真实文件系统上的文件身份相同；六个固定小样本也不代表完整 Unicode 或真实项目路径分布。

### 未验证假设

选择 NFC 作为 canonical 形式、以独立 `N` 和 canonical 字符串相等定义最小词法等价关系，均只是本 Spike 的候选约定。不同 Python/Unicode 数据库版本对更广输入是否始终一致尚未验证。原始拼写不同但 canonical 相同的路径应被视为等价引用还是重复碰撞、由哪一层报告及如何保留原始名称，仍是证据基线中的 U01 未决项；本夹具不作选择，也不构成已批准的 Specry 架构或跨平台政策。

### 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-valid.json
```

该命令只验证 JSON 语法，不验证候选 NFC 规范化或等价行为。

## Unicode NFC 与 NFD 等价性无效夹具（任务 6.5）

`fixtures/unicode-nfc-与-nfd-等价性-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `pairs[0].left`，并由 `pairs[0].invalid_field = "left"` 明确指出。该字段在从零开始的偏移 `8` 包含 NUL（`U+0000`），后随 `e` 与组合 acute accent（`U+0301`），违反候选输入必须是非空、可按 UTF-8 编码且不含 NUL 的字符串这一约束。`pairs[0].right` 是有效的 NFC 字符串 `docs/café.txt`，但不能消除左侧输入的缺陷。

本夹具复用有效夹具的 `schema_version`、`unicode_normalization`、`pairs[].id`、`pairs[].left` 和 `pairs[].right`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `pairs[].invalid_field` | 相对当前路径对对象的无效字段路径；本例为 `left`，对应 `pairs[0].left`。 |
| `pairs[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `left` 在偏移 `8` 包含 NUL（`U+0000`），因而不属于候选输入域。 |

### 观察结果

从仓库根目录实际运行下方 JSON 校验命令，退出码为 `0` 并输出格式化 JSON。该结果只证明夹具语法可解析，不是当前 NFC 规范化实现对无效输入的拒绝观察。

### 限制

`expected_rejection_reason` 是依据候选输入契约记录的预期，不是稳定诊断码、错误位置契约或当前 `normalize_unicode_nfc` 的实测输出。本任务不修改规范化实现或行为测试；JSON 语法解析不验证该预期拒绝原因、NFC/NFD 等价行为、输入路径指向的文件系统对象或网络资源。

### 未验证假设

把 NUL 排除在输入域之外来自本 Spike 的候选契约。真实调用方是否需要该限制、应由哪一层执行拒绝，以及相应诊断形式均未验证；NFC canonical 相同的路径应被视为等价引用还是重复碰撞仍是证据基线中的 U01。本夹具不构成已批准的 Specry 架构、生产 API 或跨平台政策。

### 本地验证

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-invalid.json
```

该命令只验证 JSON 语法，不验证输入域拒绝或 NFC/NFD 等价行为。

## URL percent escape 解码策略有效夹具（任务 5.2）

`fixtures/url-percent-escape-解码策略-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/url-percent-escape-解码策略.md` 中 Acceptance 的五个候选成功例。这里的 `D` 仅指该基线定义的纯词法单次解码候选函数；本任务不实现 `D`。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `path_syntax` | 输入语法标识，目前固定为 `url-percent-escape-lexical`；`path` 是非空、可按 UTF-8 编码的字符串，每个 `%` 后必须恰好有两个 ASCII 十六进制数字。 |
| `cases` | 本地合成案例数组；每个案例独立描述一次候选解码。 |
| `cases[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `cases[].path` | 符合候选输入约束的原始字符串，可以包含原始 Unicode、路径分隔符、`+`、`.` 和 percent escape。 |
| `cases[].expected_decoded` | 候选函数 `D(path)` 的精确预期输出；普通字符经 UTF-8 往返保留，合法 `%HH` 形成一个 octet，完整字节序列按严格 UTF-8 解码一次。 |

### 字段关系

对每个案例，后续实现应验证 `D(path) == expected_decoded`，并验证重复调用结果相同。原始 `+` 逐字保留，`%20` 解码为空格；连续 `%C3%A9` 共同解码为一个 `é`，而不是两个独立 Unicode 字符。`D` 不执行 URL scheme、authority、query 或 fragment 解析，也不执行 NFC、大小写折叠、dot-segment 归一化、斜杠替换或仓库边界检查。

五条案例覆盖 UTF-8 多字节序列、空格与字面 `+`、无 escape 的 Unicode 原样保留、编码 dot segment 只解码不归一化，以及双编码分隔符外形只解码一次。`D` 不承诺幂等；尤其 `docs/%252Fguide.md` 的一次解码结果是 `docs/%2Fguide.md`，不得把该结果再次解码后当作本案例的预期输出。

### 观察结果

本任务只新增本地合成 JSON 和本说明，没有创建或运行 `D` 原型及解码行为测试。五条 `expected_decoded` 值来自上述证据基线的候选预期，不是已观察到的实现输出。从仓库根目录实际运行下方本地验证命令，退出码为 `0` 并输出格式化 JSON；这只是语法解析观察。

### 限制

文件名中的“有效”只表示这些输入属于五个候选成功解码例，不表示路径存在、可访问、位于仓库根目录内或通过 linter。证据基线中的四个候选拒绝例不在此有效输入集合中，本任务不断言其异常、诊断码或偏移。夹具不访问文件系统或网络，不实现完整 URL 标准，不处理表单 `+` 转空格，也不把解码所得 `..` 或残余 `%HH` 外形文本解释为仓库边界允许或拒绝结论。

### 未验证假设

严格 UTF-8、单次解码、编码 `/` 与 `\` 的拒绝及原始 `%` 偏移都是本 Spike 的候选规则，是否适合长期 API、真实调用方或其他字符集尚未验证。单次解码后仍呈 `%HH` 外形的文本是否需要独立双编码检测层，以及该层与后续路径处理如何组合，仍是证据基线中的 U01 未决项；本夹具不作选择，也不构成已批准的 Specry 可移植性或安全政策。

### 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json
```

该命令只验证 JSON 语法，不验证候选解码行为。

## URL percent escape 解码策略无效夹具（任务 5.5）

`fixtures/url-percent-escape-解码策略-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `cases[0].path`，并由 `cases[0].invalid_field = "path"` 明确指出。其值 `docs/bad%2.txt` 在从零开始的偏移 `8` 处包含 `%`，其后只有 `2` 一个 ASCII 十六进制数字，随后即 `.`，违反每个 `%` 后必须恰好有两个 ASCII 十六进制数字的候选输入约束。

本夹具复用有效夹具的 `schema_version`、`path_syntax`、`cases[].id` 和 `cases[].path`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `cases[].invalid_field` | 相对当前案例对象的无效字段路径；本例为 `path`，对应 `cases[0].path`。 |
| `cases[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `path` 中偏移 `8` 的 `%` 后不足两个 ASCII 十六进制数字。 |

### 观察结果

从仓库根目录实际运行下方 JSON 校验命令，退出码为 `0` 并输出格式化 JSON。该结果只证明夹具语法可解析，不是当前解码实现对无效输入的拒绝观察。

### 限制

`expected_rejection_reason` 是依据候选输入契约记录的预期，不是稳定诊断码、错误位置契约或当前 `decode_url_percent_escapes` 的实测输出。本任务不修改解码实现或行为测试；JSON 语法解析不验证该预期拒绝原因，也不访问文件系统或网络。

### 未验证假设

拒绝畸形 percent escape 及使用原始 `%` 的偏移定位缺陷来自本 Spike 的候选契约。这些规则是否适合长期 API、真实调用方或完整 URL 上下文尚未验证；本夹具不构成已批准的 Specry 架构、生产 API 或安全政策。

### 本地验证

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json
```

## URL percent escape 解码策略边界实验（任务 5.7）

`tests/test_url_percent_escape_解码策略.py` 使用本地合成输入验证空串、原始输入长度上限两侧和 Unicode 解码。`src/url_percent_escape_解码策略.py` 中的 `MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的原始完整 `path` 上限，单位是解码前 Python `len(path)` 计数的 Unicode code point，不是解码后长度、UTF-8 字节数、操作系统路径上限或已批准的 Specry 限制。

| 合成输入 | 预期处理 |
| --- | --- |
| 空字符串 | 解码函数抛出精确消息的 `ValueError`；诊断返回 `empty_path`，`offset = 0` 表示空输入的插入点。 |
| `"docs/" + "%C3%A9" * 681 + "é" * 5`，原始总长 4096 | 恰好达到实验上限；输出 `"docs/" + "é" * 686`，输出长度 691，诊断列表为空。 |
| 上一输入再追加一个 `界`，原始总长 4097 | 解码函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，`offset = 4096`。 |
| `共享/e%CC%81/%F0%9F%93%81/認証/🚀` | 输出 `共享/e\u0301/📁/認証/🚀`；`e\u0301` 仍为两个 code point，不执行 NFC，四字节 UTF-8 escape 解码为单个非 BMP 字符。 |

### 观察结果

从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 101 tests in 1.097s`、`OK`，退出码为 `0`。三个新增测试分别精确断言空串、4096/4097 原始 code point 上限两侧和 Unicode 输入的预期处理；既有测试仍通过。耗时只是本次环境观察，不是固定断言。

### 限制

这些结果只覆盖本地合成字符串，不是真实文件系统、跨平台实机、真实项目分布或完整 URL 标准验证。4096/4097 边界只验证本实验常量；Unicode 案例只验证严格 UTF-8 解码和不执行 NFC，不验证 Unicode 等价或跨平台碰撞。空串和超长诊断短路返回，未验证它们与其他 percent escape 缺陷的多诊断组合。解码成功不表示路径有效、存在、可访问、位于仓库内或通过 linter。

### 未验证假设

该实验上限、按原始完整输入计长及空串由解码层拒绝是否适合真实调用方尚未验证。`ValueError` 与结构化诊断并行、边界诊断短路及不执行 NFC 是否适合长期 API 也未决定。双编码检测和各转换层的组合仍是证据基线中的 U01；完整观察、限制、未验证假设和复现说明见 `docs/research/spike-07-path-linter-portability/findings/url-percent-escape-解码策略-boundaries.md`。

### 本地验证

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## 混合斜杠规范化有效夹具（任务 4.2）

`fixtures/混合斜杠规范化-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/混合斜杠规范化.md` 中 Acceptance 的六个候选验收例。这里的 `M` 仅指该基线定义的纯词法规范化候选函数；本任务不实现 `M`。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `path_syntax` | 输入语法标识，目前固定为 `mixed-separator-lexical`；`path` 是非空且不含 NUL 的字符串，仅在本候选模型内把 `/` 和 `\` 都视为分隔符。 |
| `cases` | 合成案例数组；每个案例独立描述一次候选规范化。 |
| `cases[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `cases[].path` | 符合候选输入约束的原始字符串，可以使用正斜杠、反斜杠或二者混用。 |
| `cases[].expected_normalized` | 候选函数 `M(path)` 的精确预期输出；把每个反斜杠替换为正斜杠，其余字符保持原值和顺序。 |

### 字段关系

对每个案例，后续实现应逐字段验证 `M(path) == expected_normalized`，并验证重复调用结果相同、幂等性 `M(expected_normalized) == expected_normalized`，以及输入输出的 Unicode code point 数相同。除 `\` 到 `/` 的一对一替换外，`expected_normalized` 不得增加、删除或重排字符。

六条案例覆盖混合分隔符、统一正斜杠不变、统一反斜杠转换、Windows drive 与 UNC 形态的词法转换，以及 Unicode 和已有重复正斜杠的原样保留。JSON 中的 `\\` 表示一个反斜杠字符；夹具不执行这些候选行为断言。

### 观察结果

本任务只新增本地合成 JSON 和本说明，没有创建或运行 `M` 原型及规范化行为测试。六条 `expected_normalized` 值来自上述证据基线的候选预期，不是已观察到的实现输出。从仓库根目录实际运行下方本地验证命令，退出码为 `0` 并输出格式化 JSON；这只是语法解析观察。

### 限制

文件名中的“有效”只表示 `path` 符合当前候选输入约束，不表示它符合 POSIX、Windows drive 或 UNC 的完整语法，也不表示路径存在、可访问、位于仓库根目录内或通过 linter。夹具不访问文件系统或网络，不执行 percent decoding、Unicode normalization、大小写折叠、dot segment 消解、重复分隔符合并、末尾分隔符删除、anchor 分类或符号链接解析。真实 POSIX 文件名中的反斜杠可以是普通字符，本候选模型不据此推断真实文件身份。

### 未验证假设

以 `/` 作为统一输出、逐字符等长替换及其确定性和幂等性，只是本 Spike 的最小候选规则，是否适合长期 API 或真实调用方尚未验证。独立规范化与既有成对比较器的 `mixed_separator` 拒绝如何组合、由哪一层负责最终裁决，仍是证据基线中的 U01 未决项；本夹具不作选择，也不构成已批准的 Specry 可移植性或安全政策。

### 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json
```

该命令只验证 JSON 语法，不验证候选规范化行为。

## 混合斜杠规范化无效夹具（任务 4.5）

`fixtures/混合斜杠规范化-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `cases[0].path`，并由 `cases[0].invalid_field = "path"` 明确指出。该非空字符串同时包含正斜杠、反斜杠和一个 NUL（`U+0000`）；其中 NUL 违反 `mixed-separator-lexical` 候选输入必须是非空且不含 NUL 的字符串这一约束。

本夹具复用有效夹具的 `schema_version`、`path_syntax`、`cases[].id` 和 `cases[].path`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `cases[].invalid_field` | 相对当前案例对象的无效字段路径；本例为 `path`，对应 `cases[0].path`。 |
| `cases[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `path` 含 NUL（`U+0000`），因而不符合候选输入约束。 |

### 观察结果

从仓库根目录实际运行下方 JSON 校验命令，退出码为 `0` 并输出格式化 JSON。该结果只证明夹具语法可解析，不是当前规范化实现对无效输入的拒绝观察。

### 限制

`expected_rejection_reason` 是依据候选输入契约记录的预期，不是稳定诊断码、错误位置或当前 `normalize_mixed_separators` 的实测输出。本任务不修改规范化实现或行为测试；JSON 语法解析不验证该预期拒绝原因，也不访问文件系统或网络。

### 未验证假设

把 NUL 排除在输入域之外来自本 Spike 的候选契约。真实调用方是否需要该限制、应由哪一层执行拒绝，以及相应诊断形式均未验证；本夹具不构成已批准的 Specry 架构、生产 API 或安全政策。

### 本地验证

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-invalid.json
```

## 混合斜杠规范化边界实验（任务 4.7）

`tests/test_混合斜杠规范化.py` 使用本地合成输入验证空串、长度上限两侧和 Unicode 原样保留。`src/混合斜杠规范化.py` 中的 `MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的完整 `path` 上限，单位是 Python `len(path)` 计数的 Unicode code point，不是操作系统路径上限或已批准的 Specry 限制。

| 合成输入 | 预期处理 |
| --- | --- |
| 空字符串 | 规范化函数抛出精确消息的 `ValueError`；诊断返回 `empty_path`，`offset = 0` 表示空输入的插入点。 |
| `"docs\\draft/" + "界" * 4085`，总长 4096 | 恰好达到实验上限；输出 `"docs/draft/" + "界" * 4085`，满足幂等和等长，诊断列表为空。 |
| 上一输入再追加一个 `界`，总长 4097 | 规范化函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，`offset = 4096`。 |
| `共享\e\u0301/📁\認証/🚀`（`e\u0301` 为 Python 转义） | 输出 `共享/e\u0301/📁/認証/🚀`；组合 acute accent、非 BMP 字符和汉字逐字保留，不执行 Unicode normalization。 |

### 观察结果

从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 75 tests in 0.820s`、`OK`，退出码为 `0`。三个新增测试分别精确断言空串、4096/4097 code point 上限两侧和 Unicode 输入的预期处理；既有 72 项测试仍通过。耗时只是本次环境观察，不是固定断言。

### 限制

这些结果只覆盖本地合成字符串，不是真实文件系统、跨平台实机或真实项目分布验证。4096/4097 边界只验证本实验常量；Unicode 案例只验证逐字保留，不验证 NFC/NFD 等价或大小写等价。空串和超长诊断短路返回，规范化函数仍不会自动依据 NUL 诊断拒绝输入，也不给出仓库边界 allow/reject 结论。

### 未验证假设

该实验上限及其按完整输入计长的方式是否适合真实调用方尚未验证。`ValueError` 与结构化诊断并行、边界诊断短路及普通 Unicode 段逐字保留是否适合长期 API 也未决定。独立规范化与既有成对比较器的 `mixed_separator` 拒绝如何组合仍是 U01；完整观察、限制、未验证假设和复现说明见 `docs/research/spike-07-path-linter-portability/findings/混合斜杠规范化-boundaries.md`。

### 本地验证

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## UNC 网络路径识别有效夹具（任务 3.2）

`fixtures/unc-网络路径识别-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/unc-网络路径识别.md` 中 Acceptance 的四个候选验收例。这里的 `U` 仅指该基线定义的纯词法识别候选函数；本任务不实现 `U`。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `path_syntax` | 输入语法标识，目前固定为 `unc-lexical`；输入约束以证据基线为准。 |
| `cases` | 合成案例数组；每个案例独立描述一次候选 UNC 词法识别。 |
| `cases[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `cases[].path` | 符合候选输入语法的原始 UNC 字符串，只使用反斜杠作为分隔符。 |
| `cases[].expected` | 候选函数 `U(path)` 的完整预期输出字典。 |
| `cases[].expected.server` | 开头两个反斜杠之后、下一个反斜杠之前的原始 server 段。 |
| `cases[].expected.share` | 紧随 server 分隔符之后的原始 share 段。 |
| `cases[].expected.anchor` | 由两个前导反斜杠、`server`、一个反斜杠和 `share` 按原大小写拼接的 share 前缀，不带末尾分隔符。 |
| `cases[].expected.remainder` | share 之后去掉一个分隔符并逐字保留的输入部分；没有其余部分时为 `""`，且不含前导分隔符。 |
| `cases[].expected.kind` | remainder 为空时为 `unc-share-root`，否则为 `unc-path`。 |
| `cases[].expected.is_absolute` | 仅在本候选模型中，两种完整 UNC 输入均为 `true`。 |

### 字段关系

对每个案例，后续实现应逐字段验证 `U(path) == expected`，并验证重复调用结果相同。share 根必须满足 `anchor == path`；含 remainder 的案例必须满足 `anchor + "\\" + remainder == path`。`kind` 由 remainder 是否为空唯一确定，`is_absolute` 对两种 `kind` 均为 `true`。

四条案例覆盖有无 remainder、server/share 大小写与 Unicode 原样保留，以及 server/share 中的连字符、数字和点号。JSON 中的 `\\` 表示一个反斜杠字符；`""` 表示空字符串。

### 观察结果

本任务只新增本地合成 JSON 和本说明，没有创建或运行 `U` 原型及识别行为测试。四条 `expected` 值来自上述证据基线的候选预期，不是已观察到的实现输出。从仓库根目录实际运行下方本地验证命令，退出码为 `0` 并输出格式化 JSON；这只是语法解析观察。

### 限制

文件名中的“有效”只表示 `path` 符合当前候选输入语法，不表示路径存在、可连接、可访问、位于仓库根目录内或通过 linter。夹具不访问文件系统或网络，不解析 DNS/NetBIOS 名称、SMB 连接或凭据，也不给出仓库边界 allow/reject 结论。正斜杠、混合斜杠、extended/device UNC、dot segment、重复或末尾分隔符、大小写等价、Unicode normalization 和真实文件身份均不在本夹具范围内。

### 未验证假设

六字段输出、无末尾分隔符的候选 `anchor` 及 `is_absolute = true` 只是本 Spike 的最小候选规则，是否适合长期 API 或真实调用方尚未验证。UNC anchor 应如何参与仓库边界与等价裁决仍是证据基线中的 U01 未决项；本夹具不作选择，也不构成已批准的 Specry 可移植性、安全或网络访问政策。

### 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json
```

该命令只验证 JSON 语法，不验证候选识别行为。

## UNC 网络路径识别无效夹具（任务 3.5）

`fixtures/unc-网络路径识别-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `cases[0].path`，并由 `cases[0].invalid_field = "path"` 明确指出。其 JSON 值 `"\\\\server\\\\share"` 表示字符串 `\\server\\share`：server 后连续出现两个反斜杠，按第一个反斜杠分隔后得到空 share，违反候选输入契约中“非空 server、单个反斜杠、非空 share 依次排列”的约束。

本夹具复用有效夹具的 `schema_version`、`path_syntax`、`cases[].id` 和 `cases[].path`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `cases[].invalid_field` | 相对当前案例对象的无效字段路径；本例为 `path`，对应 `cases[0].path`。 |
| `cases[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `path` 中 server 后的连续反斜杠导致空 share。 |

### 观察结果

从仓库根目录实际运行下方 JSON 校验命令，退出码为 `0` 并输出格式化 JSON；运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际结果为 `Ran 47 tests`、`OK`。这些结果只证明夹具可解析且既有测试通过，不是当前实现对无效输入的拒绝观察。

### 限制

`expected_rejection_reason` 是依据候选输入契约记录的预期，不是稳定诊断码、错误位置或当前 `recognize_unc_path` 的实测输出。本任务不修改识别实现或行为测试；JSON 语法解析和既有套件通过均不验证该预期拒绝原因，也不访问真实文件系统或网络共享。

### 未验证假设

把空 share 和 server 后的连续分隔符排除在输入域之外，是本 Spike 为隔离传统 UNC 词法识别而采用的候选约束。真实调用方是否需要该限制、应由哪一层执行拒绝，以及相应诊断形式均未验证；本夹具不构成已批准的 Specry 架构、生产 API 或网络访问政策。

### 本地验证

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## UNC 网络路径识别诊断契约（任务 3.6）

`src/unc_网络路径识别.py` 中的 `diagnose_unc_path(path)` 返回字典列表。每项包含稳定错误码 `code`、字段名 `path`、从零开始的 Python 字符串偏移 `offset`，以及以 `path[offset]` 开头的完整 `message`。结果按 `(offset, code, message)` 升序排列。

| 错误码 | 触发条件 | 位置 |
| --- | --- | --- |
| `empty_share` | server 后连续出现两个反斜杠，使 share 为空。 | 产生空 share 的第二个反斜杠在原输入中的偏移；此时无法确定后续 remainder，报告该诊断后停止检查。 |
| `empty_segment` | remainder 中连续的反斜杠产生空段。 | 产生该空段的反斜杠在原输入中的偏移。 |
| `trailing_separator` | remainder 以 `\` 结尾，产生空尾段。 | remainder 末尾反斜杠在原输入中的偏移。 |

无效夹具测试精确断言 `empty_share`、`path`、偏移 `9` 和完整消息；合成输入 `\\server\share\docs\\guide\` 的测试精确断言偏移 `20` 的 `empty_segment` 先于偏移 `26` 的 `trailing_separator`，并断言两次调用结果相同。四个有效夹具案例均返回空诊断列表。实测观察、限制、未验证假设及复现命令见 `docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别-diagnostics.md`。

## UNC 网络路径识别边界实验（任务 3.7）

`tests/test_unc_网络路径识别.py` 使用本地合成输入验证空串、长度上限两侧和 Unicode 原样保留。`src/unc_网络路径识别.py` 中的 `MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的完整 `path` 上限，单位是 Python `len(path)` 计数的 Unicode code point，不是操作系统路径上限或已批准的 Specry 限制。

| 合成输入 | 预期处理 |
| --- | --- |
| 空字符串 | 识别函数抛出精确消息的 `ValueError`；诊断返回 `empty_path`，`offset = 0`。 |
| `"\\\\server\\share\\" + "界" * 4081`，总长 4096 | 恰好达到实验上限；识别为 `unc-path`，remainder 为 4081 个 `界`，诊断列表为空。 |
| 上一输入再追加一个 `界`，总长 4097 | 识别函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，`offset = 4096`。 |
| `\\Server\e\u0301\📁\認証\🚀`（`e\u0301` 为 Python 转义） | 六字段结果逐字保留组合 acute accent、非 BMP 字符和汉字，不执行 Unicode normalization。 |

### 观察结果

从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 52 tests in 0.716s`、`OK`，退出码为 `0`。三个新增测试分别精确断言空串、4096/4097 code point 上限两侧和 Unicode 输入的预期处理；既有 49 项测试仍通过。耗时只是本次环境观察，不是固定断言。

### 限制与未验证假设

这些结果只覆盖本地合成字符串，不是 Windows 实机、文件系统、SMB 或真实项目分布验证。4096/4097 边界只验证本实验常量；Unicode 案例只验证逐字保留，不验证 NFC/NFD 等价或大小写等价。识别函数仍不给出仓库边界 allow/reject 结论。

该实验上限及其按完整输入计长的方式是否适合真实调用方尚未验证。`ValueError` 与结构化诊断并行、边界诊断短路及普通 Unicode 段逐字保留是否适合长期 API 也未决定。完整观察、限制、未验证假设和复现说明见 `docs/research/spike-07-path-linter-portability/findings/unc-网络路径识别-boundaries.md`。

### 本地验证

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## Windows drive 与根目录语义有效夹具（任务 2.2）

`fixtures/windows-drive-与根目录语义-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/windows-drive-与根目录语义.md` 中 Acceptance 的七个候选验收例。这里的 `W` 仅指该基线定义的纯词法分类候选函数；本任务不实现 `W`。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `path_syntax` | 输入语法标识，目前固定为 `windows-drive-lexical`；输入约束以证据基线为准。 |
| `cases` | 合成案例数组；每个案例独立描述一次候选词法分类。 |
| `cases[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `cases[].path` | 符合候选输入语法的原始字符串，只使用反斜杠作为分隔符。 |
| `cases[].expected` | 候选函数 `W(path)` 的完整预期输出字典。 |
| `cases[].expected.drive` | 输入开头保留原字母的 ASCII drive 与冒号；无 drive 时为 `""`。 |
| `cases[].expected.root` | 紧随 drive 的根分隔符，或无 drive 时开头的根分隔符；无 root 时为 `""`。 |
| `cases[].expected.anchor` | `drive + root` 的拼接结果。 |
| `cases[].expected.kind` | `drive-absolute`、`drive-relative`、`rooted-without-drive` 或 `relative`。 |
| `cases[].expected.remainder` | 去掉 `anchor` 后逐字保留的输入部分，可以为 `""`。 |
| `cases[].expected.is_absolute` | 仅在本候选模型中，`kind == "drive-absolute"` 时为 `true`，否则为 `false`。 |

### 字段关系

对每个案例，后续实现应逐字段验证 `W(path) == expected`，并验证重复调用结果相同。每例必须满足 `anchor == drive + root` 和 `anchor + remainder == path`。`kind` 由 drive/root 的组合唯一确定：两者都有为 `drive-absolute`，只有 drive 为 `drive-relative`，只有 root 为 `rooted-without-drive`，两者皆无为 `relative`；`is_absolute` 只对 `drive-absolute` 为 `true`。

七条案例覆盖四种 `kind`、有无 remainder，以及 drive/root 各自为空的组合。JSON 中的 `\\` 表示一个反斜杠字符；`""` 表示空字符串。

### 观察结果

本任务只新增本地合成 JSON 和本说明，没有创建或运行 `W` 原型及分类行为测试。七条 `expected` 值来自上述证据基线的候选预期，不是已观察到的实现输出。从仓库根目录实际运行下方本地验证命令，退出码为 `0` 并输出格式化 JSON；这只是语法解析观察。

### 限制

文件名中的“有效”只表示 `path` 符合当前候选输入语法，不表示路径存在、可访问、位于仓库根目录内或通过 linter。夹具不访问文件系统，不读取当前目录或当前 drive，也不解析 drive-relative 和 rooted-without-drive 输入所缺少的上下文。UNC/device 前缀、混合斜杠、dot segment、Unicode normalization、大小写等价和符号链接均不在本夹具范围内。

### 未验证假设

六字段输出及 `is_absolute = (drive 与 root 同时存在)` 只是本 Spike 的最小候选规则，是否适合长期 API 或真实调用方尚未验证。缺少完整自有 anchor 的输入应直接拒绝还是结合显式上下文裁决，仍是证据基线中的 U01 未决项；本夹具不作选择，也不构成已批准的 Specry 可移植性政策。

### 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json
```

该命令只验证 JSON 语法，不验证候选分类行为。

## Windows drive 与根目录语义无效夹具（任务 2.5）

`fixtures/windows-drive-与根目录语义-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `cases[0].path`，并由 `cases[0].invalid_field = "path"` 明确指出。其 JSON 值 `"C:\\repo\\"` 表示字符串 `C:\repo\`：去掉 anchor `C:\` 后，remainder 为 `repo\`，末尾分隔符产生空尾段，违反候选输入契约中“remainder 要么为空，要么由非空普通段以单个反斜杠连接”的约束。

本夹具复用有效夹具的 `schema_version`、`path_syntax`、`cases[].id` 和 `cases[].path`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `cases[].invalid_field` | 相对当前案例对象的无效字段路径；本例为 `path`，对应 `cases[0].path`。 |
| `cases[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `path` 的 remainder 以反斜杠结尾并产生空尾段。 |

### 观察结果

从仓库根目录实际运行下方 JSON 校验命令，退出码为 `0` 并输出格式化 JSON；运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际结果为 `Ran 23 tests`、`OK`。这些结果只证明夹具可解析且既有测试通过，不是当前实现对无效输入的拒绝观察。

### 限制

`expected_rejection_reason` 是依据候选输入契约记录的预期，不是稳定诊断码、错误位置或当前 `classify_windows_drive_path` 的实测输出。本任务不修改分类实现或行为测试；JSON 语法解析和既有套件通过均不验证该预期拒绝原因。

### 未验证假设

把 remainder 末尾分隔符排除在输入域之外，是本 Spike 为隔离 drive/root 词法分类而采用的候选约束。真实调用方是否需要该限制、应由哪一层执行拒绝，以及相应诊断形式均未验证；本夹具不构成已批准的 Specry 架构或生产 API。

### 本地验证

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-invalid.json
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## Windows drive 与根目录语义诊断契约（任务 2.6）

`src/windows_drive_与根目录语义.py` 中的 `diagnose_windows_drive_path(path)` 返回字典列表。每项包含稳定错误码 `code`、字段名 `path`、从零开始的 Python 字符串偏移 `offset`，以及以 `path[offset]` 开头的完整 `message`。结果按 `(offset, code, message)` 升序排列。

| 错误码 | 触发条件 | 位置 |
| --- | --- | --- |
| `trailing_separator` | 去掉 anchor 后的 remainder 以 `\` 结尾，产生空尾段。 | remainder 末尾反斜杠在原输入中的偏移。 |
| `empty_segment` | remainder 中连续的反斜杠产生空段。 | 产生该空段的反斜杠在原输入中的偏移。 |

### 观察结果

从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际结果为 `Ran 25 tests`、`OK`。无效夹具测试精确断言 `trailing_separator`、`path`、偏移 `7` 和完整消息；合成输入 `C:\repo\\docs\` 的测试精确断言偏移 `8` 的 `empty_segment` 先于偏移 `13` 的 `trailing_separator`，并断言两次调用结果相同。七个有效夹具案例均返回空诊断列表。

### 限制

当前诊断只覆盖 remainder 末尾分隔符和连续反斜杠产生的空段，不表示其他输入约束均已验证。`classify_windows_drive_path` 仍只分类，不会自动依据这些诊断拒绝输入；偏移是 Python 字符串位置，不是字节偏移或显示列号。上述结果来自本地合成测试，不是 Windows 实机或文件系统验证。

### 未验证假设

两个错误码、字段结构和排序键仅在本 Spike 的合成测试中稳定，是否适合长期生产 API 尚未验证。对同一物理缺陷同时报告空段和末尾分隔符是否符合真实调用方需求也未验证；本契约不构成已批准的 Specry 架构。

### 本地验证

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## Windows drive 与根目录语义边界实验（任务 2.7）

`tests/test_windows_drive_与根目录语义.py` 使用四个本地合成输入验证空串、长度上限两侧和 Unicode 原样保留。`src/windows_drive_与根目录语义.py` 中的 `MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的完整 `path` 上限，包含 drive 和 root，单位是 Python `len(path)` 计数的 Unicode code point，不是 UTF-16 code unit、UTF-8 字节数、操作系统路径上限或已批准的 Specry 限制。

| 合成输入 | 预期处理 |
| --- | --- |
| 空字符串 | 分类函数抛出精确消息的 `ValueError`；诊断返回 `empty_path`，`offset = 0` 表示空输入的插入点。 |
| `"C:\\" + "界" * 4093`，总长 4096 | 恰好达到实验上限；分类为 `drive-absolute`，`anchor = "C:\\"`，remainder 为 4093 个 `界`，诊断列表为空。 |
| 上一输入再追加一个 `界`，总长 4097 | 分类函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，指向首个越界 code point 的 `offset = 4096`。 |
| `C:\e\u0301\📁\認証\🚀` | 保持 `C:\` anchor 和 `drive-absolute` 分类；remainder 逐字保留组合 acute accent、非 BMP 字符和汉字，不执行 Unicode normalization。 |

### 观察结果

从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 28 tests`、`OK`。三个新增测试分别精确断言空串的异常消息和完整诊断、4096/4097 code point 上限两侧的完整分类或诊断，以及 Unicode 输入的六字段分类和空诊断列表；既有 25 项测试仍通过。空串和超长输入的诊断函数在边界处直接返回，不继续检查 remainder 中的其他词法缺陷。

### 限制

这些结果只覆盖本地合成字符串，不是 Windows 实机、文件系统或真实项目分布验证。4096/4097 边界只验证本实验常量，不断言 Windows `MAX_PATH`、扩展长度路径或任何操作系统限制。Unicode 案例只验证逐字保留，不验证 NFC/NFD 等价、大小写等价、保留设备名或文件身份。`classify_windows_drive_path` 仍不给出仓库边界 allow/reject 结论。

### 未验证假设

4096 code point 上限及其按完整输入计长的方式是否适合真实调用方尚未验证。`ValueError` 与结构化诊断并行、边界诊断短路的处理方式是否适合长期 API 尚未验证。普通 Unicode 段逐字保留是否满足后续规范化或跨平台碰撞要求也未决定；这些规则不构成已批准的 Specry 架构或生产 API。

### 本地验证

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

## POSIX dot segment 归一化有效夹具

`fixtures/posix-dot-segment-归一化-valid.json` 收录证据基线 `docs/research/spike-07-path-linter-portability/topics/posix-dot-segment-归一化.md` 中的六个候选验收例。这里的 `N` 仅指该基线定义的纯词法归一化候选函数。

### 字段

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本夹具结构的版本，目前固定为 `1`。 |
| `path_syntax` | 输入语法，目前固定为 `relative-posix`：非空相对路径，以 `/` 分段，不含反斜杠或空段。 |
| `cases` | 合成案例数组；每个案例独立描述一次候选归一化。 |
| `cases[].id` | 案例的唯一稳定标识，用于定位后续断言或诊断。 |
| `cases[].path` | 符合上述输入语法的原始字符串，可包含普通段、`.` 和 `..`。 |
| `cases[].expected_normalized` | 候选函数 `N(path)` 的精确预期输出；普通段保持原字符串，未匹配的前导 `..` 保留，空结果以 `.` 表示。 |

### 字段关系

对每个案例，后续实现应验证 `expected_normalized == N(path)`，并验证幂等性 `N(expected_normalized) == expected_normalized`。六条案例共同覆盖删除 `.`、抵消 `普通段/..`、保留未匹配前导 `..`、空结果和连续父目录段边界。

文件名中的“有效”只表示 `path` 符合当前候选输入语法，不表示输出位于仓库根目录内，也不表示路径存在、可访问或通过 linter。

## POSIX dot segment 归一化无效夹具

`fixtures/posix-dot-segment-归一化-invalid.json` 收录一个本地合成的明确无效输入。唯一无效字段是 `cases[0].path`：其值 `/capabilities/./en` 以 `/` 开头，违反 `relative-posix` 输入必须是不以 `/` 开头的非空相对路径这一候选约束。

本夹具复用有效夹具的 `schema_version`、`path_syntax`、`cases[].id` 和 `cases[].path`，并增加以下字段：

| 字段 | 含义 |
| --- | --- |
| `cases[].invalid_field` | 相对当前案例对象的无效字段路径；本例为 `path`，对应 `cases[0].path`。 |
| `cases[].expected_rejection_reason` | 预期拒绝原因；本例明确指出 `path` 以 `/` 开头，因而不是相对 POSIX 输入。 |

### 诊断契约（任务 1.6）

`src/posix_dot_segment_归一化.py` 中的 `diagnose_posix_path(path)` 返回字典列表。每项包含稳定错误码 `code`、字段名 `path`、从零开始的 Python 字符串偏移 `offset`，以及以 `path[offset]` 开头的 `message`。结果按 `(offset, code, message)` 升序排列。

| 错误码 | 触发条件 | 位置 |
| --- | --- | --- |
| `absolute_path` | `path` 以 `/` 开头。 | `path[0]` |
| `backslash_not_allowed` | `path` 包含反斜杠。 | 每个反斜杠各自的 `path[offset]` |

## 边界实验（任务 1.7）

`tests/test_posix_dot_segment_归一化.py` 使用四个本地合成输入验证空串、长度上限和 Unicode。`src/posix_dot_segment_归一化.py` 中的 `MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的输入上限，单位是 Python `len(path)` 计数的 Unicode code point，不是 UTF-8 字节数、操作系统 `PATH_MAX` 或已批准的 Specry 限制。

| 合成输入 | 预期处理 |
| --- | --- |
| 空字符串 | `N` 抛出精确消息的 `ValueError`；诊断返回 `empty_path`，`offset = 0` 表示空输入的插入点。 |
| `"界" * 4096` | 恰好达到实验上限，`N` 原样返回，诊断列表为空。 |
| `"界" * 4097` | `N` 抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，指向首个越界 code point 的 `offset = 4096`。 |
| `e\u0301/./📁/認証/../🚀` | 输出 `e\u0301/📁/🚀`；组合序列和非 BMP 字符原样保留，仅消解 dot segment，并验证幂等性。 |

## 任务 1.7 时观察

- 从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 7 tests`、`OK`。
- 六条有效合成案例的精确归一化结果、幂等性和空诊断列表均通过测试。
- 无效夹具的绝对路径输入产生一条 `absolute_path` 诊断；测试精确断言错误码、`path`、`offset = 0` 和完整消息。
- 合成输入 `/a\b\c` 产生位于 `0`、`2`、`4` 的三条诊断；测试断言完整列表顺序及两次调用的结果完全相同。
- 空串、4096/4097 code point 长度边界和 Unicode 案例均通过上述精确断言；上限两侧及 Unicode 结果不是只检查异常类型或宽松包含关系。

## 限制

- 绝对路径和反斜杠诊断仍与 `N` 分离；`N` 目前只自动拒绝空串和超过本实验长度上限的输入，不表示其他无效输入会被它自动拒绝。
- 当前诊断覆盖空串、超长输入、绝对路径和反斜杠；空段、NUL 及其他边界仍待后续任务验证，不能把这些测试描述为完整输入域验证。
- 归一化仅限纯词法字符串处理，不访问文件系统，不解析符号链接，不处理 Windows drive、UNC、percent-encoding、Unicode normalization 或仓库边界。Unicode 案例只验证逐字保留，不验证 NFC/NFD 等价性。
- 保留未匹配前导 `..` 的案例只验证候选词法结果，不构成仓库边界或安全裁决。

## 未验证假设

- 四个诊断码、字段结构和排序键仅在本 Spike 的合成测试中稳定，是否适合真实调用方或长期生产 API 尚未验证。
- 4096 code point 上限只是为了让上限两侧可重复测试而设定的实验常量；其生产合理性、与真实文件系统限制的关系及所需配置方式均未验证。
- `ValueError` 与结构化诊断并行的边界处理方式是否适合长期调用方尚未验证。
- Python 字符串偏移可精确定位本实验输入，但它不是字节偏移或显示列号；其他调用方是否需要这些坐标仍未确定。
- 未匹配前导 `..` 应由归一化器还是后续 linter 拒绝仍是证据基线中的 U01 未决项。
- 普通段逐字保留是否适合真实调用方尚未验证；本夹具不推断真实项目路径分布。

## 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

JSON 命令只验证夹具语法；`unittest` 命令验证候选归一化、精确诊断和稳定排序。全部输入均为本地合成数据，不需要外部服务或凭据。

## 固定种子 mutation corpus（任务 1.11）

`src/topic_01_mutations.py` 是本任务的可替换实验生成器。它使用固定种子 `70111` 读取上述六个有效合成案例，为每个案例生成 POSIX、Windows drive 和 UNC 三种词法变体，并按平台及来源夹具顺序输出 18 条案例到 `fixtures/mutations/topic-01.json`。Windows 前缀以 JSON 字符串记法表示为 `"C:\\repo\\"`，UNC 前缀为 `"\\\\server\\share\\repo\\"`；这些前缀只是合成字符串模板，不断言真实文件系统行为。

| 字段 | 含义 |
| --- | --- |
| `schema_version` | 本 corpus 结构版本，目前固定为 `1`。 |
| `topic` | 来源主题，固定为 `posix-dot-segment-归一化`。 |
| `seed` | 固定伪随机种子，目前为 `70111`。 |
| `source_fixture` | 相对于本 Spike 目录的来源夹具路径。 |
| `cases[].id` | 由平台和来源案例 ID 组成的稳定标识。 |
| `cases[].family` | `posix`、`windows` 或 `unc` 词法模板。 |
| `cases[].source_case_id` | 来源有效夹具中的案例 ID。 |
| `cases[].operation` | 插入 `.`、插入 `..` 或在普通段后插入 `..` 的实验操作名。 |
| `cases[].base_path` | 应用 mutation 前的平台词法变体。 |
| `cases[].path` | 应用一次 mutation 后的路径字符串。 |

生成器只插入 dot segment，不执行归一化、仓库边界检查或平台语义转换。从仓库根目录运行以下命令可重建夹具并验证 JSON 语法：

```sh
python spikes/spike-07-path-linter-portability/src/topic_01_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务实际复验中，完整套件报告 `Ran 11 tests` 和 `OK`，其中新增 4 项 corpus 测试。两次默认生成的 SHA-256 均为 `8bc86c69396fdf34cfaa86d454c8c1b251430eba864cd7920f335acb778c044c`；独立 CLI 进程的字节比较也由测试通过。实测观察、限制和未验证假设分别记录在 `docs/research/spike-07-path-linter-portability/findings/topic-01-mutations.md`。

## 仓库根边界组合回归（任务 1.12）

`src/topic_01_repository_boundary.py` 将既有 POSIX dot-segment 归一化与一个可替换的严格根边界策略组合。`fixtures/topic-01-repository-boundary.json` 固定合成根 `/synthetic/work/repo` 及七条候选路径；`tests/test_topic_01_repository_boundary.py` 精确断言每条的 `decision`、`reason` 和 `normalized_relative`。

根内 `.` 与可抵消的 `..` 可以得到 `allow`；未匹配前导 `..` 得到 `reject / parent_directory_escape`。`/synthetic/work/repo-other/secret.md` 虽然以根字符串开头，但按完整路径段属于兄弟目录，得到 `reject / outside_repository_root`。先越界再看似重入根的路径同样被本实验策略拒绝。该行为仅是本地纯词法实验，不处理真实文件系统或符号链接，也不是已批准的 Specry 安全架构。

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务新增 2 项回归测试后，实际结果为 JSON 校验退出码 `0`，完整套件 `Ran 13 tests`、`OK`。详细案例、观察结果、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-01-repository-boundary.md`。

## 成对编码与分隔符边界（任务 1.13）

`src/topic_01_pairwise_boundaries.py` 提供独立的 `compare_path_pair(left, right)` 候选实验。`fixtures/topic-01-pairwise-boundaries.json` 固定八对合成路径，`tests/test_topic_01_pairwise_boundaries.py` 对每对的完整结果字典作精确断言：等价结果必须给出相同的左右 canonical 字符串；拒绝结果必须给出 `canonical_mismatch` 或带成员、Python 字符串偏移和完整消息的稳定转换诊断。

| 边界 | 等价对 | 拒绝对 |
| --- | --- | --- |
| percent-encoding | UTF-8 `%C3%A9` 与原始 `é` | 畸形 `%`、无效 UTF-8、编码路径分隔符 |
| Unicode normalization | NFC `é` 与 NFD `e` + 组合 acute accent | NFC 下仍不同的兼容字符 `①` 与 `1` |
| mixed separator | 统一 `\` 与统一 `/` | 单一路径内混用 `\` 和 `/` |

本实验严格按 UTF-8 解码 percent-encoding，拒绝用编码引入 `/` 或 `\`，使用 NFC，并把只含反斜杠的路径转换为 `/` 分段。`reject / canonical_mismatch` 只表示该对路径不等价，不是单路径无效或仓库越界裁决；`equivalent` 也不表示真实文件系统身份或安全允许。

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-pairwise-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务实际结果为 JSON 校验退出码 `0`，完整套件 `Ran 15 tests in 0.103s`、`OK`；耗时仅为本次观察。详细输入、实测结果、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-01-pairwise-boundaries.md`。这些规则仍是可替换的 Phase-0 实验，不是已批准的 Specry 架构或生产 API。

## 拒绝路径与建议修复安全测试（任务 1.16）

`src/topic_01_safety_suggestions.py` 复用仓库根边界判定，为拒绝结果增加不可自动应用的人工建议：`kind = manual`、`action = choose_path_within_repository_root`、`replacement_path = null`。`fixtures/topic-01-safety-suggestions.json` 固定四条父目录逃逸、看似重入和相似前缀兄弟目录案例，以及仅用于对照的危险改写。

`tests/test_topic_01_safety_suggestions.py` 精确断言完整拒绝结果，并先确认每条危险改写在当前纯词法检查器中得到 `allow`，再断言建议结果保持 `reject`、替换路径为 `null` 且完整序列化结果不含该改写。该对照不表示危险改写在真实文件系统上安全，也不验证外部消费者不会自行改写。

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-safety-suggestions.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务执行时，JSON 校验退出码为 `0`，完整套件实际为 `Ran 20 tests in 0.287s`、`OK`。详细观察、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-01-safety-suggestions.md`；本实验不是已批准的 Specry 自动修复协议或安全架构。

## Windows drive/root 固定种子 mutation corpus（任务 2.11）

`src/topic_02_mutations.py` 使用固定种子 `70211` 和局部 `random.Random`，读取 `fixtures/windows-drive-与根目录语义-valid.json` 的七个合成案例，按平台族及来源顺序生成 21 条变体到 `fixtures/mutations/topic-02.json`。输出字段与任务 1.11 的 corpus 相同；`topic` 固定为 `windows-drive-与根目录语义`，`source_fixture` 指向上述 Windows 有效夹具。

Windows 变体保留来源路径的 drive/root anchor，只在 remainder 中插入一个 `.` 或 `..`；空 remainder 的 `C:\`、`C:` 和 `\` 也各有一条变体。POSIX 模板只按来源是否有 root 决定 `/` 前缀，并以来源案例 ID 和 remainder 构造路径；UNC 模板使用 `\\server\share\repo\` 前缀及相同的可溯源尾部。后两者是为本实验构造的词法投影，不表示跨平台语义等价或真实路径转换。

从仓库根目录运行：

```sh
python spikes/spike-07-path-linter-portability/src/topic_02_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务实际生成 POSIX、Windows、UNC 各 7 条案例，JSON 校验退出码为 `0`，完整套件报告 `Ran 35 tests` 和 `OK`。连续三次默认生成的 SHA-256 均为 `4249e0f69278a0f5cf5832b8d52a27faa6f6fd2580cbc2b8403d078d8055b7cc`；新增测试还精确比较两个独立 CLI 进程及落盘夹具的字节。详细观察、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-02-mutations.md`。这些材料仍是可替换的 Phase-0 实验，不是已批准的 Specry 架构。

## Windows 仓库根边界组合回归（任务 2.12）

`src/topic_02_repository_boundary.py` 以 `PureWindowsPath.relative_to` 按完整路径段判断根包含关系，再组合既有 dot-segment 归一化与未匹配前导 `..` 检查。`fixtures/topic-02-repository-boundary.json` 固定合成根 `C:\synthetic\work\repo` 及七条 drive-absolute 候选路径；`tests/test_topic_02_repository_boundary.py` 精确断言每条的 `decision`、`reason` 和 `normalized_relative`。

根内 `.`、可抵消的 `..` 和名为 `repo-other` 的根内普通目录得到 `allow`；父目录逃逸及先越界再看似重入得到 `reject / parent_directory_escape`。`C:\synthetic\work\repo-other\secret.md` 虽然以根字符串开头，但属于兄弟目录，得到 `reject / outside_repository_root`。这些结果仅是本地纯词法合成观察，不覆盖 Windows 实机、文件系统身份或其他 drive/root 形态，也不是已批准的 Specry 安全架构。

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务新增 2 项回归测试后，实际结果为 JSON 校验退出码 `0`，聚焦测试 `Ran 2 tests`、`OK`，完整套件 `Ran 37 tests in 0.480s`、`OK`。详细案例、观察结果、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-02-repository-boundary.md`。

## Windows drive 成对编码与分隔符边界（任务 2.13）

`fixtures/topic-02-pairwise-boundaries.json` 固定八对带 `C:` drive/root 的合成路径，`tests/test_topic_02_pairwise_boundaries.py` 直接复用 `src/topic_01_pairwise_boundaries.py` 的 `compare_path_pair(left, right)`，对每对的完整结果字典作精确断言。该任务不修改 Windows drive 分类器或仓库根边界入口，也不新增生产抽象。

| 边界 | 等价对 | 拒绝对 |
| --- | --- | --- |
| percent-encoding | UTF-8 `%C3%A9` 与原始 `é` | 畸形 `%`、无效 UTF-8、编码路径分隔符 |
| Unicode normalization | NFC `é` 与 NFD `e` + 组合 acute accent | NFC 下仍不同的兼容字符 `①` 与 `1` |
| mixed separator | 全部使用 `\` 与全部使用 `/` 的同一 drive-absolute 文本 | 单一路径内混用 `\` 和 `/` |

等价结果必须给出相同的左右 canonical 字符串；拒绝结果必须给出 `canonical_mismatch` 或带成员、Python 字符串偏移和完整消息的稳定转换诊断。等价对还交换左右输入重跑，三类边界各自同时具有等价对与拒绝对。这里的 `equivalent` 只是候选词法关系，不表示仓库边界允许、真实文件系统身份或安全授权。

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-pairwise-boundaries.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_02_pairwise_boundaries.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务实际结果为 JSON 校验退出码 `0`，专项测试 `Ran 2 tests in 0.001s`、`OK`，完整套件 `Ran 39 tests in 0.476s`、`OK`；耗时仅为本次观察。详细输入、实测结果、限制和未验证假设见 `docs/research/spike-07-path-linter-portability/findings/topic-02-pairwise-boundaries.md`。这些规则仍是可替换的 Phase-0 实验，不是已批准的 Specry 架构或生产 API。
