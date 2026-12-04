# 重复 mapping key 的拒绝与定位：证据基线

本文件属于可替换的 Spike 06 Phase-0 研究，不批准 Specry 生产 API、YAML 解析器选型或长期架构。除特别说明外，路径均相对仓库根目录，行号指向本次阅读时的文件内容。

## Evidence

### 仓库观察

本任务只进行了仓库静态阅读，没有新运行解析实验。下表不把既有重复实体 ID 的结果外推为重复 mapping key 的实测结果。

| 仓库来源路径 | 可支持的观察 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-06-yaml-hardening/proposal.md:24-26` | 本 change 引入的是探索性契约，影响范围限于研究与原型目录，不批准生产 API。 | 说明研究性质，不证明任何解析行为。 |
| `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md:18-25` | 无效输入应获得稳定、可操作的诊断，并在位置信息可用时输出相关条件与位置。 | 是本次 Spike 的目标契约，不表示现有加载器已经满足重复 key 场景。 |
| `spikes/spike-01-yaml-projector/loader.py:14-37` | 既有实验的 `Diagnostic` 含 `code/path/message/source/line/column`，`LoadResult` 含 `document/diagnostics`，并以诊断是否为空计算 `valid`。 | 可复用为实验输出形状的参照，不是已批准的稳定 Schema。 |
| `spikes/spike-01-yaml-projector/loader.py:40-78` | 既有入口读取单个 UTF-8 文件，经 `yaml.SafeLoader.get_single_node()`、`construct_document()` 和 `_index_locations()` 后再做项目校验，返回 `LoadResult`。 | 静态加载流程观察；本任务没有实测重复 key 在该流程中的构造结果。 |
| `spikes/spike-01-yaml-projector/loader.py:375-390` | 位置索引遍历时由 mapping key 生成路径，并索引 value node 的行列；相同 key 会生成相同路径，后写入的位置可覆盖先写入的位置。这里没有记录 key node 自身的首次/再次位置。 | 对控制流的静态推论，不是重复 key 输入的运行观察，也不能证明最终诊断行为。 |
| `spikes/spike-01-yaml-projector/fixtures/duplicate-id.yaml:1-8` 与 `spikes/spike-01-yaml-projector/tests/test_loader.py:82-94` | 两个不同 operation mapping 使用相同 `id` 值时，第二次定义在 `operations[1].id`、第 7 行第 9 列得到 `duplicate-id`，消息含首次定义路径。 | 这是重复实体 ID 的测试，不是同一 mapping 中重复 key 的测试。 |
| `docs/research/spike-01-yaml-projector/findings.md:141-149`、`:185-193` | 既有研究记录了重复 ID 等诊断及 12 项测试通过的历史结果。 | 历史结果只覆盖其列出的夹具；本任务未重跑，也不能据此声称重复 mapping key 已被覆盖。 |

### 输入输出契约（供后续原型验证）

以下是本 Spike 的可替换实验契约，不是对现有 `load_project()` 行为的描述。

**输入**

- 一个本地、单文档、UTF-8 YAML 字符串及调用方提供的逻辑 `source` 名称；不得访问外部模型、付费 API 或公网服务。
- 本基线只定义“同一 mapping 内两个写法完全相同的普通字符串 key”。其他 key 等价规则列入 `Unknown`。
- 输入可以不符合 Specry 项目 Schema；本主题只判断 mapping key 是否重复，避免把重复 key 与重复实体 ID 混为一谈。

**输出**

- 发现上述重复 key 时必须拒绝：`valid == false`，且不返回可供后续投影的 `document`；不得静默采用 first-wins 或 last-wins。
- 两次出现同一个 key 时，诊断集合恰好有一项。每项至少可表达 `code/path/message/source/line/column`，其中 `path` 指向重复 key 的逻辑路径，`source` 等于输入的逻辑名称。
- 主位置 `(line, column)` 使用 1 基坐标并指向第二次 key 的起始处；`message` 同时指出重复 key 及首次定义的逻辑路径和行列。
- 同一输入重复处理两次，诊断集合及其格式化文本必须完全一致。精确稳定 `code` 留给任务 1.6，本基线不提前宣称某个码已经确定。

## Unknown

**普通字符串之外的 key 等价规则尚未回答。** 仓库证据没有决定带引号与不带引号的同一字符串、Unicode 规范化形式、数字或布尔样式 key、merge key `<<`、复杂 key 是否以及如何判重；本基线的验收例不能外推到这些情况。后续需用独立合成案例验证，并将选择明确标为实验决策或产品未决项。

## Acceptance

以下是后续实现必须实际执行的可判定验收例，不是本任务已经取得的运行结果。

### 例 1：同一 mapping 的重复 key 必须拒绝并定位

输入逻辑名称为 `<synthetic>`，YAML 内容为：

```yaml
metadata:
  owner: first
  owner: second
