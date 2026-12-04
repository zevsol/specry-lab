# 重复 mapping key 的拒绝与定位：研究结论

本文件汇总可替换的 Spike 06 Phase-0 任务 1.1–1.10，只描述本地原型、合成输入和本次实际命令结果。它不批准 Specry 生产 API、YAML 解析器选型、key 等价规则或长期架构。路径均相对仓库根目录，行号对应本次阅读时的文件内容。

## 结论摘要

在当前原型的已测范围内，同层级不同 key 的有效对照输入会被接受并保留全部条目；检测到目标重复 mapping key 时，原型返回 `valid == False`、`document is None`，诊断码为 `duplicate-mapping-key`，主位置指向第二次 key 的 1 基起始行列，消息记录首次定义位置。多个诊断按第二次 key 的源码位置排序，同一输入重复执行时诊断及格式化文本一致。

这里的“拒绝并定位”仅是上述合成案例中的可重复实验结果，不是对生产加载器、全部 YAML 输入或真实项目行为的断言。

## 支持证据与观察结果

### 契约与代码证据

| 来源 | 支持的事实 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md:9-25` | 探索契约要求命名、本地、可复现的合成证据；无效输入应得到稳定、可操作的诊断，并在位置信息可用时输出条件与位置。 | 是 Spike 验收契约，不证明生产实现已经满足。 |
| `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py:33-55` | 原型先取得单文档节点并查找重复 key；有诊断时排序并拒绝，不构造可投影文档，无诊断时才调用 `construct_document()`；最后释放 loader。 | 只说明当前可替换原型的控制流。 |
| `spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py:58-101` | 当前检测目标是 `str` 标签且 `style is None` 的标量 key；以 NFC 结果判重，保留第二次 key 的原始写法用于路径和消息，并递归检查 mapping value 与 sequence item。 | 该条件明确排除了带显式样式的 key；递归能力不等于所有嵌套情形都已有测试。 |
| `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json` | 固定了 `metadata.owner` 与 `metadata.reviewer` 两个不同 key 的有效对照输入，以及接受、保留文档和空诊断的期望。 | 只覆盖一个普通字符串 key 对照例。 |
| `spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json` | 固定了同一 mapping 中两次 `owner` 的无效输入，以及拒绝、空文档、路径 `metadata.owner`、第二次位置 `3:3` 和首次位置 `2:3` 的期望。 | 外层 JSON 可解析不代表内嵌 YAML 有效；夹具本身不是运行证据。 |
| `spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py:17-171` | 五项行为测试覆盖有效夹具、精确诊断码/消息/位置、两个诊断的确定顺序、空 value，以及一组 NFC/NFD 等价 key。 | 无效主案例在测试中使用与无效夹具等价的内联 YAML，而不是直接读取该夹具。 |
| `spikes/spike-06-yaml-hardening/benchmarks/bench_重复_mapping_key_的拒绝与定位.py:14-71` 与 `spikes/spike-06-yaml-hardening/tests/test_bench_重复_mapping_key_的拒绝与定位.py:15-88` | 固定 10、100、1000 个重复组的规模阶梯，输出机器可读计数、字节数、首尾位置和单次耗时；四项测试检查计数、位置、零重复对照和 JSON 输出。 | 是固定合成规模的正确性与可重复性检查，不是性能门槛。 |

### 本任务实际观察（2026-12-03）

- 直接读取并重放有效夹具，得到 `valid=true`、空诊断，文档同时保留 `owner=first` 和 `reviewer=second`。
- 直接读取并重放无效夹具，得到 `valid=false`、`document=null` 和恰好一项诊断：`source=<synthetic>`、`path=metadata.owner`、`line=3`、`column=3`、精确消息为 `duplicate mapping key 'owner' at metadata.owner; first defined at <synthetic>:2:3`。
- 在仓库根目录实际运行任务指定命令 `python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v`，结果为 `Ran 9 tests in 0.185s`、`OK`。九项由五项行为测试和四项规模阶梯测试组成；该耗时只是本次命令输出，不作为性能结论。
- 实际重放规模阶梯，三个规模均拒绝输入且不返回文档，每个重复组产生一项诊断。确定性计数与位置如下；原始 JSON 另含本次 `elapsed_ns`，该字段不作为跨运行稳定值。

| 重复组数 | 输入字节数 | 诊断数 | 首诊断路径与位置 | 尾诊断路径与位置 |
| ---: | ---: | ---: | --- | --- |
| 10 | 486 | 10 | `root.item_0000.owner`，`4:5` | `root.item_0009.owner`，`31:5` |
| 100 | 4806 | 100 | `root.item_0000.owner`，`4:5` | `root.item_0099.owner`，`301:5` |
| 1000 | 48006 | 1000 | `root.item_0000.owner`，`4:5` | `root.item_0999.owner`，`3001:5` |

### 既有策略比较记录（本任务未重跑）

`docs/research/spike-06-yaml-hardening/comparisons/重复-mapping-key-的拒绝与定位.md:14-28` 记录了五组固定输入下 `reject_and_locate` 与本地 `yaml.safe_load()` 的 last-wins 观察：四个被严格策略拒绝的重复案例均被后者接受；同名 key 案例中首次值被后值覆盖，NFC/NFD 案例则保留两个原始字符串 key。严格策略暴露重复事实和位置但不提供部分文档，last-wins 提供构造文档但不暴露这些重复事实。

该记录来自其所述 Python 3.14.4、PyYAML 6.0.3 环境，不是跨版本或跨解析器保证。其中 last-wins 的空重复诊断列表是比较包装器的输出，不表示 PyYAML 已识别重复后选择忽略。任务 1.10 只复核该记录及重放命令的位置，没有把历史记录冒充为本任务的新运行结果。

## 限制

- 实测主要是小型、单文档、本地合成 YAML，不代表真实项目分布、迁移规模、内存占用、吞吐量或交互式修复体验。
- 当前检测只处理未加显式样式的字符串标量 key。带引号 key、非字符串 key、merge key `<<`、复杂 key、显式标签及这些形式之间的等价关系没有完整验证；Unicode 也只覆盖一组重音字符的 NFC/NFD。
- 未验证同一 key 出现三次及以上、诊断数量上限、语法错误、alias、多文档、部分文档返回、错误恢复，以及与其他校验诊断混合时的行为。
- 单元测试的无效主案例仍使用内联 YAML；本任务虽直接重放了无效 JSON 夹具，但这不等同于新增一条永久自动化回归测试。
- 规模阶梯只证明固定输入上的计数、拒绝结果和首尾位置可重放；单次耗时不构成性能目标，也没有测量峰值内存或超大规模行为。
- 没有验证其他 PyYAML 版本、其他 YAML 解析器、真实编辑器跳转、本地化、用户可理解性，也没有验证或修改生产 `load_project()` 流程。

## 未验证假设

- “发现任一目标重复 key 就拒绝整个文档且不返回部分文档”是当前实验策略；其迁移兼容性、错误恢复价值和数据损失容忍度尚未验证。
- 将 NFC 等价作为重复判重依据、同时在诊断中保留第二次 key 的原始 Unicode 写法，是任务 1.7 的可替换选择；尚未验证其长期兼容性和显示效果。
- `duplicate-mapping-key`、点分路径、完整消息措辞、1 基坐标及 `(line, column, path, code, message)` 排序键只是在当前样本中稳定，尚未验证为长期诊断 Schema。
- last-wins 所造成的信息丢失是否可接受、严格拒绝是否改善真实修复流程，均未通过真实项目或用户研究验证。

## 未决项

1. 产品应采用一律拒绝、first-wins、last-wins，还是显式迁移/恢复模式；是否允许部分投影仍待独立决策。
2. 带引号与不带引号写法、Unicode 规范化、非字符串、merge key 和复杂 key 的长期等价语义仍需分别定义和验证。
3. 三次以上重复、多个诊断的上限与排序、语法错误及其他诊断类型的组合规则尚未形成完整契约。
4. 诊断字段、路径语法、消息文本、source 表示和编辑器定位能力是否为稳定接口，需要后续设计与兼容性证据。
5. 真实项目中的出现频率、可接受延迟、内存边界及诊断上限均无本次证据，不能由固定规模阶梯推定。

## 复现命令

以下命令均从仓库根目录执行，只使用本地代码和合成数据，不需要网络、凭据、外部模型或付费 API。

### 1. 验证引用的夹具与代码文件存在

```sh
python - <<'PY'
from pathlib import Path

