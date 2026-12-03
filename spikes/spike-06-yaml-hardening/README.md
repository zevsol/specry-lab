# Spike 06：YAML hardening

本目录属于可替换的 Phase-0 研究原型，不批准 Specry 生产 API、解析器选型或长期架构。

## 重复 mapping key 的拒绝与定位：有效夹具

`fixtures/重复-mapping-key-的拒绝与定位-valid.json` 是本地合成对照输入，对应证据基线 `docs/research/spike-06-yaml-hardening/topics/重复-mapping-key-的拒绝与定位.md` 的 Acceptance 例 2。这里的“有效”表示同一 mapping 中两个普通字符串 key 不同，按当前实验契约不应产生重复 key 诊断。

### 字段

| 字段 | 含义 |
| --- | --- |
| `source` | 调用方提供的逻辑输入名称，不是文件系统路径。 |
| `yaml` | 单个本地 UTF-8 YAML 文档的字符串内容。 |
| `expected` | 后续可替换原型的期望处理结果。 |
| `expected.valid` | 期望输入被接受；本对照例为 `true`。 |
| `expected.document` | 期望保留的 mapping 数据，包含 `metadata.owner` 和 `metadata.reviewer`。 |
| `expected.diagnostics` | 期望诊断集合；本对照例为空数组。 |

### 字段关系

- `yaml` 是输入，`expected` 是同一输入的确定性期望结果，两者不能分别替换后仍宣称属于同一案例。
- `metadata.owner` 与 `metadata.reviewer` 位于同一 mapping，但 key 不同，因此两个条目及其值都应保留，不能按 first-wins 或 last-wins 丢弃其中一个。
- `source` 是该输入的逻辑名称；若其他案例产生诊断，其诊断 `source` 应与此字段一致。本有效案例没有诊断，因而不展示该关系的实际诊断实例。
- 本文件不描述重复 key 的拒绝结果；明确无效的重复 key 输入见 `fixtures/重复-mapping-key-的拒绝与定位-invalid.json` 及下文说明。

### 本地验证

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json
```

该命令只验证 JSON 可解析，不执行 YAML 解析器或原型逻辑。

### 观察结果

- 仓库静态证据基线给出了本对照例的输入与期望关系；本夹具将其固定为本地 JSON 数据。
- 当前任务没有实现或执行重复 mapping key 的检测逻辑，因此没有“重复 key 已被拒绝”或“第二次 key 已被定位”的运行观察。

### 限制

- 本案例仅覆盖同一 mapping 中两个写法不同的普通字符串 key，不覆盖带引号与不带引号的等价 key、Unicode 规范化、非字符串 key、merge key 或复杂 key。
- JSON 解析成功不代表 YAML 输入已被原型接受，也不代表期望字段已经由测试验证。
- 单个合成对照例不能代表真实项目分布、错误恢复能力或性能。

### 未验证假设

- `source`、`yaml`、`expected` 的形状是供后续 Spike 任务使用的实验性夹具契约，不是已批准的长期 Schema。
- `expected.valid == true`、保留两个条目以及空诊断集合均为待后续原型和测试验证的期望，不是当前实现行为的实测结论。

## 重复 mapping key 的拒绝与定位：无效夹具

`fixtures/重复-mapping-key-的拒绝与定位-invalid.json` 是本地合成无效输入，对应证据基线的 Acceptance 例 1。**无效字段是 `yaml`**：其内嵌 YAML 的 `metadata` mapping 在第 2、3 行重复定义普通字符串 key `owner`，重复逻辑路径为 `metadata.owner`。外层 JSON 没有重复字段，因此 JSON 可解析与内嵌 YAML 应被拒绝并不矛盾。

### 字段与预期拒绝原因

| 字段 | 含义 |
| --- | --- |
| `source` | 逻辑输入名称 `<synthetic>`，应与预期诊断的 `source` 一致。 |
| `yaml` | 含重复 `metadata.owner` 的单文档 YAML 字符串；第二次 `owner` 的 key 起于第 3 行第 3 列。 |
| `expected.valid` | 期望为 `false`，不得静默采用 first-wins 或 last-wins。 |
| `expected.document` | 期望为 `null`，不向后续投影提供文档。 |
| `expected.rejection_reason` | 明确记录拒绝原因：同一 mapping 重复定义普通字符串 key `owner`，必须拒绝第二次定义。 |
| `expected.diagnostics` | 期望恰好一项诊断；`source` 为 `<synthetic>`，`path` 为 `metadata.owner`，1 基 `line` 和 `column` 分别为 `3`、`3`。 |
| `expected.diagnostics[0].message_contains` | 期望消息同时包含重复 key `owner`、逻辑路径 `metadata.owner` 和首次定义位置 `2:3`；本任务不固定完整消息或诊断码。 |

### 本地验证与观察结果

在仓库根目录运行：

```sh
python -m json.tool spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

2026-12-03 本地运行结果：第一条命令成功解析并输出 JSON；第二条命令执行 2 项测试，结果为 `OK`。现有重复 key 测试使用与夹具等价的内联 YAML，尚未直接读取本无效夹具，因此测试通过不等于 `expected` 各字段已被逐项断言。

### 限制

- 本案例只覆盖同一 mapping 中两个写法完全相同的普通字符串 key，不覆盖引号等价、Unicode 规范化、非字符串 key、merge key 或复杂 key。
- `python -m json.tool` 只验证外层 JSON 语法，不执行 YAML 解析器或原型逻辑。
- 单个合成案例不能代表真实项目分布、错误恢复能力或性能。

### 未验证假设

- `expected.rejection_reason`、`message_contains` 及其余字段形状是本 Spike 的实验性夹具契约，不是已批准的长期 Schema。
- 精确稳定诊断码、完整消息文本及其产品化语义留待后续任务验证；本案例不批准 Specry 生产 API、解析器选型或长期架构。
