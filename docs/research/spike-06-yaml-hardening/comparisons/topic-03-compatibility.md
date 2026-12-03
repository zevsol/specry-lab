# Topic 03：旧 fixture 与当前规范化行为兼容性

本文件只对应可替换的 Spike 06 Phase-0 任务 3.14，不批准 Specry 生产 API、YAML 多文档语义、诊断 Schema、资源预算或长期架构。路径均相对仓库根目录。

## 比较口径与仓库观察

- **旧 fixture**：指任务 3.2、3.5 建立的 `valid`、`invalid` 基线，以及任务 3.7 加入的两个边界案例。这里比较的是夹具中已记录的 `expected` 与当前原型的实测结果，**不是恢复并重放历史旧实现**，因此不把任何结果描述为旧二进制或旧版本的实际输出。
- **新规范化行为**：本文将该任务措辞限定为三层当前可重放行为。第一层由 R1 把 `LoadResult` 统一表示为 `valid/document/diagnostics`，诊断固定展开为 `code/path/message/source/line/column`；这只是比较器的序列化口径。第二层是 `spikes/spike-06-yaml-hardening/src/多文档分隔符语义.py:46-85` 通过 YAML 事件识别文档起点，为额外文档生成统一诊断，并在 `:70-78` 按 `(line, column, path, code, message)` 排序。第三层是 `spikes/spike-06-yaml-hardening/src/topic_03_boundary_combinations.py:32-58` 将多文档、alias、重复 key、类型和引用阶段的诊断转换为同一 `ComposedDiagnostic`；`:210-236` 按 `(path, code, message, line, column)` 排序并最多返回 8 项，`None` 坐标以 `-1` 参与排序。
- 当前多文档原型没有对 YAML 文本、mapping key、Unicode 来源或 scalar 做 NFC、NFD、NFKC 等字符规范化。R1 的“规范化”是结果表示，R2 的“规范化”是跨阶段诊断表示；本文不把 Unicode 边界案例误称为 Unicode 规范化实验。
- **补充语料**：任务 3.11 的 mutation corpus 用来逐项检查从有效基线派生的分隔符变体；任务 3.13 的组合 corpus 用来检查统一诊断进入投影组合后的既有期望。它们不是上述旧 fixture 的历史输出证据。
- 本次本地环境由 `python -c 'import platform, yaml; print("Python " + platform.python_version()); print("PyYAML " + yaml.__version__)'` 实测为 Python 3.14.4、PyYAML 6.0.3。所有输入均为仓库内合成数据，命令不访问网络、外部模型或付费 API。

下文使用以下夹具键。每个比较行都给出夹具键、实际 case ID 和重放编号；R1/R2 输出的 `fixture` 与 `case` 字段也会给出完整路径和同一 ID。

| 夹具键 | 实际文件 |
| --- | --- |
| F-valid | `spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-valid.json` |
| F-invalid | `spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-invalid.json` |
| F-boundary | `spikes/spike-06-yaml-hardening/fixtures/多文档分隔符语义-boundaries.json` |
| F-mutation | `spikes/spike-06-yaml-hardening/fixtures/mutations/topic-03.json` |
| F-composed | `spikes/spike-06-yaml-hardening/fixtures/topic-03-boundary-combinations.json` |

## 合成实验观察（2026-12-03）

### A. 旧 fixture 的既有期望与当前规范化结果

