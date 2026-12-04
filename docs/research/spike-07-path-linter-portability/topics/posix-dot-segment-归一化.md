# POSIX dot segment 归一化：证据基线

本文只建立 Spike-07 任务 1.1 的可替换 Phase-0 研究基线。下文的输入/输出契约和验收结果是后续原型的**候选预期**，不是既有实现观察，也不是已批准的 Specry 架构、生产 API 或仓库安全策略。

## Evidence

### 仓库来源与直接观察

| 来源路径 | 可复核的仓库观察 | 对本主题的证据边界 |
| --- | --- | --- |
| `spikes/spike-02-path-linter/fixtures/cases.json:1-4` | 既有机器可读夹具声明 `path_syntax` 为 `relative-posix`。 | 只证明既有合成输入采用相对 POSIX 字符串，不证明 dot segment 的处理行为。 |
| `spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` | 既有夹具契约要求路径非空、相对、不含反斜杠和空段，并明确排除 `.`、`..` 段。 | 说明既有 Spike-02 没有接收本主题输入的契约；不得把新案例描述为既有 linter 已验证能力。 |
| `spikes/spike-02-path-linter/path_linter.py:26-31,34-56,59-64` | `LintEntry` 使用 `PurePosixPath`；扫描器把真实路径转换为相对 `root` 的 POSIX 字符串，`lint_entries` 接收内存条目。 | 代码没有定义独立的 `.`/`..` 消解算法；类型选择本身不构成归一化语义或仓库边界证据。 |
| `spikes/spike-02-path-linter/README.md:33-40,43-55` | 既有实验声明所有路径为非空相对 POSIX 风格字符串，且不做平台路径转换；诊断使用相对路径。 | 可复用“纯数据输入、相对 POSIX 输出”的实验边界，不能复用未经测试的 dot segment 行为。 |
| `docs/research/spike-02-path-linter/findings.md:72-80` | 既有研究把路径语法、路径遍历、特殊对象和跨平台输出等价列为未决平台规则。 | 真实文件系统、符号链接和平台行为均不在本基线的已验证范围内。 |
| `docs/research/spike-05-integration-map/integration-map.md:27-35` | H03 明确记录 ID 到路径、作用域和规范化规则不存在；H06 的纯数据交接仍是提案假设。 | 不得由集成设想反推归一化责任已经分配或实现。 |
| `docs/research/spike-05-integration-map/evidence-inventory.md:214-224` | OPEN-X04 记录语义路径与 Spike-02 之间没有共同解析、转义、归一化或改名协议。 | 本文件只能新增独立实验契约，不能宣称补齐或批准了跨 Spike 协议。 |
| `openspec/changes/spike-07-path-linter-portability/specs/portable-semantic-path-validation/spec.md:9-52` | 当前 change 要求使用本地命名合成夹具、稳定诊断、可见证据边界和可运行的本地测试，并禁止外部副作用。 | 后续任务必须提供实现与测试后，才能把候选预期升级为合成实验观察。 |

### 候选输入/输出契约（尚未实现）

本主题先隔离一个纯词法函数 `N(path)`，不接入既有 Spike-02，也不访问文件系统。

**输入**

