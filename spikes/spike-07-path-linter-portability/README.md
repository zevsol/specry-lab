# Spike-07：路径检查器可移植性

本目录包含可替换的 Phase-0 合成实验材料，不代表已批准的 Specry 架构、生产 API 或仓库安全策略。当前包含“POSIX dot segment 归一化”的有效/无效输入夹具与候选归一化实现。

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

## 当前观察

- 有效夹具使用本地合成数据，六条输入与预期均来自上述证据基线的 Acceptance 表。
- 这些 `expected_normalized` 值是候选预期，不是既有实现或新增原型的运行观察。
- 无效夹具包含一条绝对路径案例，并显式记录 `invalid_field` 与 `expected_rejection_reason`；这是文件结构观察，不是拒绝行为的运行结果。

## 限制

- 本任务没有扩展 `N`、诊断或单元测试；无效夹具的 JSON 可解析不代表拒绝行为已验证。
- 归一化仅限纯词法字符串处理，不访问文件系统，不解析符号链接，不处理绝对路径、Windows drive、UNC、混合斜杠、percent-encoding、Unicode normalization、重复 `/` 或末尾 `/`。
- 保留未匹配前导 `..` 的案例只验证候选词法结果，不构成仓库边界或安全裁决。
- 无效夹具只描述候选输入拒绝，不断言当前 `N` 已实现输入校验，也不涉及仓库边界或安全裁决。

## 未验证假设

- 候选处理规则及六条精确输出仍待任务 1.3 和 1.4 的预期行为测试与实现验证。
- 未匹配前导 `..` 应由归一化器还是后续 linter 拒绝仍是证据基线中的 U01 未决项。
- 普通段逐字保留是否适合真实调用方尚未验证；本夹具不推断真实项目路径分布。
- 无效案例的 `expected_rejection_reason` 是候选契约，不是当前实现已产生的诊断；精确错误码、位置和稳定排序仍待任务 1.6 验证。

## 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-invalid.json
```

这些命令只验证 JSON 语法，不执行候选归一化或输入拒绝逻辑，也不需要外部服务或凭据。
