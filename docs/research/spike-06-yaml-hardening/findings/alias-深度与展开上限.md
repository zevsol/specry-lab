# alias 深度与展开上限：研究结论

本文件汇总可替换的 Spike 06 Phase-0 任务 2.1–2.10，只描述本地原型、合成输入、既有实验记录和本任务实际命令结果。它不批准 Specry 生产 API、YAML 解析器选型、资源预算、性能目标或长期架构。路径均相对仓库根目录，行号对应本次阅读时的文件内容。

## 结论摘要

在当前原型的已测范围内，调用方必须显式提供 `max_alias_depth` 与 `max_alias_expansions`。深度按 alias 引用链计算，普通 mapping 或 sequence 嵌套不增加该深度；展开计数由 alias 目标已记录的内部展开数加一并累加到全文档预算。两项预算恰好达到上限的合成输入被接受，超过上限的已测输入会产生可区分的定位诊断。

具体而言，三级链在深度 `3`、展开 `6` 的上限下被接受；同一 YAML 在深度上限降为 `2` 时返回 `alias-depth-exceeded`，定位最外层 `root: *c` 的 `6:7`。三个平坦 alias 在展开上限 `2` 下于第三次引用返回 `alias-expansion-exceeded`，定位 `root[2]` 的 `5:5`。存在任一预算诊断时，当前原型返回 `valid == False`、`document is None`；多个已测深度诊断按源码位置排序，重复执行结果一致。空值目标和一组中文 Unicode anchor/alias 也在各自双上限 `1` 下被接受。

这些只是固定合成案例中的可重复实验结果，不是生产默认阈值、资源安全保证或完整 YAML alias 语义。

## 支持证据与观察结果

### 契约与代码证据

| 来源 | 支持的事实 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md:9-25`、`:36-52` | 探索契约要求命名、本地、可复现的合成证据、稳定可操作的诊断、可运行的本地测试及无外部副作用。 | 是 Spike 验收契约，不证明生产实现已经满足。 |
| `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py:87-128` | 原型先做事件遍历；有诊断时排序并拒绝，不构造文档，无诊断时才用同一 Loader 构造结果，并释放 Loader。 | 只说明当前可替换原型的控制流，不构成资源使用或错误恢复证明。 |
| `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py:131-216` | 事件遍历记录 anchor 的 `_NodeMetrics`；alias 深度为目标深度加一，展开为目标内部展开数加一。深度检查先于展开检查，预算诊断在遍历中收集。 | 这些指标是当前实验算法，不是直接测得的 CPU、耗时、内存或深拷贝数量；未覆盖所有循环与共享图情形。 |
| `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py:17-45` | 局部 `_UnicodeAnchorSafeLoader` 继承 `SafeLoader`，以 `str.isalnum()` 扩展 anchor/alias 名称扫描，保留 `-_` 和结束分隔符检查。 | 仅支持当前本地原型；不等于完整 Unicode 语法、跨解析器兼容性或生产安全审查。 |
| `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json` | 固定三级无环链、显式双上限 `3/6`、完整期望文档和空诊断。 | 夹具本身不是运行证据；展开数 `6` 来自固定结构及实验计数规则。 |
| `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json` | 固定同一 YAML 在双上限 `2/6` 下的深度超限案例，期望路径 `root`、位置 `6:7` 且不返回文档。 | 只隔离一个深度缺陷，不覆盖展开超限、循环或真实项目。 |
| `spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-boundaries.json` | 固定空值和中文 Unicode 两个独立案例，均在双上限 `1` 处期望接受并保留构造值。 | 各只有一个窄边界案例，不覆盖 Unicode 规范化或空集合等情况。 |
| `spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py:15-216` | 六项行为测试覆盖有效夹具、精确深度诊断、两个诊断的稳定顺序、精确展开诊断、空值及 Unicode 边界，并检查重复执行一致性。 | 深度超限测试读取有效夹具后自行降低上限，并未直接读取无效 JSON 夹具；展开案例使用内联 YAML。 |
| `spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py:12-68` 与 `spikes/spike-06-yaml-hardening/tests/test_bench_alias_深度与展开上限.py:15-81` | 固定 4、16、64 链长阶梯，输出机器可读结构计数、接受结果、字节数和单次耗时；四项测试检查计数、接受、最小规模、去耗时重复一致性及 JSON 输出。 | 是固定合成规模的正确性与可重复性检查，不是性能门槛或内部遍历仪表。 |

### 本任务实际观察（2026-12-03）

- 直接读取并重放有效、无效和边界三份命名夹具，得到四组结果：

| 案例 | 实际观察 |
| --- | --- |
| `valid` | `valid=true`、`diagnostics=[]`；返回完整文档，`root.inner.inner.value == "ok"`。 |
| `invalid` | `valid=false`、`document=null`；恰好一项 `alias-depth-exceeded`，`source=<synthetic-depth>`、`path=root`、`6:7`，消息为 `alias depth 3 exceeds limit 2`。 |
| `null-target-at-limits` | `valid=true`、空诊断；`empty` 与 `root` 均为 `null`。 |
| `unicode-anchor-at-limits` | `valid=true`、空诊断；保留 `模板.值 == "雪"` 和 `引用 == {"值": "雪"}`。 |

- 在仓库根目录实际运行任务指定命令 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 36 tests in 0.542s`、`OK`。其中本主题有六项行为测试和四项规模阶梯测试，其余为既有 Spike 06 回归测试。该耗时只是本次命令输出，不作为性能结论。
- 实际检查后文列出的七份文件，三份夹具、原型、行为测试、规模脚本及其测试均存在且为普通文件。
- 上述命令只读取本地代码和合成数据，没有调用外部模型、付费 API、公网服务或凭据。

