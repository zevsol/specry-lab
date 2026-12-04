# unit ID 全局唯一性：阶段总结

## 范围与结论状态

本文对应任务 3.10，汇总任务 3.1–3.9 的仓库观察、本地合成实验、策略比较和固定规模计数。路径均相对仓库根目录；表中的 `fixtures/` 相对路径均相对于 `spikes/spike-08-decomposer-validator/`。

本工作是可替换的 Phase-0 Spike，不批准 Specry 生产 API、Schema、诊断协议、ID 命名规则、存储格式或架构。下文“支持”只表示指定仓库文件或固定合成输入提供了可重放证据，不表示真实项目需求、长期产品语义或生产容量已经得到验证。

本主题原型的探索性工作定义是：只把 `ideas`、`architecture`、`flows`、`tasks` 中的记录视为 unit 定义，将其中非空字符串 `id` 放入同一个原始字符串命名空间；引用字段里的 ID 不额外计为 unit 定义。这个定义用于隔离实验，不是现有 Schema 已表达的约束，也不是已批准的 Specry 决策。

## 支持证据

### 仓库观察

| 编号 | 来源 | 可重核对的观察 | 证据边界 |
| --- | --- | --- | --- |
| R1 | `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json:13-62` | 四个 unit 根数组没有声明 `uniqueItems`；公共 `id` 只有 `type: string` 与 `minLength: 1`。现有 `uniqueItems: true` 位于 `references` 和 `optionalReferences`，约束引用数组元素而非 unit 定义的全局 ID。 | 这是 Schema 文本观察；没有在这里执行外部 Schema 引擎，也不能由数组记录整体唯一推出按 `id` 跨数组唯一。 |
| R2 | `spikes/spike-03-decomposer-contract/validator.py:144-177` | Spike 03 手写 validator 按四个集合分别建立 ID `set`；缺少、非字符串或空字符串 ID 有结构诊断，有效 ID 只加入对应集合，这段没有重复检测分支，也没有跨集合共享命名空间。 | 只描述当前手写实现，不证明分类型命名空间是产品选择，也不代表其他 validator 的行为。 |
| R3 | `docs/research/spike-03-decomposer-contract/validator.md:33-46`、`docs/research/spike-03-decomposer-contract/schema.md:84-95` | 既有研究明确把“对象 ID 重复”列为未覆盖，把“ID 唯一性作用域”和 ID 命名规则列为未确定；纯空白、永久稳定等语义也未由 `minLength: 1` 决定。 | 既有研究是限制与假设的记录，不是全局唯一性已获批准的证据。 |

任务 3.1 的三个内联只读探测还观察到：Spike 03 validator 对有效输入、同集合重复和跨集合重复均返回 `[]`，且输入值未变。该结果只说明旧 validator 未检出这些重复，不表示重复输入满足长期契约；构造、输出和限制见 `docs/research/spike-08-decomposer-validator/topics/unit-id-全局唯一性.md:40-102`。

### 本地合成行为与诊断

隔离实现位于 `spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py:1-31`。它按 `ideas`、`architecture`、`flows`、`tasks` 及数组索引递增遍历，以 ID 到首次路径的映射查重；首次之后再次出现同一非空原始字符串时返回 `duplicate_unit_id`，当前 `/id` JSON Pointer 作为 `path`，消息保留重复值与首次路径。返回前诊断按 `path` 字符串字典序排序。非字符串和空字符串被跳过，不进入查重映射。

