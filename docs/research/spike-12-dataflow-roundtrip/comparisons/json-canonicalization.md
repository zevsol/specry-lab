# JSON canonicalization：保序发射与递归键排序比较

本文仅对应任务 2.8，是可替换的 Phase-0 合成实验，不是已批准的 Specry 数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；输入、代码和运行结果均在本地，不访问外部模型、付费 API 或公网服务。

## 对照设计

同一组固定输入来自 `spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-comparison.json`。运行器逐个把每个 `source` 传给两种策略，而不是为不同策略选择不同案例：

- **A — `preserve_order`**：`spikes/spike-12-dataflow-roundtrip/src/json_canonicalization_comparison.py:25` 用拒绝重复 key 的 `json.loads()` 解析后，以 `ensure_ascii=False`、`sort_keys=False`、`separators=(",", ":")` 调用 `json.dumps()`，并追加一个 LF。
- **B — `sorted_keys`**：调用 `spikes/spike-12-dataflow-roundtrip/src/json_canonicalization.py:32` 的 `canonicalize()`；输出使用与 A 相同的 Unicode、紧凑分隔符和末尾 LF 选项，但 `sort_keys=True`，由 Python 在嵌套 object 上递归应用键排序。

因此，本对照隔离的主要发射变量是 **object 键是否排序**，不是两个不同 JSON 解析器的对比。两者拒绝重复 key 的诊断实现不同，但固定输入均为有效 JSON，本比较不评估无效输入或诊断优劣。运行器还分别计算：

- `data_equal`：输出经同一个拒绝重复 key 的加载器解析后是否等于输入解析结果；
- `idempotent`：把输出再次送入同一策略是否得到逐字节相同文本。

实际运行环境为 Python 3.14.4，仅使用标准库。表中的字符串采用 JSON 转义，`\n`、`\r\n` 和 `\uXXXX` 因而不是对实际字符的额外解释；精确源文本以夹具为准。

## 合成观察、取舍与结论限制

以下“观察”来自实际命令输出；“取舍”只解释这些观察直接支持的工程选择；“结论限制”列出每一行不能推出的结论。全部 6 个有效输入在两种策略下均为 `data_equal=true`、`idempotent=true`，共 12 个“输入 × 策略”组合。

| 固定输入 | A：`preserve_order` 观察 | B：`sorted_keys` 观察 | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| 同一等价组的 `flat-crlf-z-a`：CRLF、键序 `z,a`、字面 `雪`；`flat-lf-escaped-a-z`：LF、键序 `a,z`、源文本 `"雪"` | 两者输出分别为 `"{\"z\":2,\"a\":\"雪\"}\n"` 与 `"{\"a\":\"雪\",\"z\":2}\n"`；空白、换行和 Unicode 转义统一了，但文本仍随输入键序改变。 | 两者都得到 `"{\"a\":\"雪\",\"z\":2}\n"`。 | A 保留 object 的输入顺序；B 牺牲该顺序，换取这两个同数据变体的文本收敛。若目标包含跨键序变体的 canonical 文本，本例支持 B；若键序本身是作者信息，则该重排是损失。 | 只覆盖两个平坦 object、每处两个字符串键及一个整数/字符串值；不证明所有同数据 JSON 都会收敛，也不裁决键序在真实 authoring 中是否有意义。 |
| `nested-array`：根键顺序为 `root,last`；`root` 数组依次含 `{z:1,a:2}`、`{z:3,a:4}` | 输出 `"{\"root\":[{\"z\":1,\"a\":2},{\"z\":3,\"a\":4}],\"last\":true}\n"`；根键及数组项内键保持输入顺序，数组项顺序不变。 | 输出 `"{\"last\":true,\"root\":[{\"a\":2,\"z\":1},{\"a\":4,\"z\":3}]}\n"`；根键和每个数组项内键被排序，数组仍按 `1/2` 后 `3/4` 排列。 | B 的递归键排序可降低 object 键序差异，同时本例没有重排 array；A 保留更多原始 object 展示顺序。两者都保留布尔值 `true`，没有变成整数 `1`。 | 仅一个两层结构、两个数组项和整数/boolean 值；不覆盖深嵌套、异构数组、顺序敏感的非 array 构造或大型数据流图。 |
| `null-value`：`"{\"empty\":null}\n"` | 输出 `"{\"empty\":null}\n"`，显式 `null` 和键均保留。 | 输出同为 `"{\"empty\":null}\n"`。 | 两者都保留显式空值并获得本例的稳定幂等文本；单键 object 没有键排序差异。本比较没有测试“省略键”这一替代策略。 | 不覆盖缺失字段与显式 `null` 的产品语义，也不代表空输入、空字符串或任意可空关系已经验证。 |
| `empty-containers`：`items:[]`、`meta:{}`、`empty:null`、`text:""`，键序如上 | 输出 `"{\"items\":[],\"meta\":{},\"empty\":null,\"text\":\"\"}\n"`；所有空值及原键序保留。 | 输出 `"{\"empty\":null,\"items\":[],\"meta\":{},\"text\":\"\"}\n"`；空 array、空 object、`null` 和空字符串均保留，仅键序改变。 | 本例中递归排序与保留多种空值可以同时成立；B 的规范化收益仍伴随原始键序损失。 | 不覆盖长度、深度或节点数上限，也不证明空容器在真实数据流模型中应与缺失字段等价或不等价。 |
| `unicode-codepoints`：源文本以代理对 `"\ud83d\ude00"` 表示 😀，以 `"e\u0301"` 表示 U+0065、U+0301 | 输出 `"{\"z\":\"😀\",\"a\":\"é\"}\n"`；字符直接输出，非 BMP 字符和分解码点序列保持。 | 输出 `"{\"a\":\"é\",\"z\":\"😀\"}\n"`；除键序外，码点观察与 A 相同。 | 本例中键排序与 Unicode 码点保持可以同时成立，不需要为了 canonical 键序而执行 NFC/NFD；两种策略都不保留原转义书写形式。 | 只覆盖所列码点及当前 Python 环境；不证明其他规范化形式、孤立代理项、非法 UTF-8、双向控制字符、跨解析器或跨版本行为。 |

