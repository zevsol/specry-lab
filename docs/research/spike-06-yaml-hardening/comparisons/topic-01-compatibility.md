# Topic 01：旧 fixture 与 NFC 规范化行为兼容性

本文件只对应可替换的 Spike 06 Phase-0 任务 1.14，不批准 Specry 生产 API、YAML key 等价语义、诊断 Schema 或长期架构。路径均相对仓库根目录。

## 比较口径与仓库观察

- **旧 fixture**：指任务 1.2、1.5 在 NFC 判重加入前建立的 `valid`、`invalid` 两份基线 JSON。这里比较的是其中已记录的 `expected` 与当前原型的实测结果，**不是重放历史旧实现**，因此不把结果描述为旧二进制或旧版本的实际输出。
- **新规范化行为**：当前 `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py:66-95` 对普通、未加引号的字符串 key 计算 `unicodedata.normalize("NFC", key)`，仅将结果用作同一 mapping 内的 `seen` 判重标识。诊断路径和消息仍使用第二次 key 的原始写法；无诊断时才构造文档。
- **补充语料**：任务 1.11 的 mutation corpus 用来逐例检查不同 key、精确重复、空值重复和 NFC/NFD 等价重复；任务 1.13 的组合 corpus 用来检查该加载行为进入投影组合后的既有期望。它们不是上述两份“旧 fixture”的历史证据。
- 本次本地环境由 `python --version` 和 `python -c 'import yaml; print(yaml.__version__)'` 实测为 Python 3.14.4、PyYAML 6.0.3。所有输入均为仓库内合成数据，命令不访问网络、外部模型或付费 API。

下文使用以下夹具键；每个比较行同时给出 case ID 和重放编号，重放输出的 `fixture` 字段也会给出完整路径。

| 夹具键 | 实际文件 |
| --- | --- |
| F-valid | `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json` |
| F-invalid | `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json` |
| F-mutation | `spikes/spike-06-yaml-hardening/fixtures/mutations/topic-01.json` |
| F-boundary | `spikes/spike-06-yaml-hardening/fixtures/topic-01-boundary-combinations.json` |

## 合成实验观察（2026-12-03）

### A. 旧 fixture 的既有期望与当前 NFC 行为

| 实际夹具 / case | 既有 `expected` | 当前 NFC 实测 | 比较结论 | 重放定位 |
| --- | --- | --- | --- | --- |
| F-valid / `valid` | 接受；保留 `metadata.owner=first` 与 `metadata.reviewer=second`；0 项诊断。 | `valid=true`，文档与期望逐值相等，0 项诊断；`nfc_only_collisions=[]`。 | 此 ASCII 不同-key 对照未观察到兼容性变化。 | R1，`case.id=valid` |
| F-invalid / `invalid` | 拒绝；`document=null`；1 项诊断，`source=<synthetic>`、路径 `metadata.owner`、位置 `3:3`，消息包含 `owner`、`metadata.owner`、`2:3`。 | 拒绝且上述字段全部匹配；实际码为 `duplicate-mapping-key`，消息还记录首次位置 `<synthetic>:2:3`；`nfc_only_collisions=[]`。 | 此 ASCII 精确重复案例未观察到既有期望回归；实际诊断包含夹具未约束的精确码和完整消息。 | R1，`case.id=invalid` |

R1 对 F-invalid 检查夹具实际约束的字段和消息片段，不把 `message_contains` 错当作完整消息相等断言。两行均为 `matches_fixture=true`、`stable_on_replay=true`。

### B. Mutation corpus 逐行兼容性检查

表中 `caf\u00e9` 表示 NFC 写法，`cafe\u0301` 表示 NFD 写法。F-mutation 的既有诊断期望只约束 `code/path/line/column`，所以“匹配”指这些字段及 `valid` 精确相等；R1 另外输出完整文档和诊断，并要求无效案例 `document=null`。