| 合成证据 | 实际行为与回归断言 | 不能由此推出 |
| --- | --- | --- |
| `fixtures/unit-id-全局唯一性-valid.json`；`spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py:15-42` | 四个集合各有一个 ID 两两不同的 unit；专项查重返回 `[]`，测试断言输入不变。 | 不证明完整 Schema、引用或图约束均有效。 |
| `fixtures/unit-id-全局唯一性-invalid.json`；`spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py:49-67`；`spikes/spike-08-decomposer-validator/tests/test_compare_unit_id_global_uniqueness.py:50-75` | Task 与既有 Flow 都使用 `flow.synthetic.unique`；全局策略只报告 `/tasks/0/id` 的一项 `duplicate_unit_id`，首次路径为 `/flows/0/id`。比较回归精确断言完整诊断。 | 不证明跨集合同值在真实消费者中一定有害，也不决定长期唯一性作用域。 |
| `fixtures/unit-id-全局唯一性-boundary-null.json`、`fixtures/unit-id-全局唯一性-boundary-empty.json`；`spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py:44-68` | 两个 `null` 或两个空字符串均不产生重复诊断，测试先确认边界值确实存在，再断言 `[]` 和输入不变。 | 零诊断不表示这些 ID 或文档整体有效；本入口没有替代结构校验。 |
| `fixtures/unit-id-全局唯一性-boundary-unicode.json`；`spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py:70-93` | `unit.é.雪` 与 `unit.é.雪` 原始字符串不同但 NFC 等价，不合并；Flow/Task 的 `流程.雪.🧪` 精确同值，只诊断 `/tasks/0/id`，消息保留 Unicode 和首次路径 `/flows/0/id`。 | 未覆盖其他规范化形式、大小写折叠、空白清理、不可见或易混淆字符。 |
| 同集合与多错误内联变体；`spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py:95-164` | 同集合重复定位到 `/tasks/1/id`；四类集合各一个重复时，精确诊断列表按 `/architecture/1/id`、`/flows/1/id`、`/ideas/1/id`、`/tasks/1/id` 排序，反转根字段插入顺序后结果不变，输入均未变。 | 不证明数组索引自然数排序、跨主题诊断排序或所有错误组合的行为。 |

这些观察共同支持一个窄结论：当前隔离原型能在所测合成案例中检出同集合与跨集合的原始字符串重复，并稳定返回本实验定义的完整诊断；它不构成对现有 Spike 03 validator 已具备该能力的追溯性描述。

### 同一输入上的命名空间策略比较

`spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py:19-92` 对五个现有夹具和两个内联变体分别运行：

- `global_namespace`：以原始 ID 为键，四类集合共享命名空间。
- `collection_namespace`：以 `(collection, id)` 为键，只检查同集合重复。

`spikes/spike-08-decomposer-validator/tests/test_compare_unit_id_global_uniqueness.py:13-154` 固定七个案例的顺序、精确诊断和输入不变性，并连续两次通过真实子进程运行比较脚本，要求七行 JSONL 逐字一致且与直接函数调用一致。已记录的观察是：

1. 两种策略对有效、`null`、空字符串案例均返回 `[]`；对同集合 Task 重复均返回同一项诊断。
2. 对跨集合无效夹具和 Unicode 精确跨集合重复，全局策略各报告一项，分集合策略均返回 `[]`。
3. 混合案例同时包含 Idea/Architecture 跨集合重复与 Task 同集合重复；全局策略报告两项，分集合策略只报告 Task 一项。

因此，实验直接支持“`(collection, id)` 不会报告跨集合同值，而共享 ID 会报告”这一行为差异；它不支持哪一种作用域更符合真实 Specry 使用方式。完整逐案结果与取舍见 `docs/research/spike-08-decomposer-validator/comparisons/unit-id-全局唯一性.md:31-77`。

### 固定规模计数

`spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py:12-72` 固定 `N = 1、10、100、1000`，每个 `N` 在四个集合各生成 `N` 条只含 `id` 的记录，因此共有 `4N` 个 unit 定义。`spikes/spike-08-decomposer-validator/tests/test_bench_unit_id_global_uniqueness.py:18-111` 断言计数、空规模边界、输入不变性，以及两次真实子进程输出逐字一致。

| N | 唯一场景：不同 ID / 诊断 | 每个 Task 复用同索引 Flow ID：不同 ID / 诊断 |
| ---: | --- | --- |
| 1 | 4 / 0 | 3 / 1 |
| 10 | 40 / 0 | 30 / 10 |
| 100 | 400 / 0 | 300 / 100 |
| 1000 | 4000 / 0 | 3000 / 1000 |

