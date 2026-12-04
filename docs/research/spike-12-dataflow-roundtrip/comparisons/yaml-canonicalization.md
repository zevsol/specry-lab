# YAML canonicalization：保序发射与递归键排序比较

本文仅对应任务 1.8，是可替换的 Phase-0 合成实验，不是已批准的 Specry 数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；输入、代码和运行结果均在本地，不访问外部模型、付费 API 或公网服务。

## 对照设计

同一组固定输入来自 `spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-comparison.json`。运行器逐个把每个 `source` 传给两种策略，而不是为不同策略选择不同案例：

- **A — `preserve_order`**：`spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization_comparison.py:14` 使用 `yaml.safe_load()` 后以 `allow_unicode=True`、`sort_keys=False`、`line_break="\n"` 调用 `yaml.safe_dump()`。
- **B — `sorted_keys`**：调用 `spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization.py:30` 的 `canonicalize()`；除 `sort_keys=True` 外，解析和发射选项与 A 相同。PyYAML 在嵌套 mapping 上递归应用键排序。

因此，本对照隔离的主要变量是 **mapping 键是否排序**，不是两个不同 YAML 解析器的对比。运行器还分别计算：

- `data_equal`：输出经同一个 `safe_load()` 解析后是否等于输入解析结果；
- `idempotent`：把输出再次送入同一策略是否得到逐字节相同文本。

实际运行环境为 Python 3.14.4、PyYAML 6.0.3。表中的字符串采用 JSON 转义，`\n` 和 `\r\n` 因而不是输入中的额外反斜杠字符。

## 合成观察、取舍与结论限制

以下“观察”来自实际命令输出；“取舍”只解释这些观察直接支持的工程选择；“结论限制”列出每一行不能推出的结论。全部 6 个有效输入在两种策略下均为 `data_equal=true`、`idempotent=true`，共 12 个“输入 × 策略”组合。

| 固定输入 | A：`preserve_order` 观察 | B：`sorted_keys` 观察 | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `flat-crlf-z-a`：`"z: 2\r\na: 雪\r\n"`；同语义的 `flat-lf-a-z`：`"a: 雪\nz: 2\n"` | 两者输出分别为 `"z: 2\na: 雪\n"` 与 `"a: 雪\nz: 2\n"`；换行统一了，但文本仍随输入键序改变。 | 两者都得到 `"a: 雪\nz: 2\n"`。 | A 保留 mapping 的输入顺序；B 牺牲该顺序，换取这两个同语义变体的文本收敛。若目标包含跨键序变体的 canonical 文本，本例支持 B；若键序本身是作者信息，则该重排是损失。 | 只覆盖两个平坦 mapping、每处两个字符串键；不证明所有同语义 YAML 都会收敛，也不裁决键序在真实 authoring 中是否有意义。 |
| `nested-sequence`：`root` 下依次含 `{z: 1, a: 2}`、`{z: 3, a: 4}`，根键顺序为 `root`、`last` | 根键及列表项内键保持输入顺序；sequence 两项顺序不变。 | 根键变为 `last`、`root`，每个列表项内键变为 `a`、`z`；sequence 仍按 `1/2` 后 `3/4` 排列。 | B 的键排序可递归降低 mapping 键序差异，同时本例没有重排 sequence；A 保留更多原始 mapping 展示顺序。 | 仅一个两层结构、两个列表项和整数/boolean 标量；不覆盖深嵌套、异构列表、锚点/别名或顺序敏感的非 mapping 构造。 |
| `comment-and-scalar-styles`：`"# 作者注释\nz: '2'\na: \"雪\"\n"` | 输出 `"z: '2'\na: 雪\n"`。 | 输出 `"a: 雪\nz: '2'\n"`。 | 两者都丢失注释并移除 `雪` 的双引号，同时保留字符串 `'2'` 所需的引号；A 并不比 B 无损，注释损失来自共同的解析—发射路径，而非键排序本身。 | 不覆盖行尾注释、多行字符串、其他标量样式或注释与节点的关联；不能据此判断这些损失对真实用户是否可接受。 |
| `empty-value`：`"empty:\n"` | 输出 `"empty: null\n"`。 | 输出同为 `"empty: null\n"`。 | 两者都显式化空值，获得本例的稳定幂等文本，但原始空标量排版没有保留；键排序不是该差异的原因。 | 不覆盖空文档、空 mapping、空 sequence，也未定义长度、深度或节点数上限。 |
| `unicode-codepoints`：`"z: \"😀\"\na: \"é\"\n"`，其中 `é` 是 U+0065、U+0301 | 输出 `"z: 😀\na: é\n"`；非 BMP 字符和分解码点序列保持。 | 输出 `"a: é\nz: 😀\n"`；除键序外，码点观察与 A 相同。 | 本例中键排序与 Unicode 码点保持可以同时成立，不需要为了 canonical 键序而执行 NFC/NFD。 | 只覆盖所列码点及当前 PyYAML 环境；不证明其他 Unicode 规范化形式、非法 Unicode、双向控制字符、跨解析器或跨版本行为。 |

