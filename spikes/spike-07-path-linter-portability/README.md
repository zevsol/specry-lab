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

### 诊断契约（任务 1.6）

`src/posix_dot_segment_归一化.py` 中的 `diagnose_posix_path(path)` 返回字典列表。每项包含稳定错误码 `code`、字段名 `path`、从零开始的 Python 字符串偏移 `offset`，以及以 `path[offset]` 开头的 `message`。结果按 `(offset, code, message)` 升序排列。

| 错误码 | 触发条件 | 位置 |
| --- | --- | --- |
| `absolute_path` | `path` 以 `/` 开头。 | `path[0]` |
| `backslash_not_allowed` | `path` 包含反斜杠。 | 每个反斜杠各自的 `path[offset]` |

## 当前观察

- 从仓库根目录运行下方 `unittest` 命令，实际结果为 `Ran 4 tests`、`OK`。
- 六条有效合成案例的精确归一化结果、幂等性和空诊断列表均通过测试。
- 无效夹具的绝对路径输入产生一条 `absolute_path` 诊断；测试精确断言错误码、`path`、`offset = 0` 和完整消息。
- 合成输入 `/a\b\c` 产生位于 `0`、`2`、`4` 的三条诊断；测试断言完整列表顺序及两次调用的结果完全相同。

## 限制

- 诊断函数与 `N` 分离，不改变 `N` 的字符串返回契约，也不表示 `N` 已自动拒绝无效输入。
- 当前诊断只覆盖绝对路径和反斜杠；空字符串、空段及其他边界仍待后续任务验证，不能把这些测试描述为完整输入域验证。
- 归一化仅限纯词法字符串处理，不访问文件系统，不解析符号链接，不处理 Windows drive、UNC、percent-encoding、Unicode normalization 或仓库边界。
- 保留未匹配前导 `..` 的案例只验证候选词法结果，不构成仓库边界或安全裁决。

## 未验证假设

- 两个诊断码、字段结构和排序键仅在本 Spike 的合成测试中稳定，是否适合真实调用方或长期生产 API 尚未验证。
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
