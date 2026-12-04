# Topic 01：路径解析到 JSON/SARIF 输出

本文只记录 Spike-07 任务 1.17 的可替换 Phase-0 合成实验。输出结构、字段映射和组合方式都不是已批准的 Specry 架构、生产 API 或长期诊断协议。

## 实验契约与来源

- 输入和精确预期位于 `spikes/spike-07-path-linter-portability/fixtures/topic-01-diagnostic-outputs.json`；两条案例均为本地合成数据。
- `spikes/spike-07-path-linter-portability/src/topic_01_diagnostic_outputs.py` 复用既有 `diagnose_posix_path` 和 `normalize_posix_dot_segments`，不增加新的路径诊断规则。
- `analyze_path` 先取得诊断；无诊断时执行 dot-segment 归一化，有诊断时把 `normalized_path` 置为 `null`。JSON 与 SARIF 渲染都从这个分析入口生成。
- JSON 是可序列化文本，包含输入路径、归一化结果及既有完整诊断列表。SARIF 文本声明 `version = 2.1.0`，结果保留相同诊断顺序和消息。
- JSON 的 `diagnostics[].code` 映射为 SARIF 的 `results[].ruleId`；`path` 映射为 `locations[0].physicalLocation.artifactLocation.uri`；`offset` 映射为同一位置的 `region.charOffset`。SARIF `tool.driver.rules` 按规则码排序并去重。
- `spikes/spike-07-path-linter-portability/tests/test_topic_01_diagnostic_outputs.py` 对渲染后的文本重新执行 `json.loads`，再逐项比较两种格式，而不是只比较内部字典。

## 合成案例与观察结果

| 案例 ID | 输入 | JSON 观察 | SARIF 观察 |
| --- | --- | --- | --- |
| `multiple-diagnostics-preserve-rule-and-location` | `/a\b\c` | `absolute_path / path / 0`，随后两条 `backslash_not_allowed / path / 2`、`backslash_not_allowed / path / 4`；归一化结果为 `null` | 三个结果的 `ruleId`、URI、`charOffset` 和消息与 JSON 逐项一致；规则表包含两个去重后的规则码 |
| `valid-dot-segments-have-no-results` | `capabilities/./en/../ja/認証` | 无诊断；归一化结果为 `capabilities/ja/認証` | `results` 为空；run 属性中的 `normalizedPath` 与 JSON 相同 |

测试还逐字重复渲染两条案例，确认同一进程内重复调用的 JSON 和 SARIF 文本完全一致。该观察只覆盖固定输入和当前纯函数实现。

## 实际运行观察

- 从仓库根目录运行 `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-diagnostic-outputs.json > /dev/null`，退出码为 `0`。
- 从仓库根目录运行指定命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，实际报告 `Ran 22 tests in 0.286s` 和 `OK`；列出的 22 项测试全部为 `ok`，其中本任务新增 2 项。耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖一个多条诊断输入和一个有效 Unicode/dot-segment 输入，不证明完整输入域、真实项目分布或所有诊断码的输出行为。
- `artifactLocation.uri = "path"` 在本实验中只是既有诊断字段名的直接映射，不是实际文件 URI，也不验证工作区 URI 相对解析、百分号编码或真实工件身份。
- `offset` 原样映射为 `charOffset`，只证明两种输出的数值一致；没有验证字节偏移、UTF-16 单元、行列号或编辑器显示位置之间的转换。
- SARIF 测试验证版本字段、结果顺序、规则表、消息和位置的精确结构，但未使用外部 SARIF schema 校验器或真实 SARIF 消费工具。
- 有诊断时跳过归一化只是本原型的组合策略；空串和超长输入的端到端输出、其他平台路径、仓库边界与安全建议均未在本任务中验证。
- 重复序列化观察不包含独立进程、不同 Python 版本或不同平台间的字节一致性证明。

## 未验证假设

- 假设既有 `path` 字段适合直接放入 SARIF `artifactLocation.uri`；长期格式是否需要独立的逻辑字段位置或真实工件 URI 尚未验证。
- 假设 Python 字符串偏移可直接作为长期 SARIF `charOffset` 契约；其对不同编码消费者的适用性尚未验证。
- 假设 SARIF run 属性是保存本实验输入和归一化结果的合适位置；长期消费者是否需要这些字段尚未验证。
- 假设无诊断才归一化、诊断驱动规则表去重以及 `level = error` 适合本实验；这些选择不构成已批准的产品决策。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-diagnostic-outputs.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本任务的验收观察是两种序列化格式中的规则码、定位及消息一致，以及完整测试套件通过；不要求固定耗时。
