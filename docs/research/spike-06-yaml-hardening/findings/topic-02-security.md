# Topic 02 安全回归：任务 2.16

本记录只描述可替换的 Spike 06 Phase-0 原型，不批准 Specry 生产 API、诊断 Schema、资源限制、解析器选型或长期架构。

## 复现材料

- 安全测试：`spikes/spike-06-yaml-hardening/tests/test_topic_02_security.py`。
- alias 入口：`spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py`。
- 组合入口：`spikes/spike-06-yaml-hardening/src/topic_02_boundary_combinations.py`。
- 输入全部为测试内命名的本地合成字符串；未使用真实项目、外部模型、付费 API、凭据或公网服务。

从仓库根目录复现：

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

## 观察结果（2026-12-03 实测）

- 修改前完整套件为 47 项 `OK`。只加入安全测试、尚未修正原型时，独立运行新测试得到 4 项测试中的 5 个断言失败：直接 alias 入口接受超过 65536 字节的输入；两个入口的深度和展开超限诊断路径都包含超长合成 mapping key。危险对象标签与未闭合 flow sequence 用例在修改前已通过。
- 修正后，两个入口都在 UTF-8 输入超过 65536 字节时返回一项 `input-too-large`，路径为空，位置固定为 `1:1`，消息固定为 `input exceeds 65536-byte limit`。直接 alias 入口在创建 Loader 前拒绝，组合入口复用该结果；诊断不包含合成 secret 或长填充片段。
- 危险 `!!python/object/apply:os.system` 标签和未闭合 flow sequence 均在两个入口返回稳定的一项 `invalid-yaml`，消息固定为 `YAML input could not be loaded safely`。测试比较同一入口两次执行的完整结果，并比较两个入口的完整诊断字段；合成 secret、危险标签和 `os.system` 均未出现在结果的 `repr` 中。
- 三级 alias 在深度上限 2 时返回 `alias-depth-exceeded`，精确路径为 `aliases.<redacted>.use`，位置为 `8:10`；第七次平坦 alias 在展开上限 6 时返回 `alias-expansion-exceeded`，精确路径为 `aliases.<redacted>.root[6]`，位置为 `11:9`。两种消息分别固定为 `alias depth 3 exceeds limit 2` 和 `alias expansion 7 exceeds limit 6`，超长 path 与 anchor secret 均未出现在结果中。
- 测试对 `os.system`、`subprocess.Popen`、`subprocess.run`、`socket.create_connection`、`socket.socket` 和 `builtins.open` 设置了失败副作用 mock，并在 `tearDown` 断言调用数均为零。4 项新安全测试均通过这些 guard。
- 修正后独立运行新测试为 `Ran 4 tests in 0.008s`、`OK`。最终实际运行上述指定完整命令，结果为 `Ran 51 tests in 1.077s`、`OK`。这些耗时只是本次环境输出，不是性能指标。

## 限制

- 本实验只验证列出的合成危险标签、一个语法错误、输入字节上限、一条三级 alias 链和七次平坦 alias 引用，不覆盖所有 YAML 标签、循环或未定义 alias、重复 anchor、分叉 DAG、深层结构嵌套、多文档或真实项目分布。
- 65536 字节限制只约束输入字符串大小；深度与展开计数是当前原型的工作量代理。它们都不等于已证明的 CPU、峰值内存、解析时间或构造对象数量上限，本任务没有设置性能门槛。
- 本次只检查诊断与结果 `repr` 不包含指定合成片段，不是通用秘密识别或数据防泄漏证明。短小且可打印的 key 仍可出现在诊断路径中；`source` 也是调用方提供的固定安全逻辑名称，本任务没有验证不可信 source 的显示策略。
- 脱敏复用既有规则：长度超过 64 或含不可打印字符的标识符替换为 `<redacted>`。新增实测只覆盖超长 mapping key 和 anchor，没有单独覆盖不可打印字符、Unicode 规范化或路径冲突。
- 外部操作结论仅限被 mock 的六个接口和当前代码路径，不是对所有操作系统副作用的形式化证明。稳定性结论仅限当前进程重复执行和当前本地 Python/PyYAML 环境，不代表跨进程、跨平台或跨版本保证。
- 本任务没有验证直接 alias 入口的全局诊断数量上限、诊断洪泛、超限后的恢复或部分投影；组合入口既有八条返回上限不等于扫描与校验工作量上限。

## 未验证假设

- 65536 字节输入上限、64 字符诊断标识符上限及 `<redacted>` 文案是否适合真实项目尚未验证，均为沿用同 Spike 实验的可替换参数。
- 假设危险标签和语法错误使用通用 `invalid-yaml` 足以支持修复流程；其可操作性、本地化以及是否需要安全错误详情仍待独立产品决策。
- 假设保留短小可打印标识符与本次恶意/超限片段不回显目标兼容；长期产品是否要求所有输入值一律脱敏尚未决定。
- 超限即拒绝整个文档且不返回部分结果只是当前实验行为，不决定未来错误恢复、编辑器或投影语义。
- 这些结果不构成对 PyYAML 其他版本、其他解析器或生产部署安全性的保证，也不选择 Specry 的长期加载、资源预算或诊断架构。
