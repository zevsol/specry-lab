# Unicode NFC 与 NFD 等价性：边界实验

本文只记录 Spike-07 任务 6.7 的可替换 Phase-0 本地合成实验。空串处理、长度上限、诊断结构和 Unicode 等价规则均不是已批准的 Specry 架构、生产 API、操作系统限制、完整 Unicode 策略或仓库安全策略。

## 合成案例与候选预期

实验在 `spikes/spike-07-path-linter-portability/tests/test_unicode_nfc_与_nfd_等价性.py` 中定义固定输入，并由 `src/unicode_nfc_与_nfd_等价性.py` 实现。`MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的原始完整 `path` 上限，单位为 NFC 处理前 Python `len(path)` 计数的 Unicode code point。

| 边界 | 本地合成输入 | 预期处理 |
| --- | --- | --- |
| 空串 | `""` | `normalize_unicode_nfc` 抛出精确消息的 `ValueError`；`diagnose_unicode_nfc_path` 返回 `empty_path`，以 `offset = 0` 表示空输入的插入点。 |
| 上限值 | `"docs/" + "e\u0301" * 2045 + "界"`，原始长度 4096 | 恰好达到实验上限；每个 `e\u0301` 合成为 `é`，输出 `"docs/" + "é" * 2045 + "界"`，长度 2051，结果幂等且诊断列表为空。 |
| 上限后一个 code point | 上一输入追加 `🚀`，原始长度 4097 | 规范化函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，指向首个越界 code point 的 `offset = 4096`。 |
| NFC/NFD 与非 BMP 字符 | NFC `café/📁/認証/🚀` 与 NFD `cafe\u0301/📁/認証/🚀` | 两个原始字符串不同，但 canonical 输出都精确等于 NFC 输入；NFD 首段由五个 code point 合成四个，`📁` 和 `🚀` 均各保留为一个 code point，两侧诊断列表为空。 |

空串和超长输入的诊断在边界处直接返回，不继续扫描 NUL。规范化函数与诊断函数仍是两个独立入口；规范化函数只自动执行空串和长度上限检查，不会自动依据 NUL 诊断拒绝输入。

## 观察结果

- 三个新增测试分别明确断言空串的完整诊断和异常消息、4096/4097 上限两侧的完整规范化结果或诊断，以及 NFC/NFD 原始差异、canonical 等价、组合序列 code point 数量、非 BMP 字符保留和空诊断列表。
- 既有六个有效路径对、NUL 无效夹具和诊断稳定排序测试继续通过；本主题六个测试均包含在完整测试中并通过。
- 从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，输出 `Ran 126 tests in 1.502s` 和 `OK`，退出码为 `0`。耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成字符串，没有访问真实文件系统或网络，也没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些结果只覆盖上述本地合成边界，不证明完整 Unicode 输入域、真实项目路径分布、误报率或任意长度输入均已得到正确处理。
- 4096/4097 边界只验证本 Spike 的实验常量，不代表 POSIX、Windows、extended-length path 或任何操作系统的路径上限。
- 长度按 NFC 前的原始 Python 字符串计算，不是规范化后的 code point 数、UTF-8 字节数、UTF-16 code unit 数或显示宽度；诊断偏移也是原始字符串的零基 code point 位置。
- 空串和超长诊断采用短路返回；本次没有覆盖这些边界与 NUL 同时出现时的多诊断组合，也不据此声明完整诊断优先级已经验证。
- `normalize_unicode_nfc` 仍不会自动拒绝 NUL；空诊断列表不表示路径语法有效、路径存在、可访问、位于仓库内或应被 linter 允许。
- NFC canonical 相等只是本实验的词法关系，不证明真实文件系统身份相同、不存在名称碰撞或不同 Python/Unicode 数据库版本对所有输入均产生相同结果；本实验也不执行 NFKC、casefold、percent decoding、分隔符转换或 dot segment 消解。

## 未验证假设

- 假设 4096 个原始 Unicode code point 及按完整输入计长适合隔离本实验；其生产必要性、合理数值、配置责任及与操作系统限制的关系均未验证。
- 假设空串应由 NFC 规范化入口拒绝，而不是作为空 canonical 结果保留或由调用方处理；长期输入域和责任边界尚未决定。
- 假设 `ValueError` 与结构化诊断并行、边界诊断短路适合本 Spike；长期结果类型、统一入口、诊断优先级和调用方恢复方式尚未决定。
- 假设 `empty_path`、`path_too_long` 及当前字段与偏移规则足以为本地合成输入提供稳定定位；其跨工具兼容性和长期诊断契约尚未验证。
- 假设 NFC canonical 相等足以表达本实验的最小词法等价关系；原始拼写保留、重复碰撞责任及证据基线中的 U01 仍未解决，不构成长期 Specry 决策。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

重放通过条件是当时工作树的全部测试通过；测试数量和耗时可能随后续任务变化，不作为固定断言。
