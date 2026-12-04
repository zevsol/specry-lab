# 混合斜杠规范化：边界实验

本文只记录 Spike-07 任务 4.7 的可替换 Phase-0 本地合成实验。空串处理、长度上限、诊断结构和 Unicode 保留规则均不是已批准的 Specry 架构、生产 API、操作系统限制或仓库安全策略。

## 合成案例与候选预期

实验在 `spikes/spike-07-path-linter-portability/tests/test_混合斜杠规范化.py` 中定义固定输入，并由 `src/混合斜杠规范化.py` 实现。`MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的完整 `path` 上限，单位为 Python `len(path)` 计数的 Unicode code point。

| 边界 | 本地合成输入 | 预期处理 |
| --- | --- | --- |
| 空串 | `""` | `normalize_mixed_separators` 抛出精确消息的 `ValueError`；`diagnose_mixed_separator_path` 返回 `empty_path`，以 `offset = 0` 表示空输入的插入点。 |
| 上限值 | `"docs\\draft/" + "界" * 4085`，总长 4096 | 输出 `"docs/draft/" + "界" * 4085`，只转换反斜杠；结果幂等、输入输出等长，诊断列表为空。 |
| 上限后一个 code point | 上一输入再追加一个 `界`，总长 4097 | 规范化函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，指向首个越界 code point 的 `offset = 4096`。 |
| Unicode 原样保留 | `共享\e\u0301/📁\認証/🚀`，其中 `e\u0301` 使用 Python 转义表示 `e` 加组合 acute accent | 输出 `共享/e\u0301/📁/認証/🚀`；组合序列仍占两个 code point，非 BMP 字符和汉字逐字保留，不执行 Unicode normalization，诊断列表为空。 |

空串和超长输入的诊断在边界处直接返回，不继续扫描 NUL。规范化函数与诊断函数仍是两个独立入口；规范化函数只自动执行空串和长度上限检查，不会自动依据 NUL 诊断拒绝输入。

## 观察结果

- 三个新增测试分别明确断言空串的完整诊断和异常消息、4096/4097 上限两侧的完整规范化结果或诊断，以及 Unicode 输入的精确输出、组合序列 code point 数量、幂等性、等长性和空诊断列表。
- 既有六个有效夹具案例、NUL 无效夹具和诊断稳定排序测试继续通过；本主题共有六个测试全部通过。
- 从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，输出 `Ran 75 tests in 0.820s` 和 `OK`，退出码为 `0`。耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成字符串，没有访问真实文件系统或网络，也没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些结果只覆盖上述本地合成边界，不证明完整混合分隔符输入域、真实项目路径分布或任意长度输入均已得到正确处理。
- 4096/4097 边界只验证本 Spike 的实验常量，不代表 POSIX、Windows、extended-length path 或任何操作系统的路径上限。
- Unicode 案例只验证逐字保留，不验证 NFC/NFD 等价、大小写折叠、跨平台碰撞、保留名称或真实文件身份。
- 空串和超长诊断采用短路返回；本次没有覆盖这些边界与 NUL 同时出现时的多诊断组合，也不据此声明完整诊断优先级已经验证。
- `normalize_mixed_separators` 仍不会自动拒绝 NUL；空诊断列表也不表示路径语法有效、路径存在、可访问、位于仓库内或应被 linter 允许。
- 本实验不做 percent decoding、dot segment 消解、重复分隔符合并、drive/root/UNC 分类、符号链接解析或仓库边界裁决；真实 POSIX 文件名中的反斜杠可以是普通字符。
- 诊断偏移是 Python 字符串的零基 code point 位置，不是 UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。

## 未验证假设

- 假设 4096 个 Unicode code point 及按完整输入计长适合隔离本实验；其生产必要性、合理数值、配置责任及与操作系统限制的关系均未验证。
- 假设 `ValueError` 与结构化诊断并行、边界诊断短路适合本 Spike；长期结果类型、统一入口、诊断优先级和调用方恢复方式尚未决定。
- 假设逐字保留组合字符、非 BMP 字符和汉字足以隔离分隔符转换；后续是否需要 Unicode normalization 或等价裁决仍未验证。
- 假设 `empty_path`、`path_too_long` 及当前偏移规则足以为本地合成输入提供稳定定位；其跨工具兼容性和长期诊断契约尚未验证。
- 独立规范化与既有成对比较器的 `mixed_separator` 拒绝如何组合，仍是证据基线中的 U01；本实验不作长期策略选择。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

重放通过条件是当时工作树的全部测试通过；测试数量和耗时可能随后续任务变化，不作为固定断言。
