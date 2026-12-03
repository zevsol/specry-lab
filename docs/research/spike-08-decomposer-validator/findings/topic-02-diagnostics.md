# Topic 02：诊断码、行列定位与 CLI exit code 联合回归

## 范围与结论状态

本文对应任务 2.16，只验证本地合成 JSON 文档在隔离 CLI 中的诊断码、源文本行列位置、JSON/文本输出分类和进程退出码。该工作是可替换的 Phase-0 Spike，不批准 Specry 生产诊断协议、CLI 契约或校验器架构。

实现位于 `spikes/spike-08-decomposer-validator/src/topic_02_diagnostic_cli.py`，测试位于 `spikes/spike-08-decomposer-validator/tests/test_topic_02_diagnostic_cli.py`。实现使用 Python 标准库和现有 `topic_02_cross_field.validate_document`，没有调用外部模型、付费 API 或公网服务。

## 仓库观察

- 任务开始前的组合校验入口已经返回 `code/path/message`，但没有源文本行列字段，也没有面向本主题校验结果的 JSON/文本双格式 CLI。
- 既有无效夹具 `topic-02-cross-field-invalid.json` 依次产生两项 `dangling_reference` 和两项 `missing_required_field`，按路径排序后顺序为悬空引用、缺失 `kind`、缺失 `expected`、悬空依赖；有效夹具 `topic-02-cross-field-valid.json` 产生零诊断。
- 两个缺失字段诊断指向源文档中不存在的值节点，因此本实验保留未知位置，而不是把父对象或邻近属性伪装成精确目标位置。
- 新 CLI 保留既有诊断的内容和顺序，只增加位置及序列化；任务没有修改嵌套字段检查、图检查或 Schema。

## 实验约定与复现

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/topic_02_diagnostic_cli.py --format json spikes/spike-08-decomposer-validator/fixtures/topic-02-cross-field-invalid.json
python -B spikes/spike-08-decomposer-validator/src/topic_02_diagnostic_cli.py --format text spikes/spike-08-decomposer-validator/fixtures/topic-02-cross-field-invalid.json
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

前两条命令预期退出 1。CLI 的实验性退出码为：有效文档 0，存在契约诊断 1，JSON 解析错误 2。`argparse` 参数错误沿用其退出 2 行为；本次联合测试覆盖前三类实际进程结果，不覆盖文件读取失败。

JSON 输出包含 `format`、`valid` 和 `diagnostics`；每项诊断包含 `code`、`path`、`message`、`line`、`column`。文本输出逐项包含相同的五类信息，根路径显示为 `<root>`，未知行列显示为 `?:?`；有效文档输出 `valid`。

对可解析 JSON，位置索引递归遍历源文本并用 RFC 6901 路径关联值。`line` 和 `column` 均为 1-based，指向诊断路径对应 JSON **值**的起始字符，而不是对象属性名的起始字符。路径没有对应值时，JSON 的两个位置字段均为 `null`。对 JSON 解析错误，位置直接取自 `JSONDecodeError.lineno/colno`。

## 合成实验观察

| 合成输入 | 格式 | 退出码 | 观察到的分类与位置 |
| --- | --- | --- | --- |
| `topic-02-cross-field-valid.json` | JSON、文本 | 均为 0 | 零诊断；JSON 的 `valid` 为 `true`，文本为 `valid`。 |
| `topic-02-cross-field-invalid.json` | JSON、文本 | 均为 1 | 两种格式均按相同顺序报告 `dangling_reference`、`missing_required_field`、`missing_required_field`、`dangling_reference`。 |
| 同上 | JSON、文本 | 均为 1 | 两项悬空引用位置均为 `12:9` 与 `47:9`；两项缺失字段在 JSON 中均为 `line: null, column: null`，在文本中均为 `?:?`。测试将文本逐行解析并还原未知位置后，与 JSON 的完整诊断列表精确比较且相等。 |
| `topic-02-diagnostic-invalid-json.json` | JSON、文本 | 均为 2 | 两种格式均分类为 `invalid_json`，位置均为 `3:1`；JSON 路径为空字符串，文本以 `<root>` 表示根路径。 |

这里的“相同分类”指同一输入在两种格式中的 `code` 序列及逐项诊断一致，不把不同错误码强行归并，也不声称与 JSON Schema keyword 等价。所有输入均为固定的本地合成数据。

## 实际测试结果

2026-12-03 从仓库根目录实际运行指定命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v`，最终结果为 **`Ran 72 tests in 1.680s`**、**`OK`**，无失败或跳过。新增 3 项进程级测试覆盖有效输入、同时含两类契约诊断的无效输入及畸形 JSON；既有 69 项测试均通过。

`1.680s` 只是本次本地测试运行记录，不是性能目标或 SLA。

## 限制

1. 观察仅覆盖三个固定合成输入和本机 Python 环境；没有覆盖真实项目、随机输入、重复 JSON 键、所有 Schema 分支或所有手写校验分支。
2. 数值行列的联合断言只覆盖路径目标实际存在的两项悬空引用及 JSON 解析错误。缺失字段的回归只验证未知位置在两种格式中一致，不证明父对象投影、属性名位置或其他缺失字段定位策略。
3. 列号按 Python 字符串字符位置计算，不是 UTF-8 字节偏移，也未验证编辑器、LSP 或其他工具的列号约定。文本读取的换行规范化及非 ASCII 字符显示宽度未作为跨平台协议验证。
4. 位置索引依赖源文本已通过 `json.loads`；它不是独立 JSON 解析器，也没有用于接受或拒绝文档。JSON 语法分类由标准库异常提供。
5. 文件读取失败、参数错误、标准输出写入失败和跨平台进程行为未做联合回归。
6. 本任务没有测量定位开销，也没有验证大型文档上的性能或内存边界。

## 未验证假设

- 缺失字段使用 `null`/`?:?`、已存在值使用值起始位置，是否最适合实际消费者尚未验证。
- `0/1/2` 仅是本 Spike 的实验性进程约定；是否与其他 Specry CLI 统一、是否需要更细的失败类别，尚未决定。
- JSON 与文本共享错误码是本次回归要求；长期是否还应统一消息、路径、排序、根路径表示、未知位置表示和位置语义，尚未验证。
- 现有组合校验器继续作为诊断来源只是本实验的复用选择，不构成已批准的 Specry 架构。