### 范围化结论

在这组固定合成输入上，若唯一目标是让仅 mapping 键序和 CRLF/LF 不同的同数据文档得到相同文本，B 获得直接支持，A 不满足该目标。反之，若 mapping 原始键序属于必须保留的信息，B 的重排是已观察到的取舍，不能被称为无损往返。

两种策略都保持的是本实验所检查的**解析后数据等价与幂等性**，不是注释、键序、引号或排版的全面保留。本比较不选择 Specry 的长期 YAML 策略，也不批准任何生产架构。

## 总体结论限制

- 样本是 6 个手工固定、规模很小的有效合成输入，不代表真实项目分布，不产生性能或规模结论。
- 本次对照没有包含无效 YAML；重复 key、非字符串 key、多文档、自定义 tag、损坏编码、别名、多行字符串及恢复策略均不在本比较的证据范围内。
- `data_equal` 使用同一 PyYAML 加载器检查输入和输出，不能发现该加载器共同误解释输入与输出的情况，也不是跨解析器语义等价证明。
- `idempotent` 只表示各策略对自身本次输出再次处理时文本不变，不表示 A 能对不同键序输入收敛，也不表示任意有效 YAML 都幂等。
- 精确文本观察绑定当前本地 Python/PyYAML 环境，未验证其他版本或实现。

## 未验证假设

- 假设“同数据的不同 mapping 键序应归一到同一文本”是预期目标；原始键序是否承载作者意图仍未裁决。
- 假设解析后数据等价足以作为首轮 canonicalization 的等价标准；注释和表现层是否必须保留仍需要独立产品决策。
- 假设递归键排序在后续更大数据流文档中仍有价值；真实文档分布、可审查 diff、跨工具稳定性和成本均未验证。

## 本地重放与实际结果

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-comparison.json >/dev/null
python spikes/spike-12-dataflow-roundtrip/src/yaml_canonicalization_comparison.py
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-03 的实际结果：

1. JSON 语法检查退出码为 0。
2. 比较命令退出码为 0，stdout 是包含上述 6 个固定输入、两种精确输出以及 `data_equal`/`idempotent` 布尔值的 JSON；所有 12 个组合的两个布尔值都为 `true`。
3. 完整 `unittest` discovery 实际运行 **10 项测试**，结果为 **`OK`**（本次耗时 0.029 秒；耗时不作为确定性断言）。其中 5 项是新增对照测试，另外 5 项是既有 YAML canonicalization 测试。
4. 新增测试位于 `spikes/spike-12-dataflow-roundtrip/tests/test_yaml_canonicalization_comparison.py`，覆盖固定精确输出、同语义键序变体、嵌套 sequence 顺序、注释/空值损失以及报告重复构建相等；它还逐一断言全部固定输入的解析后数据等价和幂等性。