| 实际夹具 / case | 旧 fixture 的 `expected` | 当前规范化实测 | 比较结论 | 重放定位 |
| --- | --- | --- | --- | --- |
| F-valid / `valid` | 接受；返回单个 mapping；保留 `metadata.owner="specry"` 与 `metadata.template="---\n...\n"`；0 项诊断。 | `valid=true`，完整文档逐值相等，块标量中的 `---`、`...` 均保留，0 项诊断。 | 显式起始标记和块标量分隔符文本未观察到既有期望回归。 | R1，`case=valid` |
| F-invalid / `invalid` | 拒绝；`document=null`；1 项诊断，`source=<synthetic-multiple>`、路径 `documents[1]`、位置 `3:1`，消息包含 `additional document`、`single document`。 | 拒绝且上述已记录字段全部匹配；规范化结果另含精确码 `multiple-documents` 和完整消息 `additional document is not allowed; expected a single document`。 | 未观察到既有期望回归；新增可见的精确码和完整消息是当前实测，不是旧夹具原先约束的字段。 | R1，`case=invalid` |
| F-boundary / `empty-stream` | 接受零字符输入；`document=null`；0 项诊断。 | `valid=true`、`document=null`、`diagnostics=[]`，与期望逐值相等。 | 当前空流结果未观察到变化；`document=null` 必须与 `valid=true` 一起解读，不能与拒绝混同。 | R1，`case=empty-stream` |
| F-boundary / `unicode-second-document` | 拒绝；`document=null`；1 项 `multiple-documents`，`source=<合成-多文档>`、路径 `documents[1]`、位置 `3:1`，并固定完整消息。 | 完整诊断与期望精确匹配，Unicode 逻辑来源保持不变；没有构造部分文档。 | 当前 Unicode 内容与 ASCII 真实分隔符的窄案例未观察到回归；本行不验证 Unicode 规范化或 Unicode mapping 的接受。 | R1，`case=unicode-second-document` |

R1 对旧 fixture 使用 `match_mode=recorded-fields`：精确比较 `valid/document`，逐项比较夹具实际记录的诊断字段，并把 `message_contains` 作为片段约束而不是完整消息相等断言。四行均为 `matches_fixture=true`、`stable_on_replay=true`。

### B. 从旧有效基线派生的 mutation 逐项检查

F-mutation 顶层的 `base_fixture` 明确指向 F-valid，固定种子为 `60311`。下表覆盖全部 12 个 `mutations[]`，没有省略重复结果的 case。这里的“既有期望”是 mutation 文件当前记录的精确规范化结果，不是历史旧实现输出；R1 对这些行使用 `match_mode=exact-normalized-result`，完整比较 `valid/document/diagnostics`。

| 实际夹具 / case | mutation | 既有期望 | 当前规范化实测与比较 | 重放定位 |
| --- | --- | --- | --- | --- |
| F-mutation / `topic-03-00` | `implicit-start-control` | 接受；保留基线 mapping 和 `metadata.template="---\n...\n"`；0 项诊断。 | 完整结果与期望精确相等；移除开头显式 `---` 没有改变文档内容。 | R1，`case=topic-03-00` |
| F-mutation / `topic-03-01` | `multiple-additional-documents` | 拒绝；`document=null`；依次为 `documents[1]` `7:1`、`documents[2]` `10:1` 两项 `multiple-documents`。 | 完整结果与期望精确相等；两项诊断保持源码顺序。 | R1，`case=topic-03-01` |
| F-mutation / `topic-03-02` | `implicit-start-control` | 接受基线完整文档；0 项诊断。 | 完整结果与期望精确相等；隐式起始没有引入额外文档。 | R1，`case=topic-03-02` |
| F-mutation / `topic-03-03` | `implicit-start-control` | 接受基线完整文档；0 项诊断。 | 完整结果与期望精确相等；这是独立 ID 的重复条件，不合并省略。 | R1，`case=topic-03-03` |
| F-mutation / `topic-03-04` | `block-scalar-marker-control` | 接受；块标量追加一个缩进 `...`，期望文本为 `---\n...\n...\n`；0 项诊断。 | 完整文档与期望精确相等；新增块标量内容没有产生额外文档诊断。 | R1，`case=topic-03-04` |
| F-mutation / `topic-03-05` | `multiple-additional-documents` | 拒绝；`document=null`；依次为 `documents[1]` `7:1`、`documents[2]` `10:1` 两项诊断。 | 完整结果与期望精确相等；只有这两个额外文档诊断。 | R1，`case=topic-03-05` |
| F-mutation / `topic-03-06` | `additional-document` | 拒绝；`document=null`；1 项 `multiple-documents`，路径 `documents[1]`，位置 `7:1`。 | 完整结果与期望精确相等；没有保留第一个文档。 | R1，`case=topic-03-06` |
| F-mutation / `topic-03-07` | `block-scalar-marker-control` | 接受；块标量追加一个缩进 `---`，期望文本为 `---\n...\n---\n`；0 项诊断。 | 完整文档与期望精确相等；新增缩进 `---` 仍作为标量内容保留。 | R1，`case=topic-03-07` |
| F-mutation / `topic-03-08` | `additional-document` | 拒绝；`document=null`；1 项 `documents[1]` `7:1` 诊断。 | 完整结果与期望精确相等；追加的非空 mapping 被识别为额外文档。 | R1，`case=topic-03-08` |
| F-mutation / `topic-03-09` | `block-scalar-marker-control` | 接受；块标量文本为 `---\n...\n---\n`；0 项诊断。 | 完整文档与期望精确相等；与 `topic-03-07` 是独立 ID 的相同条件。 | R1，`case=topic-03-09` |
| F-mutation / `topic-03-10` | `multiple-additional-documents` | 拒绝；`document=null`；依次为 `documents[1]` `7:1`、`documents[2]` `10:1` 两项诊断。 | 完整结果与期望精确相等；追加文档中的不同 owner 值没有改变路径或位置。 | R1，`case=topic-03-10` |
| F-mutation / `topic-03-11` | `additional-document` | 拒绝；`document=null`；1 项 `documents[1]` `7:1` 诊断。 | 完整结果与期望精确相等；没有合并文档或采用 first-wins/last-wins。 | R1，`case=topic-03-11` |