### 既有比较与规模记录

`docs/research/spike-06-yaml-hardening/comparisons/alias-深度与展开上限.md:20-31` 记录了六组固定输入下 `preflight_limits` 与 `construct_only` 的比较：预检策略接受三个上限内对照，并以 1、1、2 项诊断拒绝三个超限案例；仅构造策略六例都返回文档，包括三个超过实验预算的输入，且没有预算诊断。该记录来自其所述 Python 3.14.4、PyYAML 6.0.3 环境，不是跨版本或跨解析器保证。空预算诊断字段是比较包装器的对齐输出，不表示仅构造策略检查并确认了预算合规。

`docs/research/spike-06-yaml-hardening/topics/alias-深度与展开上限.md:156-206` 记录了 4、16、64 三档独立规模命令的历史输出：三档均接受，固定生成结构推导的展开计数分别为 10、136、2080，输入字节数分别为 177、681、2697。该计数不是原型新增的内部仪表读数，单次 `elapsed_ns` 也不是稳定期望或性能目标。

本任务没有单独重跑六例策略比较脚本或 benchmark 主程序；完整单测已实际执行四项 benchmark 测试。上述两段仅作为既有记录及其复现入口，不冒充本任务新增的独立运行结果。

## 限制

- 实测主要是小型、单文档、无环且 anchor 已定义并唯一的本地合成 YAML，不代表真实项目分布、分叉 DAG、共享子图宽度、alias 宽度炸弹、循环、悬空或重复 anchor、多文档及跨文档行为。
- 深度和展开计数是当前算法及固定生成结构的工作量代理，不是经过验证的 CPU、解析时间、峰值内存、构造对象数或深拷贝数量上限。规模实验没有预热、多样本统计或分阶段测量。
- 深度超限的自动化测试没有直接读取无效 JSON 夹具。本任务虽直接重放该夹具，但这不等同于新增一条永久自动化回归测试；展开超限案例也只有内联合成输入。
- 稳定排序实测只覆盖两个同诊断码、不同源码位置的深度超限；没有覆盖混合诊断码、相同坐标、诊断数量上限、fail-fast、多文档或跨进程一致性。
- 空值只覆盖一个锚定空 scalar 和一次 alias；Unicode 只覆盖一组中文 key、anchor/alias 和值，没有验证 NFC/NFD、标点、全部字符类别或其他 PyYAML 版本和解析器。
- 任一诊断即不返回文档只是当前原型行为；没有验证部分文档、错误恢复、诊断截断、后续投影组合或超限后的预算累计规则。
- 没有验证或修改生产 `load_project()` 流程，也没有真实用户、编辑器跳转、本地化、消息可理解性、吞吐量或可接受延迟证据。

## 未验证假设

- `limits.max_alias_depth`、`limits.max_alias_expansions`、按引用累计展开次数、深度恢复及达到上限仍接受的规则，均是可替换实验选择；长期字段命名、默认值和兼容策略尚未验证。
- `alias-depth-exceeded`、`alias-expansion-exceeded`、英文消息、点分/索引路径、1 基坐标及 `(line, column, path, code, message)` 排序键只是在当前样本中稳定，尚未验证为长期诊断 Schema。
- 深度错误定位最外层 alias、展开错误定位超出预算的下一次 alias，以及超限即拒绝整个文档，是否适合迁移、编辑器和错误恢复场景尚未验证。
- 每次引用分别计数是否足以约束共享子图，是否还需唯一节点或构造对象预算，以及计数能否映射到实际资源消耗，均未验证。
- 以 `str.isalnum()` 接受 Unicode anchor/alias、保留原始码点匹配并继续使用 `SafeLoader`，是局部实验选择；长期语法、Unicode 规范化、兼容性和安全性没有因此确定。
- 在已测六例中预检能暴露预算违规，不足以证明事件预检是长期最佳策略，也不证明仅构造模式可安全用于生产。