重复场景的每项诊断均分类为 `duplicate_unit_id`，首个路径均为 `/tasks/0/id`；八行均记录诊断已按路径排序且输入值未变。这支持“当前实现可在固定规模上重放与生成规则一致的计数”，不支持耗时、吞吐量、内存、复杂度、真实容量或 SLA 结论。详细记录见 `docs/research/spike-08-decomposer-validator/findings/unit-id-scale.md`。

## 有证据边界的结论

1. **旧实现缺口有仓库证据。** 当前 Spike 03 Schema 未声明 unit ID 全局唯一，手写 validator 也没有查重分支；不能把它们对重复输入的零诊断解释为全局唯一性保证。
2. **隔离原型在固定样本内可诊断重复。** 同集合、跨集合、多错误、Unicode 精确重复及固定规模案例均得到测试固定的诊断数量、分类和位置，调用前后 Python 值相等。
3. **作用域是行为分叉点。** 同一输入下，共享 ID 与 `(collection, id)` 只在跨集合同值时产生不同结果；本 Spike 没有真实使用证据来选择长期语义。
4. **结构校验与查重目前分离。** `null` 和空字符串被专项查重器跳过，所以其零诊断不能写成“有效 ID”或“有效文档”。
5. **稳定性仅限当前实验协议。** `duplicate_unit_id`、中文消息、首次路径和 `path` 字典序均有精确回归，但尚未成为跨版本或跨主题契约。

## 限制

1. 所有 Spike 08 输入都是本地合成数据；没有真实项目、真实生产者、版本化文档或实际错误分布，不能推断冲突频率、修复成本或消费者偏好。
2. 专项入口不执行完整 JSON Schema、引用目标、依赖图或跨主题校验。有效夹具的 `[]` 也不是所有契约均已执行的证明。
3. 尚未覆盖同一 ID 三次以上、更大多重复组、纯空白、大小写折叠、NFKC/NFKD、不可见字符、已确认的长度上限、重复 JSON 键、畸形 JSON 文本及解析行列映射。
4. 诊断定位只报告首次之后的定义；没有比较报告全部出现、按重复组聚合或首错返回。`path` 排序是字符串字典序，不是数组索引自然数排序，也不是跨主题全局协议。
5. `input_unchanged` 只表示调用前后 Python 值相等，不证明 JSON 序列化 round-trip、对象别名、并发共享或内存行为。
6. 规模脚本只记录确定性计数，没有测量校验耗时、吞吐量、内存、并发或更大规模；完整 unittest 的耗时也不能替代性能实验。

## 未验证假设

- 暂定四个根数组穷尽本实验的 unit 定义，且 `ideaRefs`、`architectureRefs`、`flowRefs`、`dependsOn` 等只表示引用；未来其他记录或扩展字段是否也是 unit 尚未验证。
- 暂定四类 unit 共享原始字符串命名空间，仅用于本原型；长期应采用全文档 ID、`(collection, id)` 或其他作用域仍未决定。
- 暂定非字符串和空字符串的结构诊断由其他校验职责负责；长期是否由同一入口返回 `invalid_id`、如何与重复错误聚合尚未验证。
- 暂定原始字符串精确相等，不做 Unicode 规范化、大小写折叠或空白清理；真实命名、等价和安全规则尚未验证。
- 暂定只诊断首次之后的定义，并保留首次路径、中文消息和 `path` 字典序适合隔离回归；长期机器消费、本地化、日志安全及跨版本兼容需求尚未评估。
- 暂定 `1、10、100、1000` 与“四集合各 N 条”足以作为本轮计数观察点；它们不是已批准的最小规模、最大规模、容量或性能目标。

## 未决项

