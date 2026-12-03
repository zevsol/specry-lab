# Topic 01 安全回归：任务 1.16

本记录只描述可替换的 Spike 06 Phase-0 原型，不批准 Specry 生产 API、诊断 Schema、资源限制或长期架构。

## 复现材料

- 安全测试：`spikes/spike-06-yaml-hardening/tests/test_topic_01_security.py`。
- 加载入口：`spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py`。
- 组合入口：`spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py`。
- 输入全部为测试内命名的本地合成字符串；未使用真实项目、外部模型、付费 API 或公网服务。

从仓库根目录复现：

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

## 观察结果（2026-12-03 实测）

- 修改前完整套件为 20 项 `OK`。只加入安全测试、尚未修正原型时，5 项安全测试产生 6 个断言失败和 4 个未捕获 PyYAML 异常；观察到危险标签和语法错误异常包含原始标签或输入行，超长 key、alias anchor 和引用 ID 也出现在诊断中。
- 修正后，两个入口都在 UTF-8 输入超过 65536 字节时返回一项 `input-too-large`，位置固定为 `1:1`，不进入 YAML 解析，也不回显输入内容。
- 危险 `!!python/object/apply:os.system` 标签和未闭合 flow sequence 均返回稳定的 `invalid-yaml`；消息固定为 `YAML input could not be loaded safely`，不再传播包含输入片段的解析器异常文本。可用时仅保留 `problem_mark` 的行列数值。
- 测试中对 `os.system`、`subprocess.Popen`、`subprocess.run`、`socket.create_connection`、`socket.socket` 和 `builtins.open` 进行了 mock，均使用失败副作用并在 `tearDown` 断言调用数为零；5 项安全测试全部通过这些外部操作 guard。
- 长度超过 64 或含不可打印字符的诊断标识符整体替换为 `<redacted>`。超长重复 key 仍返回原源码位置，三级 alias 仍返回既有深度诊断，9 个悬空引用仍只返回 8 条且路径顺序稳定；对应合成 secret 均未出现在诊断字段中。
- 每个无效输入在同一入口连续执行两次并比较完整结果相等。最终实际运行上述指定命令，结果为 `Ran 25 tests in 0.526s`、`OK`；耗时只是本次环境输出，不是性能指标。

## 限制

- 本实验只验证列出的合成标签、语法错误、超长标识符、三级 alias、输入字节上限和诊断数量上限，不覆盖所有 YAML 标签、alias 宽度炸弹、深层嵌套、多文档、Unicode 边界或真实项目分布。
- 65536 字节限制约束输入字符串大小，不等于已证明的 CPU、峰值内存、解析时间或构造对象数量上限；诊断截断也不限制此前的扫描和校验工作量。
- 为保持任务 1.6 等既有契约，短小且可打印的 key、anchor 和 ID 仍可出现在诊断中。本次脱敏依据长度和可打印性，不是秘密识别或通用数据防泄漏机制。
- `source` 是调用方提供的逻辑名称，仍按既有契约进入诊断；本次测试使用固定安全 source，没有验证不可信 source 的显示策略。
- 外部操作结论仅限被 mock 的六个接口和当前代码路径，不是对所有操作系统副作用的形式化证明。稳定性结论也仅限当前进程重复执行和当前本地 Python/PyYAML 环境。

## 未验证假设

- 65536 字节输入上限、64 字符诊断标识符上限及 `<redacted>` 文案是否适合真实项目尚未验证，均为可替换实验参数。
- 假设危险标签和超限输入使用通用诊断足以支持修复流程；其可操作性、本地化以及是否需要安全错误详情仍待独立产品决策。
- 假设保留短小可打印标识符与本次“恶意/超限片段不回显”目标兼容；长期产品是否要求所有输入值一律不回显尚未决定。
- 这些结果不构成对 PyYAML 其他版本、其他解析器或生产部署安全性的保证，也不选择 Specry 的长期加载与诊断架构。