### 范围化结论

在这组固定合成输入上，若目标是让仅 object 键序、空白、CRLF/LF 和 `雪` 的转义书写不同的同数据文档得到相同文本，B 获得直接支持，A 不满足其中的跨键序收敛目标。反之，若 object 原始键序属于必须保留的信息，B 的重排是已观察到的取舍，不能被称为无损往返。

两种策略都保持的是本实验所检查的**解析后数据等价与幂等性**，不是空白、换行、字符串转义或所有原始键序的全面保留。A 虽保留键序，仍会丢失排版和转义书写形式。本比较不选择 Specry 的长期 JSON 策略，也不批准任何生产架构。

## 总体结论限制

- 样本是 6 个手工固定、规模很小的有效合成输入，不代表真实项目分布，不产生性能或规模结论。
- 本次对照没有包含无效 JSON；语法错误、重复 key 的诊断差异、损坏编码和恢复策略均不在本比较的证据范围内。分数、指数、非有限浮点数、大整数、负零及跨运行时数值等价也未验证。
- `data_equal` 使用同一个 Python JSON 加载器检查输入和输出，不能发现该加载器共同误解释输入与输出的情况，也不是跨解析器语义等价证明。
- `idempotent` 只表示各策略对自身本次输出再次处理时文本不变，不表示 A 能对不同键序输入收敛，也不表示任意有效 JSON 都幂等。
- 精确文本观察绑定当前本地 Python 3.14.4 环境，未验证其他版本或实现，也未验证与 JCS 或任何外部 canonical JSON 标准的兼容性。

## 未验证假设

- 假设“同数据的不同 object 键序应归一到同一文本”是预期目标；原始键序是否承载作者意图仍未裁决。
- 假设解析后数据等价和幂等性足以作为首轮 canonicalization 的判定标准；排版、转义书写和原始键序是否必须保留仍需要独立产品决策。
- 假设递归键排序在后续更大数据流文档中仍有价值；真实文档分布、可审查 diff、跨工具稳定性和成本均未验证。
- 后续仍需独立决定这些候选行为是否进入长期契约；本文不批准 Specry 架构、生产 API、诊断 schema 或 JSON 作为最终格式。

## 本地重放与实际结果

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-comparison.json >/dev/null
python spikes/spike-12-dataflow-roundtrip/src/json_canonicalization_comparison.py
python -m unittest discover -s spikes/spike-12-dataflow-roundtrip/tests -v
```

2026-12-03 的实际结果：

1. JSON 语法检查退出码为 0。
2. 比较命令退出码为 0，stdout 是包含上述 6 个固定输入、两种精确输出以及 `data_equal`/`idempotent` 布尔值的 JSON；所有 12 个组合的两个布尔值都为 `true`。
3. 完整 `unittest` discovery 实际运行 **47 项测试**，结果为 **`OK`**（本次耗时 0.071 秒；耗时不作为确定性断言）。其中 6 项是新增 JSON 对照测试，其余 41 项是当前套件中的既有测试。
4. 新增测试位于 `spikes/spike-12-dataflow-roundtrip/tests/test_json_canonicalization_comparison.py:25`，覆盖固定精确输出、同数据格式变体、嵌套 array 顺序、`null`/空容器、Unicode 码点以及报告重复构建相等；它还逐一断言全部固定输入的解析后数据等价和幂等性。
5. 三条命令均只读取本地文件并执行本地 Python 代码，没有调用外部模型、付费 API 或公网服务。