| 实际夹具 / case | mutation | 既有期望 | 当前 NFC 实测与比较 | 重放定位 |
| --- | --- | --- | --- | --- |
| F-mutation / `topic-01-00` | `unicode-normalized-duplicate` | 拒绝；`metadata.caf\u00e9`，`5:3`。 | 拒绝并精确匹配；第一次为 NFD、第二次为 NFC，检出一组 raw 不同但 NFC 相同的 key；路径保留第二次 NFC 写法。 | R1，`case.id=topic-01-00` |
| F-mutation / `topic-01-01` | `distinct-key-control` | 接受；0 项诊断。 | 接受；`owner/reviewer/approver` 三键及值保留，0 项诊断；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-01` |
| F-mutation / `topic-01-02` | `distinct-key-control` | 接受；0 项诊断。 | 接受；`owner/auditor/reviewer` 三键及值保留，0 项诊断；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-02` |
| F-mutation / `topic-01-03` | `unicode-normalized-duplicate` | 拒绝；`metadata.cafe\u0301`，`5:3`。 | 拒绝并精确匹配；第一次为 NFC、第二次为 NFD，检出一组 raw 不同但 NFC 相同的 key；路径保留第二次 NFD 写法。 | R1，`case.id=topic-01-03` |
| F-mutation / `topic-01-04` | `exact-duplicate` | 拒绝；`metadata.owner`，`3:3`。 | 拒绝并精确匹配；无 NFC-only 冲突，说明本行是原有精确重复路径而非新增等价判重。 | R1，`case.id=topic-01-04` |
| F-mutation / `topic-01-05` | `exact-duplicate` | 拒绝；`metadata.owner`，`3:3`。 | 拒绝并精确匹配；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-05` |
| F-mutation / `topic-01-06` | `empty-duplicate` | 拒绝；`metadata.owner`，`3:3`。 | 两个空 value 仍拒绝并精确匹配；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-06` |
| F-mutation / `topic-01-07` | `empty-duplicate` | 拒绝；`metadata.owner`，`3:3`。 | 两个空 value 仍拒绝并精确匹配；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-07` |
| F-mutation / `topic-01-08` | `empty-duplicate` | 拒绝；`metadata.reviewer`，`4:3`。 | 两个空 value 仍拒绝并精确匹配；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-08` |
| F-mutation / `topic-01-09` | `distinct-key-control` | 接受；0 项诊断。 | 接受；`approver/owner/reviewer` 三键及值保留，0 项诊断；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-09` |
| F-mutation / `topic-01-10` | `exact-duplicate` | 拒绝；`metadata.reviewer`，`4:3`。 | 拒绝并精确匹配；无 NFC-only 冲突，与期望一致。 | R1，`case.id=topic-01-10` |
| F-mutation / `topic-01-11` | `unicode-normalized-duplicate` | 拒绝；`metadata.caf\u00e9`，`5:3`。 | 拒绝并精确匹配；第一次为 NFD、第二次为 NFC，检出一组 raw 不同但 NFC 相同的 key；路径保留第二次 NFC 写法。 | R1，`case.id=topic-01-11` |

R1 实际输出 14 行 JSON Lines，顺序为 `valid`、`invalid`、`topic-01-00` 至 `topic-01-11`。14 行全部为 `matches_fixture=true`、`stable_on_replay=true`；只有 `topic-01-00/03/11` 的 `nfc_only_collisions` 非空。这三行直接观察了 NFC 规范化判重，但不构成“旧实现在这些输入上曾经接受”的历史实测。

### C. 投影/引用组合中的既有期望

以下分组覆盖 F-boundary 的全部 16 个 case，没有省略不适合结论的变体。每行列出的 ID 都对应同一实际 JSON 中的 `cases[].id`；R2 对每个 ID 单独输出一行并精确比较完整期望诊断。

| 实际夹具 / case ID | 当前 NFC 组合入口实测 | 与既有期望的比较 | 重放定位 |
| --- | --- | --- | --- |
| F-boundary / `duplicate-key`、`duplicate-key+missing-reference`、`duplicate-key+wrong-type`、`duplicate-key+missing-reference+wrong-type` | 均拒绝、`projection=null`；各 1 项 `duplicate-mapping-key`，路径 `operations[0].id`。 | 四项精确匹配；重复 key 先于引用或类型校验暴露。输入均为 NFC 已稳定文本，本组不测试 Unicode 等价冲突。 | R2，对应 `case` 字段 |
| F-boundary / `alias-depth`、`duplicate-key+alias-depth`、`alias-depth+missing-reference`、`duplicate-key+alias-depth+missing-reference`、`alias-depth+wrong-type`、`duplicate-key+alias-depth+wrong-type`、`alias-depth+missing-reference+wrong-type`、`duplicate-key+alias-depth+missing-reference+wrong-type` | 均拒绝、`projection=null`；各 1 项 `alias-depth-exceeded`，空路径。 | 八项精确匹配；alias 阶段短路使重复 key 等后续缺陷不出现于结果，不能解释为后续缺陷不存在。 | R2，对应 `case` 字段 |
| F-boundary / `missing-reference` | 拒绝、`projection=null`；1 项 `missing-reference`，路径 `operations[0].input_ids[0]`。 | 精确匹配；本行无重复 key，NFC 判重没有产生额外诊断。 | R2，`case=missing-reference` |
| F-boundary / `wrong-type`、`missing-reference+wrong-type` | 均拒绝、`projection=null`；各 1 项 `invalid-type`，路径 `operations[0].output_ids`。 | 两项精确匹配；类型阶段先于引用阶段，组合 case 中的悬空引用未出现在结果中。 | R2，对应 `case` 字段 |
| F-boundary / `diagnostic-overflow` | 拒绝、`projection=null`；返回 8 项 `missing-reference`，路径索引 `[0]` 至 `[7]`。 | 精确匹配既有截断结果；无额外“已截断”诊断，本行只验证返回序列及上限。 | R2，`case=diagnostic-overflow` |

R2 实际输出 16 行 JSON Lines，全部为 `matches_fixture=true`、`stable_on_replay=true`、`yaml_is_nfc=true`。`stable_on_replay` 只表示同一进程内连续两次结果相等。

## 本地重放命令

### R1：旧基线与 mutation corpus

在仓库根目录运行。脚本直接读取 F-valid、F-invalid 和 F-mutation，不重建或修改夹具；每项执行两次，断言既有期望匹配且结果稳定，然后输出一行包含实际 fixture、case、期望、观察、NFC-only 冲突和布尔检查结果的 JSON。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
import unicodedata
from pathlib import Path

import yaml
from yaml.nodes import MappingNode, SequenceNode

root = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(root / "src"))
load_document = importlib.import_module(
    "重复_mapping_key_的拒绝与定位"
).load_document


def diagnostic_dict(item):
    return {
        "code": item.code,
        "path": item.path,
        "message": item.message,
        "source": item.source,
        "line": item.line,
        "column": item.column,
    }


def diagnostic_summary(item):
    return {
        "code": item.code,
        "path": item.path,
        "line": item.line,
        "column": item.column,
    }


def nfc_only_collisions(yaml_text):
    loader = yaml.SafeLoader(yaml_text)
    try:
        node = loader.get_single_node()
    finally:
        loader.dispose()
    collisions = []

    def visit(current):
        if isinstance(current, MappingNode):
            keys = [
                key.value
                for key, _ in current.value
                if key.tag == "tag:yaml.org,2002:str" and key.style is None
            ]
            for index, first in enumerate(keys):
                for second in keys[index + 1:]:
                    if (
                        first != second
                        and unicodedata.normalize("NFC", first)
                        == unicodedata.normalize("NFC", second)
                    ):
                        collisions.append([first, second])
            for _, value in current.value:
                visit(value)
        elif isinstance(current, SequenceNode):
            for value in current.value:
                visit(value)

    visit(node)
    return collisions


def emit(fixture_name, case, expected, first, second, matches):
    observation = {
        "replay": "R1",
        "fixture": str(fixture_name),
        "case": case,
        "expected": expected,
        "observed": {
            "valid": first.valid,
            "document": first.document,
            "diagnostics": [diagnostic_dict(item) for item in first.diagnostics],
        },
        "nfc_only_collisions": nfc_only_collisions(case["yaml"]),
        "matches_fixture": matches,
        "stable_on_replay": first == second,
    }
    print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
    assert matches and first == second


for label in ("valid", "invalid"):
    path = root / "fixtures" / f"重复-mapping-key-的拒绝与定位-{label}.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    first = load_document(fixture["yaml"], fixture["source"])
    second = load_document(fixture["yaml"], fixture["source"])
    expected = fixture["expected"]
    if label == "valid":
        matches = (
            first.valid == expected["valid"]
            and first.document == expected["document"]
            and not first.diagnostics
        )
    else:
        expected_diagnostic = expected["diagnostics"][0]
        actual = [diagnostic_dict(item) for item in first.diagnostics]
        matches = (
            first.valid == expected["valid"]
            and first.document == expected["document"]
            and len(actual) == 1
            and all(
                actual[0][field] == expected_diagnostic[field]
                for field in ("source", "path", "line", "column")
            )
            and all(
                fragment in actual[0]["message"]
                for fragment in expected_diagnostic["message_contains"]
            )
        )
    emit(path, {"id": label, **fixture}, expected, first, second, matches)

path = root / "fixtures" / "mutations" / "topic-01.json"
corpus = json.loads(path.read_text(encoding="utf-8"))
for case in corpus["mutations"]:
    first = load_document(case["yaml"], case["source"])
    second = load_document(case["yaml"], case["source"])
    actual = [diagnostic_summary(item) for item in first.diagnostics]
    matches = (
        first.valid == case["expected"]["valid"]
        and actual == case["expected"]["diagnostics"]
        and (first.document is not None if first.valid else first.document is None)
    )
    emit(path, case, case["expected"], first, second, matches)
PY
```