- 一个非空字符串 `path`，语法限定为相对 POSIX：使用 `/` 分段，不以 `/` 开头，不含 `\`，且不含空段。
- 段可以是普通段、`.` 或 `..`；普通段按原字符串保留。
- 本契约不处理 Windows drive、UNC、混合斜杠、percent-encoding、Unicode normalization、末尾斜杠或符号链接；这些属于其他主题或后续边界实验。

**处理与输出**

1. 按 `/` 分段，丢弃所有 `.` 段。
2. 依序处理普通段和 `..`：普通段入栈；若 `..` 前方存在可弹出的普通段，则二者抵消，否则保留这个未匹配的 `..`。
3. 用单个 `/` 连接结果段；结果为空时输出 `.`。
4. 输出仍为相对 POSIX 字符串，不含 `.` 段、空段或可抵消的 `普通段/..` 对；未匹配的前导 `..` 原样保留。
5. 对同一输入始终返回同一字符串，并满足幂等性 `N(N(path)) == N(path)`。输出只是词法结果，不表示路径位于仓库内、存在、可访问或通过 linter。

## Unknown

**U01：未匹配的前导 `..` 应由哪一层、以何种诊断拒绝？**

既有夹具在 `spikes/spike-02-path-linter/tests/test_fixtures.py:25-39` 直接排除所有 `..` 段，而当前候选词法函数会保留无法抵消的前导 `..`。仓库证据尚未回答：归一化器是否应同时承担仓库根边界拒绝，还是只返回 `../...` 并由后续 linter 结合显式 `root` 判定；对应错误码、位置及绝对路径策略也均未定义。本基线不替后续任务选择其中一种方案。

## Acceptance

以下全部是本地合成、可精确判定的**预期例**，不是已运行结果。后续实现应逐例断言输入与输出完全相等，并对每例额外断言幂等性。

| 案例 ID | 输入 `path` | 预期 `N(path)` | 判定要点 |
| --- | --- | --- | --- |
| `dot-current-directory` | `capabilities/./en/authentication` | `capabilities/en/authentication` | 删除中间 `.`，其他段不变。 |
| `dot-parent-cancels-name` | `capabilities/en/../ja/認証` | `capabilities/ja/認証` | `en/..` 抵消；非 ASCII 普通段不做其他规范化。 |
| `dot-parent-unmatched-prefix` | `../capabilities/./en` | `../capabilities/en` | 保留前导未匹配 `..`，删除后续 `.`。 |
| `dot-parent-cancels-to-current` | `capabilities/en/../..` | `.` | 所有普通段被抵消后用 `.` 表示空相对结果。 |
| `dot-parent-stacked-boundary` | `capabilities/../../outside` | `../outside` | 只抵消一个可匹配普通段，保留剩余前导 `..`；该输出不是仓库边界通过裁决。 |
| `dot-only-current` | `./.` | `.` | 多个当前目录段得到稳定的单段结果。 |

判定通过的条件是六例精确输出及六例幂等性断言全部满足；任一差异均可定位为具体案例 ID。上述例子不调用外部服务，也不依赖真实文件或目录。

## 限制

- 本任务只阅读仓库材料并建立候选契约；尚未创建或运行 Spike-07 原型、夹具或单元测试，因此没有新的实现观察或测试通过声明。
- 既有证据来自 Spike-02 的小规模合成实验和 Spike-05 的缺口清单，不是真实项目路径分布、POSIX 标准符合性测试或跨平台验证。
- 纯词法抵消不等于文件系统解析；例如存在符号链接时，词法上的 `a/..` 不必然表示解析后的同一目录。
- 相对路径、禁止空段的窄输入域是本阶段实验边界，不排除后续主题单独研究绝对路径、重复 `/` 或末尾 `/`。

## 未验证假设

- 假设“保留未匹配前导 `..`，把仓库边界裁决留给后续步骤”适合隔离实验；它尚未经过实现、诊断或安全测试验证。
- 假设先限制为非空相对 POSIX 字符串，足以让任务 1.2 至 1.4 得到确定性最小原型；这不代表该输入域足以覆盖真实调用方。
- 假设普通段可以逐字保留而不会影响本主题断言；Unicode 等价、大小写折叠和转义是否具有路径等价性仍由各自主题验证。

## 任务 1.6：稳定诊断补充

本节的诊断码与消息格式只是 Spike-07 的候选实验契约，不是已批准的 Specry 生产诊断架构。

### 合成观察

`diagnose_posix_path(path)` 返回包含 `code`、`path`、`offset`、`message` 的字典。`offset` 是从零开始的 Python 字符串索引，`message` 以对应的 `path[offset]` 开头；结果按 `(offset, code, message)` 升序排列。

| 稳定码 | 合成触发条件 | 精确位置 |
| --- | --- | --- |
| `absolute_path` | 以 `/` 开头。 | `path[0]` |
| `backslash_not_allowed` | 出现反斜杠。 | 每个反斜杠的 `path[offset]` |

从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 4 tests` 和 `OK`。测试对无效夹具断言完整诊断字典，并对 `/a\b\c` 断言偏移 `0`、`2`、`4` 的完整有序列表及重复调用一致性；既有六条有效案例的精确输出和幂等性也仍通过。

### 本任务限制

- 诊断函数独立于 `N`，尚未把输入拒绝接入归一化调用；测试不宣称无效输入会被 `N` 自动拒绝。
- 仅验证绝对路径和反斜杠两类诊断。空字符串、空段、长度上限及其他边界不在本任务实测范围内。
- 结果仅来自上述本地合成输入，不证明真实项目分布、跨平台文件系统行为、仓库边界安全或 POSIX 标准完整符合性。

