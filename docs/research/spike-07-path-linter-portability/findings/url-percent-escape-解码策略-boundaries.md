# URL percent escape 解码策略：边界实验

本文只记录 Spike-07 任务 5.7 的可替换 Phase-0 本地合成实验。空串处理、长度上限、诊断结构和 Unicode 解码规则均不是已批准的 Specry 架构、生产 API、操作系统限制、完整 URL 标准或仓库安全策略。

## 合成案例与候选预期

实验在 `spikes/spike-07-path-linter-portability/tests/test_url_percent_escape_解码策略.py` 中定义固定输入，并由 `src/url_percent_escape_解码策略.py` 实现。`MAX_PATH_CODE_POINTS = 4096` 是本实验自行声明的原始完整 `path` 上限，单位为解码前 Python `len(path)` 计数的 Unicode code point。

| 边界 | 本地合成输入 | 预期处理 |
| --- | --- | --- |
| 空串 | `""` | `decode_url_percent_escapes` 抛出精确消息的 `ValueError`；`diagnose_url_percent_escape_path` 返回 `empty_path`，以 `offset = 0` 表示空输入的插入点。 |
| 上限值 | `"docs/" + "%C3%A9" * 681 + "é" * 5`，原始长度 4096 | 恰好达到实验上限；输出 `"docs/" + "é" * 686`，长度 691，诊断列表为空。 |
| 上限后一个 code point | 上一输入追加 `界`，原始长度 4097 | 解码函数抛出精确消息的 `ValueError`；诊断返回 `path_too_long`，指向首个越界 code point 的 `offset = 4096`。 |
| Unicode 解码与组合序列 | `共享/e%CC%81/%F0%9F%93%81/認証/🚀` | 输出 `共享/e\u0301/📁/認証/🚀`；`e\u0301` 保持两个 code point，不合成 `é`，四字节 UTF-8 escape 解码为一个非 BMP 字符，原始汉字和 emoji 保持不变，诊断列表为空。 |

空串和超长输入的诊断在边界处直接返回，不继续扫描 percent escape。解码函数与诊断函数仍是两个独立入口；二者都执行空串和原始输入长度检查，但长度按原始输入而非解码后的字符数或 UTF-8 字节数计算。

## 观察结果

- 三个新增测试分别明确断言空串的完整诊断和异常消息、4096/4097 上限两侧的完整解码结果或诊断，以及 Unicode 输入的精确输出、组合序列和非 BMP 字符的 code point 数量及空诊断列表。
- 既有五个有效夹具案例、一个无效夹具、拒绝诊断和稳定排序测试继续通过；本主题共有七个测试全部通过。
- 从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v`，输出 `Ran 101 tests in 1.097s` 和 `OK`，退出码为 `0`。耗时仅是本次环境观察，不是验收门槛。
- 实验只使用 Python 标准库、本地源码和固定合成字符串，没有访问真实文件系统或网络，也没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些结果只覆盖上述本地合成边界，不证明完整 percent-encoding 输入域、真实项目路径分布、完整 URI/RFC 3986 符合性或任意长度输入均已得到正确处理。
- 4096/4097 边界只验证本 Spike 的实验常量，不代表 POSIX、Windows、extended-length path、URL 或任何操作系统的长度上限。
- Unicode 案例只验证严格 UTF-8 解码及组合序列不做 NFC 归一化，不验证 NFC/NFD 等价、跨平台碰撞、全部 Unicode 合法序列、大小写折叠或真实文件身份。
- 空串和超长诊断采用短路返回；本次没有覆盖超长输入同时包含畸形 escape、编码分隔符或无效 UTF-8 时的多诊断组合，也不据此声明完整诊断优先级已经验证。
- 长度和诊断偏移使用 Python 字符串的零基 code point 位置，不是解码后位置、UTF-8 字节偏移、UTF-16 code unit、行列号或编辑器显示列。
- 解码成功不表示路径语法有效、路径存在、可访问、位于仓库内或应被 linter 允许；本实验仍不执行 dot segment 消解、双编码检测、仓库边界裁决或安全修复。

## 未验证假设

- 假设 4096 个原始 Unicode code point 及按完整输入计长适合隔离本实验；其生产必要性、合理数值、配置责任、解码膨胀处理及与操作系统限制的关系均未验证。
- 假设空串应由解码层拒绝，而不是作为空解码结果保留或由调用方处理；长期输入域和责任边界尚未决定。
- 假设 `ValueError` 与结构化诊断并行、边界诊断短路适合本 Spike；长期结果类型、统一入口、诊断优先级和调用方恢复方式尚未决定。
- 假设严格 UTF-8、保留组合序列且不执行 NFC 足以隔离 percent decode；后续是否需要 Unicode normalization 或等价裁决仍未验证。
- 假设 `empty_path`、`path_too_long` 及当前偏移规则足以为本地合成输入提供稳定定位；其跨工具兼容性和长期诊断契约尚未验证。
- 单次解码后残余 `%HH` 外形文本是否需要独立双编码检测层，以及各路径处理层如何组合，仍是证据基线中的 U01；本实验不作长期策略选择。

## 复现命令

从仓库根目录运行：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

重放通过条件是当时工作树的全部测试通过；测试数量和耗时可能随后续任务变化，不作为固定断言。