```

逐项检查：

1. `valid` 为 `false`，没有可投影的 `document`。
2. 诊断集合长度为 1，且不是 `duplicate-id` 所代表的实体 ID 诊断。
3. 该项 `source == "<synthetic>"`，`path == "metadata.owner"`。
4. `(line, column) == (3, 3)`，即第二次 `owner` 的 key 起始位置，而不是其 value 或父 mapping 的位置。
5. `message` 包含 `owner`、`metadata.owner` 以及首次定义位置 `2:3`；不要求本任务预先固定完整消息文本或诊断码。
6. 对同一输入再运行一次，两个诊断集合相等，逐项 `str(diagnostic)` 也相等。

### 例 2：同层级不同 key 的对照输入不得误报

```yaml
metadata:
  owner: first
  reviewer: second
```

逐项检查：`valid` 为 `true`、诊断集合为空，并保留 `owner == "first"` 与 `reviewer == "second"` 两个 mapping 条目。若任一项不满足，则该验收例失败。

## 限制

- 本任务没有新增夹具、原型或测试，也没有执行上述 Acceptance；因此没有“重复 key 已被拒绝”或“位置已正确定位”的实测结论。
- 已检查的 Spike 01 测试和历史 12 项通过结果不能证明 PyYAML 对重复 mapping key 的实际构造行为，也不能证明 Spike 06 契约已经实现。
- 行列、路径与诊断排序只在本文的小型合成例上定义，不代表真实项目分布、错误恢复能力或性能结论。

## 未验证假设

- “一律拒绝并报告第二次 key，同时在消息中引用首次 key”只是后续实验要检验的候选策略，不是已批准的 Specry 产品决策。
- 沿用 Spike 01 的诊断字段与点分路径只是为了便于比较实验结果；其长期字段命名、路径语法和用户修复体验均未验证。

## 任务 1.6 实验记录（2026-12-03）

### 观察结果

- 本次可替换原型将普通字符串重复 mapping key 的实验诊断码固定为 `duplicate-mapping-key`。无效夹具对应消息的精确文本为 `duplicate mapping key 'owner' at metadata.owner; first defined at <synthetic>:2:3`。
- `Diagnostic.line/column` 仍指向第二次 key 的 1 基起始位置；`message` 中首次定义位置现在包含逻辑 `source`。完整格式化结果为 `<synthetic>:3:3: metadata.owner: duplicate-mapping-key: duplicate mapping key 'owner' at metadata.owner; first defined at <synthetic>:2:3`。
- 原型收集本次遍历发现的全部重复 key 诊断，并按 `(line, column, path, code, message)` 升序排列，主顺序因此是第二次 key 的源码位置。两个分别为 `zeta.owner`、`alpha.owner` 的合成重复 key 按 `(3, 3)`、`(6, 3)` 排列，没有按路径字母序改成 `alpha.owner` 在前。
- `spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py` 精确断言诊断码、第二次 key 行列、完整消息、两个诊断的顺序，以及同一输入两次加载的诊断和格式化文本相等。
- 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 3 tests`、`OK`。测试仅使用本地合成数据，没有调用外部模型、付费 API 或公网服务。

### 限制