### 本任务未验证假设

- 假设 `path + offset` 和排序键足以服务后续实验调用方；尚未验证外部工具是否需要字节偏移、行列号或不同排序。
- 假设这两个实验码在 Spike 内足够清晰且可稳定维护；尚未经过跨 Spike 冲突检查或生产兼容性决策。
- U01 仍未解决：本任务不为未匹配前导 `..` 添加拒绝诊断，也不决定仓库边界责任归属。

## 任务 1.7：边界值合成实验

本节只记录可替换的 Phase-0 原型实验。4096 的长度上限、诊断码和异常行为均是本 Spike 为确定性测试设置的候选约定，不是 POSIX 可移植限制或已批准的 Specry 架构。

### 合成输入与预期处理

测试位于 `spikes/spike-07-path-linter-portability/tests/test_posix_dot_segment_归一化.py`，实现位于 `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py`。长度单位明确为 Python `len(path)` 的 Unicode code point 数，不是 UTF-8 字节数。

| 合成输入 | 候选预期 |
| --- | --- |
| `""` | `normalize_posix_dot_segments` 抛出消息为 `path 必须是非空相对 POSIX 字符串。` 的 `ValueError`；`diagnose_posix_path` 返回完整 `empty_path` 诊断。空串没有可索引字符，`offset = 0` 仅表示插入点。 |
| `"界" * 4096` | 恰好达到 `MAX_PATH_CODE_POINTS = 4096`，归一化结果与输入逐字相等，诊断列表为空。 |
| `"界" * 4097` | 归一化抛出包含实际长度 4097 和上限 4096 的精确 `ValueError` 消息；诊断码为 `path_too_long`，`offset = 4096` 指向首个超过上限的 code point。 |
| `e\u0301/./📁/認証/../🚀` | 精确输出 `e\u0301/📁/🚀`，再次归一化结果不变，诊断列表为空。首段保持两个 code point，非 BMP 字符保持原值，只处理 `.` 与可抵消的 `認証/..`。 |

### 观察结果

先加入边界测试时，完整套件运行得到 `Ran 7 tests`，其中空串和超长输入两项因缺少预期诊断而失败，Unicode 与恰好 4096 code point 两项已经通过。实现空串/上限检查及对应诊断后，从仓库根目录运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际得到 `Ran 7 tests` 和 `OK`。

最终测试逐一断言空串异常及完整诊断、4096 上限点的输出和空诊断、4097 越界点的异常及完整诊断、Unicode 精确输出和幂等性。既有基础案例、绝对路径诊断、反斜杠位置和稳定排序测试也全部通过。所有输入均由本地字面量或固定重复表达式生成，没有访问外部服务或文件系统路径。

### 限制

- 4096 只是本实验选择的确定性边界，不代表 Linux、macOS、POSIX `PATH_MAX`、单段名称上限或任何生产配置；本实验没有测量操作系统限制或性能。
- 长度测试使用同一普通段重复构造，只证明该纯 Python 函数在 4096/4097 code point 处的分支行为，不证明真实项目路径分布或大规模性能。
- Unicode 案例只证明组合序列、CJK 和非 BMP 字符不被该函数改写；没有验证 NFC/NFD 等价、显示宽度、大小写折叠或文件系统行为。
- 空串的 `offset = 0` 是插入点而非实际字符位置；其他调用方能否使用这一坐标尚未验证。
- 空段、重复 `/`、末尾 `/`、NUL、`None` 及其他类型不在本次实测范围内。`N` 也尚未因绝对路径或反斜杠诊断而自动拒绝输入。

### 未验证假设

- 假设为纯词法 Spike 设置固定 4096 code point 上限有助于暴露边界分支；是否需要生产上限、上限值及配置责任均未验证。
- 假设 `ValueError` 加结构化诊断足以表达本实验边界失败；长期 API 是否应统一异常、诊断或结果类型尚未决定。
- 假设普通 Unicode 段应在本主题逐字保留；这是否满足跨平台等价性或后续 linter 需求仍由相应主题验证。
- U01 仍未解决：本任务不改变未匹配前导 `..` 的保留行为，也不决定仓库边界责任归属。
