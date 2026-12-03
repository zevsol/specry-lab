# 任务 2.3：夹具校验 CLI 实验

## 范围与接口

`spikes/spike-03-decomposer-contract/cli.py` 是仅使用 Python 标准库的实验入口，接收一个 JSON 文件路径，调用任务 2.2 的 `validate_document(document)`，不修改校验器或 OpenSpec 契约：

```sh
python spikes/spike-03-decomposer-contract/cli.py spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json
```

标准输出为 `{"diagnostics": [...]}`，采用两空格缩进、保留中文并以换行结束；诊断对象保持 `code`、`path`、`message` 字段顺序。CLI 不对诊断数组排序，而是保留校验器的确定遍历顺序。标准错误在已测试路径中为空。

本实验定义的退出码为：

- `0`：输入可读取、可解析，且契约校验没有诊断；
- `1`：输入可读取、可解析，但契约校验返回至少一项诊断；
- `2`：参数数量错误、文件无法按 UTF-8 读取，或 JSON 解析失败。

输入错误也使用相同的 JSON envelope；`invalid_json` 包含确定的行列号，`input_error` 不包含操作系统错误文本，`invalid_arguments` 给出简短用法。以上代码和输出形状都不是已批准的 Specry 协议。

## 观察结果

- 从仓库根目录实际运行 `python -m unittest discover -s spikes/spike-03-decomposer-contract/tests -v`，结果为 `Ran 13 tests`、`OK`。
- 有效夹具的退出码为 `0`，输出空诊断数组；四个单故障无效夹具的退出码均为 `1`，完整标准输出与各自诊断预言一致。
- CLI 专用的 `fixtures/cli/multiple-diagnostics.json` 在架构记录、第一个任务和第二个任务中依次产生 `invalid_text`、`dangling_reference`、`missing_acceptance_assertions`。测试比较完整 JSON 文本，并连续运行两次，观察到相同顺序和相同输出。
- malformed JSON、不存在的文件、缺少参数和多余参数均返回 `2`，同时仍输出稳定 JSON 诊断。
- 六个 CLI 测试方法通过子进程检查真实退出码、stderr 和完整 stdout；连同原有七个校验器测试，全部通过。
- 所有新增夹具均为合成数据；实现和测试没有调用外部模型、付费 API 或公网服务。

## 限制

- “稳定”指同一输入与当前校验器产生相同文本，不是对语义等价但数组顺序不同的输入做规范化，也不承诺跨版本消息不变。
- 顺序测试覆盖一个三诊断夹具和四个单诊断夹具，没有穷举所有诊断组合；输出格式固定依赖当前 `json.dumps` 调用和诊断字段构造顺序。
- 已测试文件不存在和 malformed JSON，但没有实际构造权限错误、非 UTF-8 文件、目录输入或输出管道关闭等操作系统场景。
- CLI 只处理单个文件，不支持 stdin、批量输入、机器可配置格式或 JSON Schema 全量校验；校验能力仍受任务 2.2 所列限制约束。
- 输入错误的 `path` 固定为空字符串，读取错误省略文件名和底层原因；这有利于稳定比较，但可能降低实际排障信息量。

## 未验证假设

- 保留校验器遍历顺序是否比按路径排序更符合自动化消费者需求，尚未经过真实消费者评估。
- `0`/`1`/`2` 的退出码划分、统一 envelope、中文消息和输入错误代码是否适合长期接口，均未获得产品或架构批准。
- 精确 stdout 比较能否作为长期回归预言尚未验证；它适合当前可替换 Spike，但可能在诊断文案演进时增加维护成本。
- 当前实验没有证明该 CLI 可扩展到大型夹具、增量拆解或真实 Specry 工作流。