- 实测范围仅是未加引号的普通字符串 key、两个有效/无效小文档和新增的双重复 key 文档；没有验证带引号 key、Unicode 规范化、非字符串 key、merge key、复杂 key 或 YAML 语法错误。
- 新增顺序案例的每个 mapping 都恰好出现两次同一 key；同一 key 出现三次及以上时的诊断数量与消息虽由当前实现决定，但本次没有独立测试覆盖。
- 排序键是当前原型的显式实验规则；本次只验证两个不同源码位置及同一输入重复执行，不构成大规模、多文档或真实项目中的排序证据。
- 上述测试数量与结果只对应 2026-12-03 的本次本地运行，不是性能结论，也不证明其他 Spike 或生产加载器行为。

### 未验证假设

- `duplicate-mapping-key`、消息措辞和排序键只是任务 1.6 的可替换实验契约，尚未经过真实用户可理解性、本地化或兼容性验证，不是已批准的 Specry 稳定 API。
- 把逻辑 `source` 同时放入首次定义位置是否足以支持实际编辑器跳转尚未验证；当前只断言文本确定且坐标可定位。
- 以第二次 key 位置作为主排序依据是否适用于未来错误恢复、多文档或其他诊断类型仍未决定，需要独立契约与证据。

## 任务 1.7 边界实验记录（2026-12-03）

### 观察结果

- **空值**：控制输入 `metadata` 下不同的 `owner`、`reviewer` key 都使用空 value，原型接受输入并将两个 value 构造为 `None`。将同一输入改为两个 `owner:` 空 value 后，原型返回 `valid == False`、`document is None` 和一项 `duplicate-mapping-key`；诊断路径为 `metadata.owner`，第二次 key 位于 `3:3`，消息中的首次定义为 `<synthetic-empty-values>:2:3`。空 value 不会掩盖重复 key。
- **Unicode 规范化等价**：合成 key `caf\u00e9`（NFC）与 `cafe\u0301`（NFD）原始字符串不相等，但测试用 `unicodedata.normalize("NFC", second_key) == first_key` 明确断言二者规范化后等价。旧实现接受该输入，新增测试在修改前于 `valid` 断言失败；原型随后仅以 NFC 结果作为 `seen` 的判重标识，修改后返回 `valid == False`、`document is None` 和一项 `duplicate-mapping-key`。
- Unicode 案例的诊断路径保留第二次 key 的原始写法 `metadata.cafe\u0301`，主位置为 `3:3`，完整消息为 `duplicate mapping key 'cafe\u0301' at metadata.cafe\u0301; first defined at <synthetic-unicode>:2:3`。NFC 没有改写诊断路径或有效文档中的原始 key。
- `spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py` 对上述空值构造、规范化等价、拒绝结果、精确诊断码、路径、二次位置及首次位置均有显式断言。
- 修改后在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 5 tests`、`OK`。全部输入均为本地合成字符串，没有调用外部模型、付费 API 或公网服务。

### 限制

- 空值实验只覆盖普通 mapping value 为空并构造为 `None` 的情况，不覆盖空字符串 value、空 key、空文档、alias 或嵌套空集合。
- Unicode 实验只覆盖一组重音字符的 NFC/NFD 等价关系，不代表所有 Unicode 字符、兼容等价、大小写折叠或区域设置规则；本次没有建立 key 长度上限或性能门槛。
- 当前普通字符串判重仍限定于既有实现接受的 key 节点范围；带引号 key、非字符串 key、merge key、复杂 key 和 YAML 语法错误不在本次新增验证范围内。
- 5 项测试通过只说明当前小型合成输入的可重复结果，不证明真实项目分布、错误恢复、编辑器显示或其他 Spike/生产加载器行为。

### 未验证假设

- 将 NFC 规范化等价视为重复 key 是任务 1.7 的可替换实验决策，不是已批准的 YAML 等价规则、Specry 生产 API 或长期架构；是否应采用 NFC、其他规范化形式或仅按原始标量值判重仍需独立产品决策。
- 诊断继续使用第二次 key 的原始 Unicode 写法是否最便于用户识别和编辑器跳转尚未验证；本次只验证文本和坐标确定。
- 空 value 重复 key 一律拒绝是否符合真实项目迁移与错误恢复需求尚未验证，不能由本合成案例外推。

## 任务 1.11 mutation corpus 实验记录（2026-12-03）

### 观察结果

- 新增 `spikes/spike-06-yaml-hardening/src/mutation_topic_01.py`，每次构建都以固定种子 `60111` 新建局部 `random.Random`，读取 `fixtures/重复-mapping-key-的拒绝与定位-valid.json`，并使用固定算子清单、稳定序列化和 LF 末尾换行生成 `fixtures/mutations/topic-01.json`。输出不包含时间戳、耗时或进程随机标识。
- 实际生成的 corpus 含 12 项：`exact-duplicate`、`empty-duplicate`、`unicode-normalized-duplicate`、`distinct-key-control` 各三项。三个拒绝类合计九项，期望均为拒绝且有一项 `duplicate-mapping-key` 诊断；`distinct-key-control` 的三项为有效对照。算子顺序由固定种子打乱，文件中的相邻项不保证属于同一类别。
- `tests/test_mutation_topic_01.py` 实际验证了同进程两次构建文本相同、生成文本与落盘文件相同、种子与算子集合正确，并逐项把 corpus 重放两次，比较有效性和精确诊断码、路径、行列及逻辑 `source`。
- 在仓库根目录实际运行 `python -m json.tool spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json`，JSON 解析成功；运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 11 tests`、`OK`。
- 用两个独立 Python 进程连续执行同一条命令 `python spikes/spike-06-yaml-hardening/src/mutation_topic_01.py`，每次执行后读取文件字节并比较。实际结果为 `identical_bytes=True`，两次内容均为 5,139 字节，SHA-256 均为 `1fc5ed761a67317c0cbcc9ee9599e7af635519c326866c91f9cc1200a4728135`；没有调用外部模型、付费 API 或公网服务。

