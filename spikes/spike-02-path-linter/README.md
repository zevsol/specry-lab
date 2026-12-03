# Semantic path linter Spike：规则与夹具

本目录包含可丢弃的任务 1.1、2.1、2.2 和 2.3 实验材料。规则 ID 仅用于本 Spike，不代表已批准的 Specry 命名标准或架构。

## 结果含义

- `pass`：该夹具满足当前这一条候选机械规则，不表示整个路径或名称语义正确。
- `reject`：该夹具违反当前这一条候选机械规则。
- `ambiguous`：机械规则只能请求人工确认，不能归为通过或拒绝。

## 候选规则

| 规则 ID | 名称 | 作用范围与配置 | 当前结果 |
| --- | --- | --- | --- |
| `PL001` | 标识符格式 | 逐条检查夹具的 `identifier` 元数据；完整匹配 `SK-[0-9]{2}`，不从目录名推断标识。 | `pass` / `reject` |
| `PL002` | 作用域内标识唯一 | 以 `(parent(path), identifier)` 为键检查一组条目；`scope: parent` 表示仅在直接父目录内查重，不做全局唯一假设。 | `pass` / `reject` |
| `PL003` | 相对路径长度 | 对 `path` 的 Unicode 码点计数，包含 `/`；逐夹具配置 `max_length`，等于边界通过，超过边界拒绝。 | `pass` / `reject` |
| `PL004` | 语义名称待确认 | 当末级目录名完整匹配该夹具配置的 `ambiguous_names` 时请求人工复核；它不提供语义上的通过或拒绝。 | `ambiguous` |

## 合成夹具

`fixtures/cases.json` 是字典式夹具，不对应仓库中的真实目录。每个 case 只声明一条规则的预期结果，避免把单条规则结果误读为整棵树的裁决。

| 规则 ID | `pass` 夹具 | `reject` 夹具 | `ambiguous` 夹具 |
| --- | --- | --- | --- |
| `PL001` | `id-format-two-ascii-digits` | `id-format-rejects-one-digit`、`id-format-rejects-lowercase-prefix`、`id-format-rejects-fullwidth-digits`、`id-format-rejects-extra-suffix` | 不适用 |
| `PL002` | `scoped-duplicate-allowed-across-parents` | `scoped-duplicate-rejected-within-parent` | 不适用 |
| `PL003` | `path-length-at-configured-limit`、`path-length-counts-unicode-code-points` | `path-length-above-configured-limit` | 不适用 |
| `PL004` | 不适用 | 不适用 | `semantic-generic-names-need-review` |

格式拒绝夹具覆盖位数不足、小写前缀、全角数字和后缀；查重夹具对比同标识跨父目录与同父目录；长度夹具覆盖等于上限、超过上限一个码点以及 UTF-8 字节数不同于码点数的情况。

## 已知假设

- 所有路径均为非空、相对、使用 `/` 的 POSIX 风格字符串；夹具不验证 Windows 路径或真实文件系统行为。
- `SK-XX` 只是样例格式；两位 ASCII 数字的语法有效性不表示编号已分配或具有业务含义。
- 标识存放在独立元数据中，因此同一父目录下的两个不同路径可携带相同标识；尚未验证真实输入是否采用这种表示。
- `parent` 查重作用域、路径长度阈值及码点计数方式都是可替换的实验参数。
- 不进行 Unicode 规范化、大小写折叠或平台路径转换；这些差异可能改变结果。
- `ambiguous_names` 只是触发人工复核的合成配置，不是自然语言词表，也不证明未命中名称的语义正确。
- 英文和日文样例仅用于覆盖不同字符串，不指定任何已批准的命名语言、目录深度或日文规范。

## 只读扫描器（任务 2.1）

`path_linter.py` 提供 `scan(root, rules)`：它枚举 `root` 下的现有路径，调用注入的只读纯函数规则，并返回 `Diagnostic(rule_id, path, explanation)`。`path` 始终是相对于 `root` 的 POSIX 风格字符串；诊断按 `(path, rule_id, explanation)` 排序，与目录创建顺序和规则产生诊断的顺序无关。

规则接收 `PurePosixPath`，产生 `RuleResult(rule_id, explanation)`；扫描器负责附加相对路径。扫描器本身不写入、重命名或删除路径，也不读取文件内容。测试中的 `TEST001`、`TEST002` 仅用于验证扫描行为，不是新增的候选命名规则。

## 机械规则检查（任务 2.2）

`LintEntry(path, identifier)` 用 `PurePosixPath` 和独立标识元数据描述一个合成条目。`lint_entries(entries, *, max_path_length=None, ambiguous_names=())` 对这组内存条目执行检查，不访问文件系统；它保留 `scan(root, rules)` 的通用路径扫描接口，不从真实目录推断或读取标识元数据。

- `PL001` 使用完整匹配；有效标识不产生该规则诊断，格式不符时在对应条目路径上报告 `PL001`。
- `PL002` 以 `(entry.path.parent, entry.identifier)` 分组。组内超过一个条目时，组内每个路径都收到相同解释的诊断；同一标识仅出现在不同直接父目录时不报告重复。结果排序不依赖条目输入顺序。
- `PL003` 只在传入 `max_path_length` 时启用。长度按相对 POSIX 路径字符串的 Unicode 码点计算并包含 `/`；等于上限通过，超过上限报告实际长度和配置上限。

三条规则彼此独立，同一条目可能返回不同规则 ID 的多项诊断。机械规则诊断的 `Diagnostic.outcome` 为 `reject`。`tests/test_rules.py` 对有效/无效标识、同作用域重复/跨作用域复用、等于/超过长度上限以及 Unicode 码点边界执行实际检查。

## 含义待确认输出（任务 2.3）

向 `lint_entries` 传入 `ambiguous_names` 后，末级目录名与该配置中的字符串完整相等的条目会产生 `PL004` 诊断，其 `outcome` 明确为 `ambiguous`，解释要求人工确认含义。该结果不是 `pass`，也不是 `reject`；逆序输入仍得到相同诊断。

`ambiguous` 只描述 `PL004` 这一条规则的语义判断，不是整个条目的汇总裁决；同一条目仍可能因独立的机械规则收到 `reject`。未命中配置时不产生 `PL004`，这只表示未触发人工复核，不表示名称语义通过。

## 本地验证

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-02-path-linter/tests -v
```

测试校验夹具契约、三类机械规则的实际通过/拒绝结果、每项边界的两侧、重复项与语义诊断的输入顺序无关性、`PL004` 的 `ambiguous` 结果不属于通过或拒绝、未命中名称不产生语义裁决、通用扫描器的精确诊断输出与确定性、空目录边界，以及临时夹具扫描前后的相对路径、路径类型和文件字节一致。