paths = [
    "spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-valid.json",
    "spikes/spike-06-yaml-hardening/fixtures/重复-mapping-key-的拒绝与定位-invalid.json",
    "spikes/spike-06-yaml-hardening/src/重复_mapping_key_的拒绝与定位.py",
    "spikes/spike-06-yaml-hardening/tests/test_重复_mapping_key_的拒绝与定位.py",
    "spikes/spike-06-yaml-hardening/benchmarks/bench_重复_mapping_key_的拒绝与定位.py",
    "spikes/spike-06-yaml-hardening/tests/test_bench_重复_mapping_key_的拒绝与定位.py",
]
for name in paths:
    path = Path(name)
    assert path.is_file(), name
    print(f"exists: {name}")
PY
```

### 2. 直接重放两份命名夹具

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
from pathlib import Path

spike = Path("spikes/spike-06-yaml-hardening")
sys.path.insert(0, str(spike / "src"))
load_document = importlib.import_module("重复_mapping_key_的拒绝与定位").load_document

for kind in ("valid", "invalid"):
    path = spike / "fixtures" / f"重复-mapping-key-的拒绝与定位-{kind}.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    result = load_document(fixture["yaml"], fixture["source"])
    observation = {
        "fixture": str(path),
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

预期输出为两行 JSON Lines：有效夹具被接受且诊断数组为空；无效夹具被拒绝、文档为 `null`，唯一诊断的路径和位置为 `metadata.owner`、`3:3`，消息包含首次定义 `<synthetic>:2:3`。

### 3. 运行完整单元测试

```sh
python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本任务实际结果为九项测试全部通过、`OK`。这是任务 1.10 的验收结果，不是对未来工作树持续通过的保证。

### 4. 重放规模阶梯

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-06-yaml-hardening/benchmarks/bench_重复_mapping_key_的拒绝与定位.py
```

预期输出三行 JSON Lines，规模依次为 10、100、1000，诊断数与规模相同，且 `valid=false`、`document_returned=false`。`elapsed_ns` 是单次测量值，不应作为固定期望或性能门槛。

### 5. 重放两种处理策略比较

两种策略的五输入完整内联命令位于 `docs/research/spike-06-yaml-hardening/comparisons/重复-mapping-key-的拒绝与定位.md` 的“本地重放”一节。该命令直接输出五行 JSON Lines；任务 1.10 未重新执行它，因此本文只将其作为既有记录的可复现入口。