### 复现命令

在仓库根目录执行。以下本地包装命令将同一生成命令连续运行两次，直接在内存中比较两次落盘内容，不写额外比较文件：

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import hashlib
import os
from pathlib import Path
import subprocess
import sys

command = [sys.executable, "spikes/spike-06-yaml-hardening/src/mutation_topic_01.py"]
output = Path("spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json")
environment = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
subprocess.run(command, check=True, env=environment)
first = output.read_bytes()
subprocess.run(command, check=True, env=environment)
second = output.read_bytes()
assert first == second
print(f"identical_bytes={first == second}")
print(f"sha256={hashlib.sha256(second).hexdigest()}")
PY
```

### 限制

- 该 corpus 只从一个有效基线派生 12 个小型、单文档、本地合成变体，算子仅覆盖普通 key 精确重复、空 value 重复、一组 NFC/NFD 等价 key 和不同 key 对照；不覆盖带引号 key、非字符串 key、merge key、复杂 key、alias、多文档或语法错误。
- 本次只证明当前生成器、基线夹具和本地运行时组合下的连续两次字节一致性；未验证不同 Python 版本、操作系统或未来修改后的跨版本稳定性。基线或生成规则变化时，文件内容及哈希也应重新审阅。
- 固定种子保证可重放，不保证样本代表性、算子完备性、故障发现能力或性能；12 项 corpus 不是随机模糊测试活动，也不能外推到真实项目分布。
- 单元测试验证了当前原型的期望结果和重复执行一致性，没有验证生产加载器、其他 YAML 解析器、错误恢复、诊断上限或真实编辑器定位。

### 未验证假设

- 四种算子、`spike-06-mutation-corpus/v1` 字段形状及期望诊断摘要只是任务 1.11 的可替换实验契约，不是已批准的 Specry 架构、生产 API 或长期 fixture Schema。
- 以 NFC 等价构造重复变体沿用任务 1.7 的实验选择，尚未证明这是长期 YAML key 等价规则。
- 固定种子与固定规模是否足以支持未来回归、兼容性或安全研究仍未验证；任何扩展都需要独立证据，不能把本次确定性结果解释为产品决策。

## 任务 1.12 投影/引用组合回归记录（2026-12-03）

### 仓库观察

- `spikes/spike-01-yaml-projector/projector.py:8-25` 和 `:62-85` 显示，既有可替换实验先校验文档再投影，并按 operation、data node 和 edge 的 ID 关系排序；`spikes/spike-01-yaml-projector/loader.py:284-360` 显示引用列表逐项校验，缺失 ID 使用 `missing-reference`。这些只是相邻实验的静态参照，不是 Spike 06 已批准的架构。
- 本次读取 `openspec/changes/spike-06-yaml-hardening/tasks.md` 时，同 Spike 的 alias、前向/悬空引用和投影输出顺序主题尚未提供可组合实现。因此新增 `spikes/spike-06-yaml-hardening/src/topic_01_projection_references.py` 作为任务 1.12 的窄范围组合适配器，而不是提前实现上述主题的完整契约。

### 观察结果

- 新增独立回归文件 `spikes/spike-06-yaml-hardening/tests/test_topic_01_projection_references.py`，只使用内联、本地合成 YAML。组合入口先调用本主题 `load_document()`；重复 key 诊断存在时不构造投影，无重复 key 时才检查 operation 的 `input_ids/output_ids` 是否指向已定义 data node。
- 有效案例把 operations 写在 data_nodes 之前，并故意使用非排序 ID。测试逐项断言五个排序节点和五条排序 edge 的精确输入输出关系、空诊断以及两次执行结果相等，覆盖可在同一文档后段解析的引用。
- 重复 key 案例包含 `operations[0].input_ids` 和 `operations[1].output_ids` 两处重复。测试精确断言 `projection is None`，以及两项 `duplicate-mapping-key` 按第二次 key 的源码位置 `(4,5)`、`(9,5)` 排列；路径字母序相反，因而可区分源码顺序与路径排序。完整消息中的首次定义位置分别为 `3:5`、`8:5`，两次执行结果相等。
- 缺失引用案例故意让 `data.missing-z` 先于 `data.missing-a`。测试精确断言两项 `missing-reference` 仍按引用路径 `operations[0].input_ids[0]`、`[1]` 排列，消息保留对应输入 ID，位置字段为 `None`，且不返回投影；没有用消息字母序替代引用顺序。
- 在仓库根目录实际运行 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 14 tests in 0.186s`、`OK`。14 项由新增 3 项和既有 11 项组成；该耗时仅为本次命令输出，不是性能结论。测试没有调用外部模型、付费 API 或公网服务。

