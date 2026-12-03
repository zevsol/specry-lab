# Topic 04：错误码、行列定位与 CLI exit code 联合回归

## 范围与结论状态

本文对应任务 4.16，只验证本地合成 JSON 文档在隔离 CLI 中的错误码、源文本行列位置、JSON/文本输出分类和进程退出码。该工作是可替换的 Phase-0 Spike，不批准 Specry 生产诊断协议、CLI 契约或校验器架构。

实现位于 `spikes/spike-08-decomposer-validator/src/topic_04_diagnostic_cli.py`，测试位于 `spikes/spike-08-decomposer-validator/tests/test_topic_04_diagnostic_cli.py`。实现使用 Python 标准库和现有 `topic_04_cross_field.validate_document`，没有调用外部模型、付费 API 或公网服务。

## 仓库观察

- 任务开始前的组合校验入口已经返回 `code/path/message`，但没有源文本行列字段，也没有面向本主题校验结果的 JSON/文本双格式 CLI。
- 既有无效夹具 `topic-04-cross-field-invalid.json` 产生两项 `dangling_reference`，按路径排序后依次位于 `/architecture/0/ideaRefs/0` 和 `/tasks/1/dependsOn/0`；有效夹具 `topic-04-cross-field-valid.json` 产生零诊断。
- 两条契约诊断都指向源文档中实际存在的引用值节点，可以在不引入父对象投影或缺失字段位置策略的情况下做精确行列联合回归。
- 新 CLI 保留既有诊断的内容和顺序，只增加位置及序列化；任务没有修改引用目标、依赖图、Schema 或其他主题实现。

## 实验约定与复现

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/topic_04_diagnostic_cli.py --format json spikes/spike-08-decomposer-validator/fixtures/topic-04-cross-field-invalid.json
python -B spikes/spike-08-decomposer-validator/src/topic_04_diagnostic_cli.py --format text spikes/spike-08-decomposer-validator/fixtures/topic-04-cross-field-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

前两条命令预期退出 1。CLI 的实验性退出码为：有效文档 0，存在契约诊断 1，JSON 解析错误 2。`argparse` 参数错误沿用其退出 2 行为；本次联合测试覆盖有效、契约无效和畸形 JSON 三类实际进程结果，不覆盖文件读取失败。

JSON 输出包含 `format`、`valid` 和 `diagnostics`；每项诊断包含 `code`、`path`、`message`、`line`、`column`。文本输出逐项包含相同的五类信息，根路径显示为 `<root>`；有效文档输出 `valid`。测试把文本逐行还原为诊断字典，并与 JSON 的完整诊断列表精确比较。

对可解析 JSON，位置索引递归遍历源文本并用 RFC 6901 路径关联值。`line` 和 `column` 均为 1-based，指向诊断路径对应 JSON **值**的起始字符，而不是对象属性名的起始字符。对 JSON 解析错误，位置直接取自 `JSONDecodeError.lineno/colno`。

## 合成实验观察

| 合成输入 | 格式 | 退出码 | 观察到的分类与位置 |
| --- | --- | --- | --- |
| `topic-04-cross-field-valid.json` | JSON、文本 | 均为 0 | 零诊断；JSON 的 `valid` 为 `true`，文本为 `valid`。 |
| `topic-04-cross-field-invalid.json` | JSON、文本 | 均为 1 | 两种格式均按相同顺序报告两项 `dangling_reference`，完整诊断列表相等。 |
| 同上 | JSON、文本 | 均为 1 | 两条诊断的位置依次为 `12:9`、`49:9`，分别对应 Idea 来源引用值和 Task 依赖引用值的起始字符。 |
| `topic-04-diagnostic-invalid-json.json` | JSON、文本 | 均为 2 | 两种格式均分类为 `invalid_json`，位置均为 `3:1`；JSON 路径为空字符串，文本以 `<root>` 表示根路径，还原后的诊断相等。 |

这里的“相同分类”指同一输入在两种格式中的 `code` 序列及逐项诊断一致，不把不同错误码强行归并，也不声称与 JSON Schema keyword 等价。所有输入均为固定的本地合成数据。

## 实际测试结果

2026-12-03 从仓库根目录实际运行新增测试命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_04_diagnostic_cli.py' -v`，结果为 **`Ran 3 tests in 0.289s`**、**`OK`**。

随后实际运行任务指定命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，结果为 **`Ran 150 tests in 5.382s`**、**`OK`**，无失败、错误或跳过。新增 3 项进程级测试覆盖有效输入、含两项悬空引用的无效输入及畸形 JSON；每项契约无效或解析错误测试都比较 JSON 与文本的完整诊断，并分别断言相同退出码。

上述耗时只是本次本地测试运行记录，不是性能目标或 SLA。

## 限制

1. 观察仅覆盖三个固定合成输入和本机 Python 环境；没有覆盖真实项目、随机输入、重复 JSON 键、所有 Schema 分支或所有手写校验分支。
2. 数值行列的联合断言只覆盖路径目标实际存在的悬空引用及 JSON 解析错误。非对象根值、缺失字段等没有对应值节点的情况未在本任务中做跨格式联合验证。
3. 列号按 Python 字符串字符位置计算，不是 UTF-8 字节偏移，也未验证编辑器、LSP 或其他工具的列号约定。文本读取的换行规范化及非 ASCII 字符显示宽度未作为跨平台协议验证。
4. 位置索引依赖源文本已通过 `json.loads`；它不是独立 JSON 解析器，也没有用于接受或拒绝文档。JSON 语法分类由标准库异常提供。
5. 文件读取失败、参数错误、标准输出写入失败、深层文档的 CLI 定位和跨平台进程行为未做联合回归。
6. 本任务没有测量定位开销，也没有验证大型文档上的性能或内存边界。

## 未验证假设

- 以值起始位置而非属性名位置定位契约错误是否最适合实际消费者，尚未验证。
- `0/1/2` 仅是本 Spike 的实验性进程约定；是否与其他 Specry CLI 统一、是否需要更细的失败类别，尚未决定。
- JSON 与文本共享错误码是本次回归要求；长期是否还应统一消息、路径、排序、根路径表示和位置语义，尚未验证。
- 本次跨格式一致不关闭任务 4.14 记录的 Schema/手写 validator 差异，也不定义 Schema keyword 到这些错误码的映射。
- 现有组合校验器继续作为诊断来源只是本实验的复用选择，不构成已批准的 Specry 架构。
