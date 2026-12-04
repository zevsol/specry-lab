# 重复 mapping key：拒绝并定位与 last-wins 对比

本文件是可替换的 Spike 06 Phase-0 研究，仅对应任务 1.8；不批准 Specry 生产 API、YAML 解析器选型或长期架构。路径均相对仓库根目录。

## 方法与固定输入

比较两种处理策略：

- **`reject_and_locate`**：调用现有可替换原型 `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py:33-55`。它先检测重复 key；有诊断时拒绝整个文档，无诊断时才构造文档。普通未加引号的字符串 key 使用 NFC 结果判重，诊断定位第二次 key 并在消息中记录首次位置。
- **`last_wins`**：对同一 YAML 字符串直接调用本地 PyYAML `yaml.safe_load()`，不增加重复 key 检测或诊断。这里的名称只描述本次环境中同名 key 的后值覆盖观察，不是跨解析器或跨版本保证。

下文重放命令中的 `cases` 是唯一输入清单；同一循环把每项相同的 `yaml` 和 `source` 交给两种策略。表中 YAML 使用 Python 字符串转义展示，`\n` 是换行，`\uXXXX` 是 Unicode 码位转义。

## 观察结果与取舍

本次实际环境为 Python 3.14.4、PyYAML 6.0.3。下表记录实际运行结果；“取舍”是基于这些结果的探索性分析，不是产品决策。

| 输入（ID、`source`、固定 YAML） | `reject_and_locate` 观察 | `last_wins` 观察 | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `distinct-keys`；`<compare-distinct>`；`metadata:\n  owner: first\n  reviewer: second\n` | 接受；文档同时保留 `owner=first`、`reviewer=second`；0 项诊断。 | 接受；得到相同文档；0 项重复 key 诊断。 | 对照例中两者结果一致；严格检测没有误报这两个不同 key，但也没有因此展现出诊断优势。 | 仅两个普通字符串 key，不证明其他不同 key 或完整项目 Schema 都无误报。 |
| `exact-duplicate`；`<compare-exact>`；`metadata:\n  owner: first\n  owner: second\n` | 拒绝；`document=null`；1 项 `duplicate-mapping-key`，路径 `metadata.owner`，第二次 key 为 `3:3`，消息记录首次位置 `<compare-exact>:2:3`。 | 接受；文档只有 `owner=second`；`first` 不再出现在结果中；0 项重复 key 诊断。 | 严格策略暴露覆盖并保留定位信息，但整个文档不可投影；last-wins 留下可构造文档，却让首次值和重复事实静默消失。 | 仅同一 mapping 中两次普通字符串 key；未验证三次以上、错误恢复或部分投影。 |
| `two-duplicate-groups`；`<compare-two-groups>`；`zeta:\n  owner: first\n  owner: second\nalpha:\n  owner: third\n  owner: fourth\n` | 拒绝；`document=null`；2 项诊断按源码顺序为 `zeta.owner` 的 `3:3`、`alpha.owner` 的 `6:3`，首次位置分别为 `2:3`、`5:3`。 | 接受；`zeta.owner=second`、`alpha.owner=fourth`；两个首次值均消失；0 项重复 key 诊断。 | 严格策略一次暴露两处问题，便于批量修复，但不提供部分文档；last-wins 得到两个 mapping 的后值，却无法从输出还原两处重复。 | 仅两个独立 mapping、每个 key 出现两次；不证明复杂嵌套、诊断上限、排序规模或性能。 |
| `empty-values`；`<compare-empty>`；`metadata:\n  owner:\n  owner:\n` | 拒绝；`document=null`；1 项 `duplicate-mapping-key`，路径 `metadata.owner`，第二次 key 为 `3:3`，首次位置为 `2:3`。 | 接受；文档只有 `owner=null`；0 项重复 key 诊断。 | 严格策略不因空 value 而漏掉重复结构；last-wins 虽保留一个空值条目，但输出无法表达曾出现两次。 | 两个 value 都为空，因此结果值本身看不出覆盖差别；未覆盖空值与非空值混合、空 key、空文档或 alias。 |
| `unicode-nfc-nfd`；`<compare-unicode>`；`metadata:\n  caf\u00e9: first\n  cafe\u0301: second\n` | 拒绝；把 NFC/NFD 两个原始写法视为等价；1 项诊断，路径保留第二次原始 key `cafe\u0301`，位置 `3:3`，首次位置 `2:3`。 | 接受；文档保留原始不同的 `caf\u00e9=first` 与 `cafe\u0301=second` 两个条目；0 项重复 key 诊断。 | 两种策略的 key 等价语义不同：严格策略以 NFC 判重并拒绝，last-wins 在本例保留两个原始字符串 key；选择会改变条目数和错误可见性。 | 只验证一组重音字符的 NFC/NFD；不覆盖兼容等价、大小写折叠、全部 Unicode 或下游规范化冲突。 |