### 限制

- 组合适配器只覆盖本任务所需的 operation 到 data node 引用和 data-flow 节点/边投影；不覆盖 alias 深度、operation parent、tree、slice、impact 查询、多文档、schema 校验或生产加载流程。
- 重复 key 与缺失引用分别由独立输入验证，没有在本任务中生成多缺陷边界组合；后者属于后续任务范围。缺失引用诊断尚无行列定位，测试明确固定的是当前 `None` 输出，而不是宣称定位能力已经完成。
- 有效投影只有一个固定小图，缺失引用只有一个 operation 的两个输入；结果不能外推到真实项目分布、大型图、循环依赖、性能或其他 YAML 解析器。

### 未验证假设

- “重复 key 或缺失引用出现时阻断整个投影”、引用诊断按路径排序以及当前精简投影形状均为任务 1.12 的可替换实验选择，不是已批准的 Specry 生产 API、诊断 Schema 或长期架构。
- data node 在 YAML 后段定义是否应被称为产品语义上的前向引用、是否所有引用都应支持这种顺序，仍需独立契约验证；本次只证明当前合成输入的确定性行为。
- 将 Spike 01 的排序和 `missing-reference` 行为作为窄范围参照是否适合长期兼容策略尚未验证，不能由 14 项本地测试通过推定。