1. **唯一性作用域：** 需要独立产品契约和真实引用消费者证据，决定全文档原始 ID、`(collection, id)` 或其他命名空间，不能仅凭任务名称中的“全局”作决定。
2. **ID 等价规则：** 需要决定大小写、首尾及内部空白、Unicode 规范化、不可见字符和转义规则，再扩充相应合成与真实样本。
3. **结构错误聚合：** 需要决定无效 ID 与重复 ID 的责任边界、组合顺序及是否同时报告，避免把本入口的零诊断误读为文档有效。
4. **诊断协议：** 需要决定报告哪些出现位置、诊断码与消息是否跨版本稳定、排序是否采用自然数索引，以及机器消费者所需的位置表示。
5. **消费者影响：** 尚未验证跨集合同值对引用解析、重命名、自动修复和迁移的影响；比较脚本没有执行这些消费者。
6. **真实性与规模：** 需要独立研究真实项目分布、更多重复形态和资源测量；当前固定计数不关闭性能或容量问题。

## 复现命令

以下命令均从仓库根目录执行，只读取本地文件并使用 Python 标准库，不需要网络凭据、外部模型或付费 API。

解析五份固定 JSON 夹具：

```bash
for fixture in \
  spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-valid.json \
  spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-invalid.json \
  spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-null.json \
  spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-empty.json \
  spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-unicode.json
do
  python -m json.tool "$fixture" >/dev/null || exit 1
done
```

重放七案例命名空间比较及四规模、两场景计数；两条命令分别输出七行和八行 JSONL：

```bash
python -B spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py
python -B spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py
```

运行任务指定的完整本地测试套件：

```bash
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

核验本文引用的夹具与代码文件均存在：

```bash
python -I -B - <<'PY'
from pathlib import Path

paths = (
    "spikes/spike-03-decomposer-contract/decomposer-contract.schema.json",
    "spikes/spike-03-decomposer-contract/validator.py",
    "spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-valid.json",
    "spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-invalid.json",
    "spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-null.json",
    "spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-empty.json",
    "spikes/spike-08-decomposer-validator/fixtures/unit-id-全局唯一性-boundary-unicode.json",
    "spikes/spike-08-decomposer-validator/src/unit_id_全局唯一性.py",
    "spikes/spike-08-decomposer-validator/src/compare_unit_id_global_uniqueness.py",
    "spikes/spike-08-decomposer-validator/benchmarks/bench_unit_id_全局唯一性.py",
    "spikes/spike-08-decomposer-validator/tests/test_unit_id_全局唯一性.py",
    "spikes/spike-08-decomposer-validator/tests/test_compare_unit_id_global_uniqueness.py",
    "spikes/spike-08-decomposer-validator/tests/test_bench_unit_id_global_uniqueness.py",
)
missing = [path for path in paths if not Path(path).is_file()]
if missing:
    raise SystemExit("missing: " + ", ".join(missing))
print(f"OK: {len(paths)} referenced fixture/code files exist")
PY
```

## 本次验收实际结果

2026-12-03 从仓库根目录实际执行上述验收相关命令，观察到：

- 完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v` 输出 **`Ran 91 tests in 2.894s`**、**`OK`**，无失败、错误或跳过。其中本主题的 7 项行为/边界测试、6 项策略比较测试和 3 项规模回归全部通过；比较与规模测试各自包含的真实子进程重放也通过。
- 五份固定夹具的 `python -m json.tool` 解析全部成功，核验命令输出 `OK: 5 fixture files parsed`。
- 引用文件核验输出 `OK: 13 referenced fixture/code files exist`，包括两份 Spike 03 Schema/validator 来源、五份 Spike 08 夹具、三份实现/比较/规模脚本及三份对应测试。
- `2.894s` 只是本次完整 unittest 的本地运行记录，不是 unit ID 策略的独立性能测量、目标或 SLA。所有输入均为本地合成数据，没有调用外部模型、付费 API 或公网服务。

本任务新增的研究材料仅为本文；未修改原型、测试、夹具、OpenSpec 产物或任务勾选状态。上述结果只关闭任务 3.10 的本地验收条件，不关闭本文列出的产品语义与真实性未决项。
