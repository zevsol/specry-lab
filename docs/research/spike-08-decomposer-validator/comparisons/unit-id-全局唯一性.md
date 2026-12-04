# unit ID 全局唯一性：命名空间策略比较

## 范围与结论状态

本文对应任务 3.8，用同一组固定合成输入比较两种 **unit ID 查重命名空间处理策略**。这是可替换的 Phase-0 Spike，不批准 Specry 生产 API、Schema、诊断协议、ID 命名规则或架构。既有仓库证据、输入输出契约和边界案例见 `docs/research/spike-08-decomposer-validator/topics/unit-id-全局唯一性.md`。

实验只读取本地合成 JSON 并使用 Python 标准库，没有调用外部模型、付费 API 或公网服务。比较脚本对每个案例分别深拷贝后再运行两种策略，因此两种策略接收相同的字段和值，但不会共享可被修改的候选对象。

## 仓库观察与比较对象

| 策略标识 | 本实验行为 | 实现 |
| --- | --- | --- |
| `global_namespace` | 把 `ideas`、`architecture`、`flows`、`tasks` 中非空字符串 ID 放入同一个原始字符串命名空间；首次之后的同值 ID 得到 `duplicate_unit_id`。 | 复用 `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py` 的 `validate_document`。 |
| `collection_namespace` | 使用 `(collection, id)` 作为查重键；同一集合内的同值 ID 得到 `duplicate_unit_id`，不同集合之间的同值 ID 不构成重复。 | `spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py` 的 `validate_collection_namespace`。 |

两种策略都按 `ideas`、`architecture`、`flows`、`tasks` 及数组索引递增遍历，都跳过非字符串和空字符串 ID，都使用原始字符串精确相等而不做 Unicode 规范化，诊断也都按 `path` 字符串字典序排序。引用字段中的 ID 不作为 unit 定义参与查重。`collection_namespace` 是为本次比较独立实现的对照策略，不是对现有 Spike 03 validator 行为的描述，更不是已批准的替代语义。

## 固定输入与本地重放

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令对下表七个案例各输出一行 JSONL。每行包含 `case`，以及 `global_namespace`、`collection_namespace` 各自的 `diagnostics` 和 `unchanged`。五个 `fixtures/...` 案例原样读取现有夹具；两个 `inline:` 案例从同一有效夹具的深拷贝构造，具体变化见下表和比较脚本的 `fixed_cases`。

第二条命令运行完整本地测试。`spikes/spike-08-decomposer-validator/tests/test_compare_unit_id_global_uniqueness.py` 固定案例顺序、精确诊断和输入不变性，并连续两次以真实子进程执行上述比较脚本，断言输出逐字相同、恰有七行、JSONL 可解析且与直接函数调用一致。

## 同一输入下的观察、取舍与结论限制

以下是实际脚本输出的人工归纳。表中的 `[]` 只表示相应隔离查重策略没有返回重复诊断，不表示输入符合完整 Schema 或引用图约束。七个案例在两种策略下均为 `unchanged: true`。

| 固定输入 | 观察：`global_namespace` | 观察：`collection_namespace` | 取舍 | 本行结论限制 |
| --- | --- | --- | --- | --- |
| `fixtures/unit-id-全局唯一性-valid.json`：四个集合各有一个 unit，四个原始 ID 两两不同 | `[]`。 | `[]`。 | 没有同值 ID，命名空间作用域不影响结果。 | 只有一个最小有效合成文档；零诊断不证明完整 Schema、引用或图校验有效，也不能据此选择作用域。 |
| `fixtures/unit-id-全局唯一性-invalid.json`：只把 Task ID 改为已有 Flow ID `flow.synthetic.unique` | 一项 `duplicate_unit_id`，路径 `/tasks/0/id`，首次路径 `/flows/0/id`。 | `[]`；Flow 与 Task 的键分别为 `("flows", id)`、`("tasks", id)`。 | 全局策略把跨集合同值视为冲突；分集合策略允许该同值，但不提供全局唯一性保证。是否应允许跨类型同值仍是产品语义取舍。 | 只覆盖 Flow/Task 的一对重复；未覆盖其他集合对、多个记录或真实引用消费者。分集合策略的零诊断不是“全局唯一”的证明。 |
| `fixtures/unit-id-全局唯一性-boundary-null.json`：Idea 与 Task 的 ID 都为 `null` | `[]`，两个 `null` 均不进入查重映射。 | `[]`，同样跳过两个值。 | 两种策略都把结构无效值排除在查重职责之外，作用域选择对此无影响。 | 不表示 `null` ID 或文档有效；未在本入口验证结构错误诊断，也未运行引用/图校验。 |
| `fixtures/unit-id-全局唯一性-boundary-empty.json`：Idea 与 Task 的 ID 都为空字符串 | `[]`，两个空字符串均不进入查重映射。 | `[]`，同样跳过两个值。 | 与 `null` 案例相同；查重作用域和必填/非空校验保持分离。 | 不表示空 ID 或文档有效；未覆盖纯空白、长度上限或其他错误类型。 |
| `fixtures/unit-id-全局唯一性-boundary-unicode.json`：Idea 的 `unit.é.雪` 与 Architecture 的 `unit.é.雪` 原始字符串不同但 NFC 等价；Flow 与 Task 都为 `流程.雪.🧪` | 只报告 Flow/Task 的精确重复：一项 `duplicate_unit_id`，路径 `/tasks/0/id`，首次路径 `/flows/0/id`；NFC 等价对不报告。 | `[]`；NFC 等价对仍不合并，Flow/Task 的同值又因集合不同而不构成重复。 | 两种策略都保持原始字符串精确比较；差异仅来自跨集合同值是否冲突。全局策略能发现该跨集合精确重复，分集合策略保留它。 | 只覆盖一对 NFC 等价 ID 和一组中文/Emoji 精确同值；未覆盖其他规范化形式、大小写折叠、空白清理、易混淆字符或真实 ID 分布。 |
| `inline:duplicate-within-tasks`：把 `tasks[0]` 深拷贝追加为 `tasks[1]`，两者均为 `task.synthetic.unique` | 一项 `duplicate_unit_id`，路径 `/tasks/1/id`，首次路径 `/tasks/0/id`。 | 完整诊断与全局策略相同。 | 对同集合重复，两种策略提供相同的检测、定位和首次路径；分集合作用域没有削弱这一项检查。 | 只覆盖同一 Tasks 数组中的两次出现；未覆盖同一 ID 三次以上、其他集合、多错误聚合或自然数索引排序。 |
| `inline:mixed-scope-duplicates`：把 Architecture ID 改为 Idea ID `idea.synthetic.unique`，并追加一个同 ID Task | 两项诊断：跨集合 Idea/Architecture 重复位于 `/architecture/0/id`，同集合 Task 重复位于 `/tasks/1/id`。 | 只保留 `/tasks/1/id` 的同集合 Task 诊断，不报告 Idea/Architecture 同值。 | 同一输入可同时含两种重复；全局策略报告两类，分集合策略只报告同集合类。诊断总数因此不能直接跨作用域解释为“错误更多”或“实现更好”。 | 只覆盖一个 Idea/Architecture 对和一个 Task 对；未证明真实错误分布、修复成本、跨主题聚合语义或引用解析正确性。 |