## 未决项

1. 生产是否需要这两项预算、默认值与阈值如何设置，以及它们与 CPU、内存、对象数和用户可接受延迟的关系，仍需独立资源实验与产品决策。
2. 循环、分叉 DAG、共享节点、重复或未定义 anchor 的计数、拒绝和定位语义尚未形成完整契约；是否需要唯一节点预算也未决定。
3. 多个或混合诊断应采用 fail-fast 还是有界收集，超限后预算如何累计，是否允许部分文档和恢复后投影，仍待验证。
4. 诊断字段、路径语法、消息文本、排序规则、Unicode anchor 规则及跨解析器兼容性是否应成为稳定接口，需要后续设计与兼容性证据。
5. 预检、仅构造或其他集成策略的选择，以及真实项目分布、规模、诊断上限和性能要求，不能由本次合成样本决定。

## 复现命令

以下命令均从仓库根目录执行，只使用本地代码和合成数据，不需要网络、凭据、外部模型或付费 API。

### 1. 验证引用的夹具与代码文件存在

```sh
python - <<'PY'
from pathlib import Path

paths = [
    "spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-valid.json",
    "spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-invalid.json",
    "spikes/spike-06-yaml-hardening/fixtures/alias-深度与展开上限-boundaries.json",
    "spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py",
    "spikes/spike-06-yaml-hardening/tests/test_alias_深度与展开上限.py",
    "spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py",
    "spikes/spike-06-yaml-hardening/tests/test_bench_alias_深度与展开上限.py",
]
for name in paths:
    path = Path(name)
    assert path.is_file(), name
    print(f"exists: {name}")
PY
```

本任务实际执行为七行 `exists:` 输出，没有断言失败。

### 2. 直接重放三份命名夹具

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
from pathlib import Path

spike = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(spike / "src"))
load_document = importlib.import_module("alias_深度与展开上限").load_document

cases = []
for kind in ("valid", "invalid"):
    path = spike / "fixtures" / f"alias-深度与展开上限-{kind}.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    cases.append((kind, str(path), fixture))
boundary_path = spike / "fixtures" / "alias-深度与展开上限-boundaries.json"
boundaries = json.loads(boundary_path.read_text(encoding="utf-8"))
for name, fixture in boundaries["cases"].items():
    cases.append((name, str(boundary_path), fixture))

for name, path, fixture in cases:
    result = load_document(fixture["yaml"], fixture["source"], **fixture["limits"])
    observation = {
        "case": name,
        "fixture": path,
        "valid": result.valid,
        "document": result.document,
        "diagnostics": [
            {
                "code": item.code,
                "path": item.path,
                "source": item.source,
                "line": item.line,
                "column": item.column,
                "message": item.message,
            }
            for item in result.diagnostics
        ],
    }
    print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
PY
```

本任务实际输出四行 JSON Lines，顺序为 `valid`、`invalid`、`null-target-at-limits`、`unicode-anchor-at-limits`；接受/拒绝状态、文档、诊断码、路径、坐标和消息与“本任务实际观察”表一致。

### 3. 运行完整单元测试

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本任务实际结果为 `Ran 36 tests in 0.542s`、`OK`，即 36 项测试全部通过。这是任务 2.10 的验收结果，不是对未来工作树持续通过的保证；命令耗时不是性能指标。

### 4. 重放规模阶梯

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/benchmarks/bench_alias_深度与展开上限.py
```

预期输出三行 JSON Lines，链长依次为 4、16、64，结构推导展开计数依次为 10、136、2080，且 `valid=true`、`document_returned=true`、`diagnostic_count=0`。`elapsed_ns` 是单次测量值，不应作为固定期望或性能门槛。本任务通过完整单测回归该阶梯，但未单独重跑此主程序。

### 5. 重放两种处理策略比较

六输入完整内联命令位于 `docs/research/spike-06-yaml-hardening/comparisons/alias-深度与展开上限.md` 的“本地重放”一节，直接输出六行 JSON Lines。可用以下命令记录重放环境；版本变化时应重新运行实验而不是沿用既有观察：

```sh
python -c 'import platform, yaml; print("Python " + platform.python_version()); print("PyYAML " + yaml.__version__)'
```

本任务未单独重跑该比较脚本，因此本文只将其作为既有记录的可复现入口，不据此选择生产策略。