R1 实际输出 16 行 JSON Lines，顺序为 `valid`、`invalid`、两个边界 case、`topic-03-00` 至 `topic-03-11`。16 行全部为 `matches_fixture=true`、`stable_on_replay=true`；其中 8 行接受、8 行拒绝，12 个 mutation 中 6 个接受、6 个拒绝。所有拒绝行的 `document` 均为 `null`。

### C. 组合入口中的诊断规范化与既有期望

以下分组覆盖 F-composed 的全部 16 个 case。每行列出的 ID 都对应同一实际 JSON 中的 `cases[].id`；R2 对每个 ID 单独输出一行，精确比较 `valid`、完整期望诊断，并额外要求 `projection=null`。

| 实际夹具 / case ID | 既有期望 | 当前组合规范化实测 | 比较结论与边界 | 重放定位 |
| --- | --- | --- | --- | --- |
| F-composed / `alias-depth`、`duplicate-key+alias-depth`、`alias-depth+missing-reference`、`duplicate-key+alias-depth+missing-reference`、`alias-depth+wrong-type`、`duplicate-key+alias-depth+wrong-type`、`alias-depth+missing-reference+wrong-type`、`duplicate-key+alias-depth+missing-reference+wrong-type` | 八项均拒绝；各 1 项 `alias-depth-exceeded`，路径 `aliases.use`，位置 `7:8`，消息 `alias depth 3 exceeds limit 2`。 | 八项完整诊断精确匹配，`projection=null`；统一字段保留 1 基坐标。 | alias 阶段先于其他检查短路；组合中存在其他注入缺陷不代表它们都会出现在结果中。 | R2，对应 `case` 字段 |
| F-composed / `duplicate-key`、`duplicate-key+missing-reference`、`duplicate-key+wrong-type`、`duplicate-key+missing-reference+wrong-type` | 四项均拒绝；各 1 项 `duplicate-mapping-key`，路径 `operations[0].id`，位置 `5:5`，消息记录首次定义位置 `4:5`。 | 四项完整诊断精确匹配，`projection=null`；各自消息中的逻辑 `source` 与 case 一致。 | 没有 alias 深度缺陷时，重复 key 先于类型或引用诊断暴露。 | R2，对应 `case` 字段 |
| F-composed / `missing-reference` | 拒绝；1 项 `missing-reference`，路径 `operations[0].input_ids[0]`，行列均为 `null`。 | 完整诊断精确匹配，`projection=null`；规范化没有虚构缺失坐标。 | 只覆盖合成数据节点 ID 悬空，不是未定义 YAML alias。 | R2，`case=missing-reference` |
| F-composed / `wrong-type`、`missing-reference+wrong-type` | 两项均拒绝；各 1 项 `invalid-type`，路径 `operations[0].output_ids`，行列均为 `null`。 | 两项完整诊断精确匹配，`projection=null`；组合 case 中的悬空引用未出现在结果中。 | 类型阶段先于引用阶段；本行不支持“一次返回全部缺陷”的结论。 | R2，对应 `case` 字段 |
| F-composed / `diagnostic-overflow` | 拒绝；返回 8 项 `missing-reference`，路径索引 `[0]` 至 `[7]`，消息分别含 `data.missing_0` 至 `data.missing_7`。 | 八项完整诊断精确匹配，`projection=null`；第 9 个注入引用没有返回，也没有额外截断摘要诊断。 | 直接观察统一诊断上限 8；该上限不证明扫描或校验工作量有同等上限。 | R2，`case=diagnostic-overflow` |