### R2：全部边界组合

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
import sys
import unicodedata
from pathlib import Path

root = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(root / "src"))
from topic_01_projection_references import load_and_project

path = root / "fixtures" / "topic-01-boundary-combinations.json"
corpus = json.loads(path.read_text(encoding="utf-8"))
for case in corpus["cases"]:
    first = load_and_project(case["yaml"], case["source"])
    second = load_and_project(case["yaml"], case["source"])
    actual = [
        {
            "code": item.code,
            "path": item.path,
            "message": item.message,
            "source": item.source,
            "line": item.line,
            "column": item.column,
        }
        for item in first.diagnostics
    ]
    matches = (
        first.valid == case["expected"]["valid"]
        and first.projection is None
        and actual == case["expected"]["diagnostics"]
    )
    observation = {
        "replay": "R2",
        "fixture": str(path),
        "case": case["id"],
        "defects": case["defects"],
        "observed": {
            "valid": first.valid,
            "projection": first.projection,
            "codes": [item.code for item in first.diagnostics],
            "paths": [item.path for item in first.diagnostics],
            "diagnostic_count": len(first.diagnostics),
        },
        "yaml_is_nfc": unicodedata.normalize("NFC", case["yaml"]) == case["yaml"],
        "matches_fixture": matches,
        "stable_on_replay": first == second,
    }
    print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
    assert matches and first == second
