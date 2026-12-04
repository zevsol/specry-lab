# root object 与 additional properties：两种处理策略比较

## 范围与策略

本文对应任务 1.8，只比较可替换 Phase-0 原型对**已解析根值**的处理，不批准 Specry 生产 API、Schema、兼容策略或架构。所有输入均为本地固定合成数据；实验没有调用外部模型、付费 API 或公网服务。既有证据与诊断定义见 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md`。

两种策略共享“非对象根值返回 `invalid_document`”的边界，只在对未知根属性的处理上不同：

| 策略标识 | 本实验行为 | 实现 |
| --- | --- | --- |
| `reject_additional_properties` | 对每个未知根属性返回 `unknown_root_property`，用 RFC 6901 `path` 定位，并按 `path` 排序。 | `spikes/spike-08-decomposer-validator/src/root_object_与_additional_properties.py:4` 的 `validate_document`。 |
| `ignore_additional_properties` | 对象根值中的未知根属性不产生诊断；非对象根值仍复用上述根类型诊断。它不删除或改写未知属性。 | `spikes/spike-08-decomposer-validator/src/compare_root_object_and_additional_properties.py:17` 的 `ignore_additional_properties`。 |

这里不是完整 JSON Schema 与手写校验器的对比。两个策略都只覆盖本主题隔离出的根类型和未知根属性行为，不检查四个已知数组的缺失、类型或嵌套内容。

## 固定输入与本地重放

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_root_object_and_additional_properties.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令对下表五个案例各输出一行 JSONL。每行都包含 `reject_additional_properties` 和 `ignore_additional_properties` 两组结果；每组记录 `diagnostics` 与 `unchanged`。脚本从同一已解析案例分别深拷贝出两份候选值，再交给两种策略，避免一个策略影响另一个策略的输入。第二条命令运行全部本地单元测试，其中比较测试连续执行两次 CLI 并断言输出逐字相同、JSONL 可解析且与直接函数调用一致。

## 同一输入下的观察与取舍

“无诊断”仅表示对应策略在本实验覆盖范围内没有报告问题，不等于完整文档有效。所有 `unchanged` 均为本次运行中策略调用前后候选值的相等性比较结果。

| 固定输入 | 观察结果：`reject` / `ignore` | 取舍 | 本行结论限制 |
| --- | --- | --- | --- |
| `fixtures/root-object-与-additional-properties-valid.json`：四个已知根字段，无额外属性 | 两者均返回 `[]`，`unchanged: true`。 | 此例没有未知属性，严格策略的诊断收益和忽略策略的兼容收益都没有被触发，因此不能据此选择策略。 | 只覆盖一个最小合成文档；无诊断不证明它通过完整 Schema，也不代表其他有效文档。 |
| `fixtures/root-object-与-additional-properties-invalid.json`：在共同有效输入上仅增加 `"unexpected": true` | 严格策略返回一个 `unknown_root_property`，`path: "/unexpected"`，消息含原属性名；忽略策略返回 `[]`。两者 `unchanged: true`。 | 严格策略能暴露拼写漂移或未建模数据并给出定位，但可能拒绝未来扩展字段；忽略策略允许该字段无诊断通过，但也失去这次漂移信号，后续只读已知字段的消费者可能遗漏其语义。 | 只有一个布尔值未知字段，没有真实生产者、版本协商或扩展字段；不能量化兼容性收益或严格拒绝的成本。 |
| `fixtures/root-object-与-additional-properties-boundary-empty.json`：增加空字符串属性名，值为 `null` | 严格策略返回一个 `unknown_root_property`，`path: "/"`，区别于根路径 `""`；忽略策略返回 `[]`。两者 `unchanged: true`。 | 严格策略按属性是否存在进行检查，不会因空名或空值而跳过，但需要正确区分空名属性路径与根路径；忽略策略避免为该异常名称产生诊断，同时也无法提示它是畸形数据还是扩展。 | 只覆盖已由 JSON 解析器接受的单个空名/`null` 案例；未覆盖重复 JSON 键、名称长度上限或解析失败。 |
| `fixtures/root-object-与-additional-properties-boundary-unicode.json`：增加属性名 `雪/配置~` | 严格策略返回一个 `unknown_root_property`，消息保留原名，`path: "/雪~1配置~0"`；忽略策略返回 `[]`。两者 `unchanged: true`。 | 严格策略提供可定位诊断，但必须保留原名并转义 JSON Pointer 的 `/`、`~`；忽略策略无需为该字段构造诊断，却完全不报告其存在。 | 只覆盖一个 Unicode/保留字符名称；未验证 Unicode 规范化等价、其他编码边界、诊断本地化或机器消费者如何处理路径。 |
| `inline:array-root`：脚本内固定合成根值 `[]` | 两者均返回一个 `invalid_document`，`path: ""`，消息为 `拆解契约根值必须是对象。`；两者 `unchanged: true`。 | 根类型门槛与未知属性策略正交：选择忽略额外属性不等于接受数组根值。此例不能区分两种未知属性策略。 | 只覆盖已解析的数组根值；未覆盖 `null`、标量、畸形 JSON 文本或解析器诊断。 |

## 实际运行结果

2026-12-03 在仓库根目录执行上述命令，观察到：

- 比较脚本成功输出 **5 行 JSONL**，逐案例结果与上表一致；五种输入在两种策略下均为 `unchanged: true`。
- 单元测试首次实际结果为 **`Ran 11 tests in 0.038s`**、**`OK`**；最终复跑为 **`Ran 11 tests in 0.036s`**、**`OK`**。其中新增 5 项比较测试覆盖固定案例集合、两种策略差异、非对象共同行为、输入不变和 CLI 重复执行一致性；既有 6 项测试仍通过。
- `0.038s` 与 `0.036s` 只是两次本地运行记录，不是性能目标，也不能外推到其他规模或环境。

## 结论限制

1. 在这组固定输入上，两种策略只在三个含额外根属性的对象案例中出现差异；共同有效对象和数组根值结果相同。这是一项合成行为观察，不是默认策略决策。
2. 样本仅覆盖五个确定性案例，未使用真实项目或版本化生产者，不能推断真实数据分布、迁移成本、前向兼容性或诊断收益。
3. 忽略策略是为隔离 `additionalProperties` 语义而写的最小实验函数，不是 Spike 03 完整校验器的替身；严格策略也未在本实验中执行完整 JSON Schema。
4. 本实验没有测量性能、内存或大规模诊断聚合，没有验证多错误与其他校验主题的组合，也没有比较外部 Schema 引擎。
5. `unchanged: true` 只说明本次函数调用前后的 Python 值相等，不证明序列化 round-trip、键顺序、并发共享或其他运行时性质。

## 未验证假设

- 严格拒绝未知根属性能在真实演进中净减少拼写漂移或未建模数据，且其扩展兼容成本可接受；本实验没有验证这一权衡。
- 忽略未知根属性能带来实际前向兼容收益，且消费者遗漏未知字段语义不会造成不可接受的问题；本实验没有版本化端到端证据。
- 当前错误码、原属性名消息和 JSON Pointer 对消费者具有长期机器可读性与可定位价值；尚未由真实消费者验证。
- 非对象根值与额外根属性应继续共用当前诊断协议；跨主题聚合、排序和版本兼容尚未验证。