R2 实际输出 16 行 JSON Lines，全部为 `matches_fixture=true`、`stable_on_replay=true`。`stable_on_replay` 只表示同一进程内连续两次结果及规范化表示相等。F-composed 的 16 个无效变体均为单文档，因此本组只验证多文档加载阶段没有引入额外诊断，不覆盖额外文档与其他四类缺陷的混合优先级。

## 本地重放命令

### R1：旧基线、边界与全部 mutation

在仓库根目录运行。脚本直接读取 F-valid、F-invalid、F-boundary 和 F-mutation，不重建或修改夹具；每项执行两次，断言相应期望匹配且结果稳定，然后输出包含实际 fixture、case、规范化观察及布尔检查结果的 JSON。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
from pathlib import Path

root = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(root / "src"))
load_document = importlib.import_module("多文档分隔符语义").load_document


def diagnostic_dict(item):
    return {
        "code": item.code,
        "path": item.path,
        "message": item.message,
        "source": item.source,
        "line": item.line,
        "column": item.column,
    }


def normalized(result):
    return {
        "valid": result.valid,
        "document": result.document,
        "diagnostics": [diagnostic_dict(item) for item in result.diagnostics],
    }


def legacy_matches(expected, observed):
    if (
        observed["valid"] != expected["valid"]
        or observed["document"] != expected["document"]
        or len(observed["diagnostics"]) != len(expected["diagnostics"])
    ):
        return False
    for wanted, actual in zip(expected["diagnostics"], observed["diagnostics"]):
        for field in ("code", "source", "path", "line", "column", "message"):
            if field in wanted and actual[field] != wanted[field]:
                return False
        if any(
            fragment not in actual["message"]
            for fragment in wanted.get("message_contains", [])
        ):
            return False
    return True


def emit(path, case_id, expected, first, second, *, exact):
    observed = normalized(first)
    matches = observed == expected if exact else legacy_matches(expected, observed)
    stable = first == second and observed == normalized(second)
    print(json.dumps({
        "replay": "R1",
        "fixture": str(path),
        "case": case_id,
        "match_mode": "exact-normalized-result" if exact else "recorded-fields",
        "observed": observed,
        "matches_fixture": matches,
        "stable_on_replay": stable,
    }, ensure_ascii=False, sort_keys=True))
    assert matches and stable


for label in ("valid", "invalid"):
    path = root / "fixtures" / f"多文档分隔符语义-{label}.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    first = load_document(fixture["yaml"], fixture["source"])
    second = load_document(fixture["yaml"], fixture["source"])
    emit(path, label, fixture["expected"], first, second, exact=False)

path = root / "fixtures" / "多文档分隔符语义-boundaries.json"
boundaries = json.loads(path.read_text(encoding="utf-8"))
for case_id, fixture in boundaries["cases"].items():
    first = load_document(fixture["yaml"], fixture["source"])
    second = load_document(fixture["yaml"], fixture["source"])
    emit(path, case_id, fixture["expected"], first, second, exact=False)

path = root / "fixtures" / "mutations" / "topic-03.json"
corpus = json.loads(path.read_text(encoding="utf-8"))
for case in corpus["mutations"]:
    first = load_document(case["yaml"], case["source"])
    second = load_document(case["yaml"], case["source"])
    emit(path, case["id"], case["expected"], first, second, exact=True)
PY
```

### R2：全部边界组合的统一诊断

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
import sys
from pathlib import Path

root = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(root / "src"))
from topic_03_boundary_combinations import load_and_project


def normalized(result):
    return {
        "valid": result.valid,
        "projection": result.projection,
        "diagnostics": [
            {
                "code": item.code,
                "path": item.path,
                "message": item.message,
                "source": item.source,
                "line": item.line,
                "column": item.column,
            }
            for item in result.diagnostics
        ],
    }


path = root / "fixtures" / "topic-03-boundary-combinations.json"
corpus = json.loads(path.read_text(encoding="utf-8"))
for case in corpus["cases"]:
    first = load_and_project(case["yaml"], case["source"])
    second = load_and_project(case["yaml"], case["source"])
    observed = normalized(first)
    matches = (
        observed["valid"] == case["expected"]["valid"]
        and observed["projection"] is None
        and observed["diagnostics"] == case["expected"]["diagnostics"]
    )
    stable = first == second and observed == normalized(second)
    print(json.dumps({
        "replay": "R2",
        "fixture": str(path),
        "case": case["id"],
        "defects": case["defects"],
        "observed": observed,
        "matches_fixture": matches,
        "stable_on_replay": stable,
    }, ensure_ascii=False, sort_keys=True))
    assert matches and stable
PY
```

