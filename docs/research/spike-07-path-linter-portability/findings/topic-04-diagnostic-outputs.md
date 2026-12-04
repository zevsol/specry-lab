# Topic 04：混合斜杠路径解析到 JSON/SARIF 输出

本文只记录 Spike-07 任务 4.17 的可替换 Phase-0 合成实验。输出结构、字段映射、诊断与规范化的组合方式都不是已批准的 Specry 架构、生产 API 或长期诊断协议。

## 仓库观察与实验契约

- 既有 `spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py` 提供 `diagnose_mixed_separator_path` 和 `normalize_mixed_separators`；本任务复用这两个入口，不增加新的路径诊断规则。
- 新入口 `spikes/spike-07-path-linter-portability/src/topic_04_diagnostic_outputs.py` 的 `analyze_path` 先取得诊断；无诊断时执行混合斜杠规范化，有诊断时把 `normalized_path` 置为 `null`。JSON 与 SARIF 渲染都从这个分析入口生成。
- 两条命名输入及精确预期位于 `spikes/spike-07-path-linter-portability/fixtures/topic-04-diagnostic-outputs.json`，测试位于 `spikes/spike-07-path-linter-portability/tests/test_topic_04_diagnostic_outputs.py`。
- JSON 文本包含输入路径、规范化结果及既有完整诊断列表。SARIF 文本声明 `version = 2.1.0`，结果保留相同诊断顺序和消息，run 属性包含相同的路径语法、输入和规范化结果。
- JSON 的 `diagnostics[].code` 映射为 SARIF 的 `results[].ruleId`；`path` 映射为 `locations[0].physicalLocation.artifactLocation.uri`；`offset` 映射为同一位置的 `region.charOffset`。SARIF `tool.driver.rules` 按规则码排序并去重。
- 测试对渲染后的文本重新执行 `json.loads`，再逐项比较两种格式，而不是只比较内部字典。

## 合成案例与观察结果

下表中的 `\0` 表示一个 NUL（U+0000）字符；夹具使用 JSON 的 `\u0000` 转义保存该字符。

| 案例 ID | 输入 | JSON 观察 | SARIF 观察 |
| --- | --- | --- | --- |
| `multiple-nul-diagnostics-preserve-rule-and-location` | `\0docs\draft/\0guide\0.md` | 依次为 `nul_character / path / 0`、`nul_character / path / 12`、`nul_character / path / 18`；规范化结果为 `null` | 三个结果的 `ruleId`、URI、`charOffset` 和消息与 JSON 逐项一致；规则表只含一个去重后的 `nul_character` |
| `valid-unicode-mixed-path-has-no-results` | `共享\草稿//é/認証/🚀.md` | 无诊断；规范化结果为 `共享/草稿//é/認証/🚀.md`，保留重复 `/`、组合 acute accent 和其他 Unicode 字符 | `results` 为空；run 属性中的路径语法、输入和 `normalizedPath` 与 JSON 相同 |

测试还逐字重复渲染两条案例，确认同一进程内重复调用的 JSON 和 SARIF 文本完全一致。该观察只覆盖固定输入和当前纯函数实现。

## 实际运行观察

- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-diagnostic-outputs.json > /dev/null` 退出码为 `0`。
- 专项命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_04_diagnostic_outputs.py' -v` 实际报告 `Ran 2 tests in 0.001s` 和 `OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 94 tests in 1.077s` 和 `OK`；列出的 94 项测试全部为 `ok`，其中本任务新增 2 项。耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖一个三 NUL 诊断输入和一个有效 Unicode/混合斜杠输入，不证明完整输入域、真实项目分布或 `empty_path`、`path_too_long` 等其他诊断码的端到端输出行为。
- 当前 Linux 环境中的实验只做词法处理，不访问文件系统，不验证路径存在性、真实文件身份、符号链接、重解析点或仓库边界；真实 POSIX 文件名中的反斜杠可以是普通字符。
- `artifactLocation.uri = "path"` 只是既有诊断字段名的直接映射，不是实际文件 URI，也不验证工作区 URI 相对解析、百分号编码或真实工件身份。
- `offset` 原样映射为 `charOffset`，只证明两种输出的数值一致；没有验证字节偏移、UTF-16 单元、行列号或编辑器显示位置之间的转换。
- SARIF 测试验证版本字段、结果顺序、规则表、消息和位置的精确结构，但未使用外部 SARIF schema 校验器或真实 SARIF 消费工具。
- 有诊断时跳过规范化只是本原型的组合策略；空串、超长输入、仓库边界与安全建议的端到端输出均未在本任务中验证。
- 重复序列化观察不包含独立进程、不同 Python 版本或不同平台间的字节一致性证明。

## 未验证假设

- 假设既有 `path` 字段适合直接放入 SARIF `artifactLocation.uri`；长期格式是否需要独立的逻辑字段位置或真实工件 URI 尚未验证。
- 假设 Python 字符串偏移可直接作为长期 SARIF `charOffset` 契约；其对不同编码消费者的适用性尚未验证。
- 假设 SARIF run 属性是保存本实验输入和规范化结果的合适位置；长期消费者是否需要这些字段尚未验证。
- 假设无诊断才规范化、诊断驱动规则表去重以及 `level = error` 适合本实验；这些选择不构成已批准的产品决策。
- 独立规范化器与 Pair 层的 `mixed_separator` 拒绝如何组合仍是未决项；本任务没有作出长期分层或集成决定。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-diagnostic-outputs.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_04_diagnostic_outputs.py' -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是两种序列化格式中的规则码、定位及消息一致，以及完整测试套件通过；不要求固定耗时。