PY
```

### R3：完整 Spike 回归

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

2026-12-03 本次实际结果为 `Ran 17 tests in 0.204s`、`OK`。耗时仅是本次环境输出，不是性能指标；R3 通过也不替代 R1/R2 对每个实际 fixture 的独立重放证据。

## 探索性比较结论

仅在这两份旧基线、12 个 mutation 和 16 个组合变体及上述本地版本内，当前 NFC 原型没有产生与已记录 fixture 期望不符的结果。两份旧 fixture 都是 ASCII 普通 key，因此它们只能支持“既有窄基线仍通过”，不能证明真实旧项目不受 NFC 等价判重影响。三个 Unicode mutation 直接显示：raw 写法不同但 NFC 相同的 key 会被拒绝，诊断保留第二次 key 的原始写法；这是新增规范化行为的合成证据，不是历史旧实现的迁移统计或生产兼容性保证。

## 限制

- 本任务没有从历史提交恢复并执行旧实现，也没有维护旧/新双实现逐行差分；比较对象是旧 fixture 的显式期望和当前代码。任何“旧实现会接受/拒绝 Unicode 案例”的说法都超出本次实测。
- 两份旧基线只含 ASCII、普通、未加引号的字符串 key；Unicode 证据只含一组 `caf\u00e9` / `cafe\u0301` 的两种顺序及重复变体。未覆盖 NFKC、兼容等价、大小写折叠、其他 Unicode 字符或 key 长度边界。
- 未覆盖带引号 key、非字符串 key、merge key、复杂 key、多文档、YAML 语法错误，也未验证接受的 Unicode 文档是否应在输出中保留原始 key，因为当前 Unicode 变体均在构造文档前被拒绝。
- F-boundary 的全部 YAML 本身已是 NFC，故 R2 只检查现有组合期望未回归，不构成 Unicode 与 alias、类型、引用或诊断截断交互的直接证据。
- 重放稳定性是当前进程内重复执行；没有验证跨进程哈希随机化、跨操作系统、Python/PyYAML 多版本、长期序列化兼容、性能或内存。
- 全部为小型合成语料，不能外推真实项目中的 NFC/NFD 出现率、迁移数量、数据损失容忍度或用户修复体验。

## 未验证假设

- 把 fixture 的 `expected` 当作兼容性基线只是本 Spike 的实验方法，不是已批准的长期 fixture Schema 或生产兼容政策。
- NFC 等价是否应成为长期 YAML mapping key 判重规则仍未决定；本比较不选择 Specry 产品语义，也不排除未来采用其他等价规则或迁移模式。
- 诊断保留第二次 key 的原始 Unicode 写法是否满足真实显示、复制、搜索和编辑器跳转需求尚未验证。
- 当前合成 fixture 是否足以代表未来生产输入、是否需要保留 raw-key 兼容模式、以及严格拒绝是否符合迁移需求，都需要独立产品决策和额外证据。