## 实际运行结果

2026-12-03 在仓库根目录实际执行上述两条命令，观察到：

- 比较脚本输出 **7 行 JSONL**，结果与上表一致；七例在两种策略下均为 `unchanged: true`。
- `global_namespace` 在有效、`null`、空字符串三个案例返回 `[]`，在跨集合无效夹具、Unicode 精确跨集合重复、同集合重复和混合案例分别返回 1、1、1、2 项诊断。
- `collection_namespace` 只在同集合重复和混合案例各返回 1 项诊断，其余五例均返回 `[]`。这些零诊断只描述分集合策略，不改变当前探索性全局工作定义。
- 完整测试结果为 **`Ran 88 tests in 1.862s`**、**`OK`**，无失败或跳过。其中新增 6 项比较测试，既有 82 项测试仍通过。
- `1.862s` 只是这一次完整 unittest 的运行记录，不是两种策略的独立性能测量、目标或 SLA。

## 有证据边界的结论

在这七个固定输入上，两种策略对同集合重复、非字符串/空字符串跳过规则和原始字符串精确比较的结果一致；差异只出现在跨集合原始 ID 同值时。实验支持“`(collection, id)` 作用域不会报告跨集合同值，而共享 ID 作用域会报告”这一窄范围观察，也显示同一输入可以同时包含仅全局策略可见和同集合两种重复。

本实验不证明哪一种命名空间更符合真实 Specry 使用方式，不推断性能、内存、迁移成本或消费者偏好，也不把探索性的全局唯一性工作定义提升为已批准架构。

## 结论限制

1. 样本只有五个既有合成夹具和两个从内联有效夹具构造的变化，未使用真实项目、真实生产者或版本化文档，不能推断实际冲突分布。
2. 比较对象是查重键的作用域，不是完整 Schema 引擎、引用解析器或图校验器；`collection_namespace` 也不代表现有产品行为。
3. 两种策略共享遍历、无效值跳过、诊断形状、首次路径和排序约定，因此本实验没有比较这些维度的替代方案，也没有评估首错返回或报告全部出现位置。
4. Unicode 结果只说明原始字符串精确比较，不证明 NFC/NFD/NFKC/NFKD、大小写、空白、不可见字符或规范化安全语义已经决定。
5. `null` 和空字符串案例的零诊断不表示整体有效；本比较没有验证完整 Schema parity、引用目标存在性、依赖图或跨主题诊断聚合。
6. `unchanged: true` 只表示函数调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存性质。
7. 本实验没有测量两种策略的耗时、吞吐量或内存；完整套件耗时不能用于策略性能推断。

## 未验证假设

- 长期唯一性作用域应采用全文档原始 ID、`(collection, id)` 还是其他命名空间，仍未决定；需要独立产品契约和真实使用证据。
- 跨集合同值 ID 是否会影响引用解析、自动修复、重命名或迁移，尚未验证；本实验没有执行这些消费者。
- 原始字符串精确相等、不做 Unicode 规范化/大小写折叠/空白清理，以及把无效 ID 的结构诊断交给其他校验职责，都只是当前实验假设。
- 当前 `duplicate_unit_id`、中文消息、JSON Pointer 定位、首次定义路径和排序是否应跨版本保留，尚未决定。
- 本次结果不构成对 Specry 生产 API、Schema、诊断协议、存储格式或架构的批准。
