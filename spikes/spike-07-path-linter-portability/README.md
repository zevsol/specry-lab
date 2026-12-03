# Spike-07：路径检查器可移植性

本目录包含可替换的 Phase-0 合成实验材料，不代表已批准的 Specry 架构、生产 API 或仓库安全策略。当前任务只提供“POSIX dot segment 归一化”的有效输入夹具，不提供归一化实现。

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

## 当前观察

- 夹具使用本地合成数据，六条输入与预期均来自上述证据基线的 Acceptance 表。
- 这些 `expected_normalized` 值是候选预期，不是既有实现或新增原型的运行观察。

## 限制

- 本任务没有实现 `N`，也没有新增或运行单元测试；JSON 可解析不代表归一化行为已验证。
- 归一化仅限纯词法字符串处理，不访问文件系统，不解析符号链接，不处理绝对路径、Windows drive、UNC、混合斜杠、percent-encoding、Unicode normalization、重复 `/` 或末尾 `/`。
- 保留未匹配前导 `..` 的案例只验证候选词法结果，不构成仓库边界或安全裁决。

## 未验证假设

- 候选处理规则及六条精确输出仍待任务 1.3 和 1.4 的预期行为测试与实现验证。
- 未匹配前导 `..` 应由归一化器还是后续 linter 拒绝仍是证据基线中的 U01 未决项。
- 普通段逐字保留是否适合真实调用方尚未验证；本夹具不推断真实项目路径分布。

## 本地验证

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json
```

该命令只验证 JSON 语法，不执行候选归一化逻辑，也不需要外部服务或凭据。