**观察汇总**：四个被 `reject_and_locate` 拒绝的输入全部被 `last_wins` 接受。其中 `exact-duplicate`、`two-duplicate-groups`、`empty-values` 发生同名 key 的后值覆盖；`unicode-nfc-nfd` 因两个原始字符串不同而保留两个条目。`last_wins` 输出中的空诊断列表表示本比较没有附加检测，且 `safe_load()` 只返回构造文档，不表示 PyYAML 已识别后选择忽略这些重复。

**探索性结论**：仅在这五组固定输入和上述本地版本内，若研究目标是让重复结构及其首次、再次位置可见，`reject_and_locate` 提供了 `last_wins` 未提供的信息；若目标只是尽量得到构造文档，last-wins 在四个重复案例中仍返回文档，但伴随上述信息丢失。该比较不选择生产策略，也不构成已批准的 Specry 架构。

## 本地重放

在仓库根目录运行以下命令。它只读取本地原型并处理内联合成字符串，不访问外部模型、付费 API、公网服务或凭据。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path("spikes/spike-06-yaml-hardening/src")))
load_document = importlib.import_module(
    "重复_mapping_key_的拒绝与定位"
).load_document

cases = [
    {
        "id": "distinct-keys",
        "source": "<compare-distinct>",
        "yaml": "metadata:\n  owner: first\n  reviewer: second\n",
    },
    {
        "id": "exact-duplicate",
        "source": "<compare-exact>",
        "yaml": "metadata:\n  owner: first\n  owner: second\n",
    },
    {
        "id": "two-duplicate-groups",
        "source": "<compare-two-groups>",
        "yaml": (
            "zeta:\n  owner: first\n  owner: second\n"
            "alpha:\n  owner: third\n  owner: fourth\n"
        ),
    },
    {
        "id": "empty-values",
        "source": "<compare-empty>",
        "yaml": "metadata:\n  owner:\n  owner:\n",
    },
    {
        "id": "unicode-nfc-nfd",
        "source": "<compare-unicode>",
        "yaml": "metadata:\n  caf\u00e9: first\n  cafe\u0301: second\n",
    },
]

for case in cases:
    strict_result = load_document(case["yaml"], case["source"])
    observation = {
        "case": case["id"],
        "reject_and_locate": {
            "outcome": "accept" if strict_result.valid else "reject",
            "document": strict_result.document,
            "diagnostics": [
                {
                    "code": item.code,
                    "path": item.path,
                    "source": item.source,
                    "line": item.line,
                    "column": item.column,
                    "message": item.message,
                }
                for item in strict_result.diagnostics
            ],
        },
        "last_wins": {
            "outcome": "accept",
            "document": yaml.safe_load(case["yaml"]),
            "duplicate_diagnostics": [],
        },
    }
    print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
PY
```

2026-12-03 本次实际运行成功，输出恰好 5 行 JSON Lines，`case` 顺序为 `distinct-keys`、`exact-duplicate`、`two-duplicate-groups`、`empty-values`、`unicode-nfc-nfd`；每行的文档、诊断码、路径和坐标即上表观察的原始输出。

同时运行现有回归测试：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本次实际结果为 `Ran 5 tests`、`OK`。该套件只回归现有 `reject_and_locate` 原型；`last_wins` 的观察来自上一条直接重放命令，不把 5 项测试通过误记为 last-wins 的独立测试覆盖。

## 结论限制

- 样本只有五个小型、单文档、本地合成 YAML，不代表真实项目分布、迁移数量、性能、内存或错误恢复需求。
- 输入仅覆盖普通未加引号的字符串 key；未验证带引号 key、非字符串 key、merge key、复杂 key、alias、多文档或 YAML 语法错误。
- `last_wins` 仅是 Python 3.14.4 与 PyYAML 6.0.3 的本次运行观察，未验证其他 PyYAML 版本、其他 YAML 解析器或规范层面的覆盖保证。
- `reject_and_locate` 在任一重复 key 出现时返回 `document=null`，本实验没有验证部分文档、修复后继续、诊断上限或与其他校验错误的组合。
- 本比较只研究重复 mapping key，不验证完整 Specry 项目 Schema，也不证明现有生产加载器行为。

## 未验证假设

- 重复 key 应一律拒绝、允许后值覆盖，还是提供迁移/恢复模式，仍是独立产品决策；本实验不替该决策作批准。
- 将 NFC 等价作为判重规则只是当前原型的可替换实验选择，长期 YAML 等价语义及兼容性尚未验证。
- 当前诊断码、点分路径、消息措辞和 1 基坐标虽在本例可重放，但真实用户可理解性、编辑器跳转、本地化和长期稳定性均未验证。
- “构造出文档”不等于数据正确或适合下游投影；last-wins 的迁移兼容性、数据损失容忍度和安全风险需要另行研究。