### R3：完整 Spike 回归

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

2026-12-03 本次实际结果为 `Ran 69 tests in 2.161s`、`OK`。耗时仅是本次环境输出，不是性能指标；R3 通过也不替代 R1/R2 对每个实际 fixture 的独立重放证据。

## 探索性比较结论

仅在上述两份旧基线、两个旧边界案例、12 个 mutation、16 个组合变体及当前本地版本内，没有观察到当前原型结果与夹具已记录期望不符的情况。旧 `invalid` 只约束消息片段和位置，当前结果补充了精确码及完整消息；组合入口则把多来源诊断表示为统一字段，并在已测超限案例中返回 8 项而不附加摘要。

这些结果支持“当前窄基线仍可重放”，不支持“历史旧实现在所有输入上具有相同行为”或“真实项目迁移无影响”。尤其不能把 Unicode 双文档边界描述为 NFC/NFD 规范化：当前代码没有该行为，本任务也没有执行对应差分实验。本结论不选择生产兼容策略，也不构成已批准的 Specry 架构。

## 限制

- 本任务没有从历史提交恢复并执行旧实现，也没有维护旧/新双实现逐行差分；比较对象是旧 fixture 的显式期望和当前代码。任何“旧实现曾经接受或拒绝某变体”的说法都超出本次实测。
- 旧基线主要是小型非空 mapping、一个显式起始标记、一个字面块标量及两个非空文档。mutation 只追加简单非空文档、修改字面块标量或移除首个显式起始标记；没有覆盖空文档、连续分隔符、显式 `...`、YAML 指令、CRLF、BOM、非法 YAML 或错误恢复。
- 旧 `invalid` 的 `message_contains` 不是完整消息契约。R1 的“匹配”严格限于夹具已记录字段；当前新增可见的码和完整消息不能被解释为已证明长期兼容。
- R1 的统一 JSON 字段只是比较器序列化，不是原型新增的生产接口。当前没有执行任何 Unicode 规范化差分，Unicode 案例只覆盖一组中文 key/value、Unicode 逻辑来源和 ASCII 列 1 分隔符。
- F-composed 的无效矩阵全部为单文档；R2 不证明额外文档与 alias、重复 key、类型或引用缺陷混合时的行为。组合实验的短路顺序会掩盖后续缺陷；8 条上限只限制返回诊断数量，不限制解析、校验或构造工作量，也没有提供“已截断”标记。
- 重放稳定性是当前进程内重复执行；没有验证跨进程哈希随机化、跨操作系统、Python/PyYAML 多版本、其他解析器、长期序列化兼容、性能或内存。
- 全部为小型合成语料，不能外推真实项目中的文档拓扑、分隔符错误分布、迁移数量、数据损失容忍度或用户修复体验。

## 未验证假设

- 把 fixture 的 `expected` 当作兼容性基线只是本 Spike 的实验方法，不是已批准的长期 fixture Schema 或生产兼容政策。
- 拒绝所有额外文档、保留单个 mapping、接受零字符输入并返回 `document=None`，以及是否需要 first-wins、last-wins、文档列表、部分投影或迁移模式，仍需独立产品决策。
- 统一诊断字段、两种排序键、阶段短路顺序、8 条返回上限及无截断摘要是否适合长期产品，仍需独立决策和证据。
- `multiple-documents`、英文消息、`documents[index]`、Unicode 来源的直接显示和 1 基坐标是否满足真实用户、本地化、日志转义、复制及编辑器跳转需求尚未验证。
- 当前合成 fixture 是否足以代表未来生产输入、是否需要旧行为兼容模式，以及 YAML 事件模型是否适合长期解析器和集成架构，都需要额外研究与产品决策。
