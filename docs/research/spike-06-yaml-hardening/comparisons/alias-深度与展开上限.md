# alias 深度与展开上限：预算预检与仅构造对比

本文件是可替换的 Spike 06 Phase-0 研究，仅对应任务 2.8；不批准 Specry 生产 API、YAML 解析器选型、资源预算或长期架构。路径均相对仓库根目录。

## 方法与固定输入

比较两种处理策略：

- **`preflight_limits`**：调用现有可替换原型 `spikes/spike-06-yaml-hardening/src/alias_深度与展开上限.py:87-128`。它先遍历事件并计算 alias 深度与全文档展开次数，存在诊断时返回 `document=null`，无诊断时才用同一 Loader 构造文档。深度与展开判断位于同文件 `:167-202`。
- **`construct_only`**：在下方重放命令中直接以原型的 `_UnicodeAnchorSafeLoader` 调用 `get_single_data()`，并在 `finally` 中 `dispose()`；不执行事件预检，也不传入或执行两项预算。该 Loader 是 `src/alias_深度与展开上限.py:17-45` 的局部实现细节，不是公开 API。两种策略使用同一 Loader，因而本比较不会把普通 `yaml.safe_load()` 的 Unicode anchor 扫描差异误记为预算策略差异。

下方 `cases` 是唯一输入清单。同一循环把每项相同的 `yaml` 交给两种策略，并把相同 `source` 与 `limits` 交给 `preflight_limits`；`construct_only` 故意忽略预算。六个输入均为内联、命名、本地合成单文档 YAML：三级链复用 `fixtures/alias-深度与展开上限-valid.json` 的 YAML，空值与 Unicode 对照复用 `fixtures/alias-深度与展开上限-boundaries.json` 的 YAML；本比较另行固定各自的 `source`。表中 YAML 用 Python 字符串转义展示，`\n` 表示换行。

`construct_only.budget_diagnostics=[]` 是比较器为对齐输出而添加的空字段，表示该策略没有预算检查，**不表示解析器检查并确认了预算合规**。构造结果保留 alias 目标的共享对象语义，不是把每次引用物化为独立深拷贝；本实验也没有测量构造过程的实际资源消耗。

## 观察结果与取舍

本次实际环境为 Python 3.14.4、PyYAML 6.0.3。下表“观察”列记录实际运行结果；“取舍”是基于这些结果的探索性分析，不是产品决策。

| 输入（ID、`source`、YAML、深度/展开上限） | `preflight_limits` 观察 | `construct_only` 观察 | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `chain-at-limits`；`<compare-chain-at-limits>`；`a: &a {value: ok}\nb: &b\n  inner: *a\nc: &c\n  inner: *b\nroot: *c\n`；`3/6` | 接受；`root.inner.inner.value == "ok"`；0 项诊断。 | 接受；构造文档与预检策略相等；0 项预算诊断。 | 有效对照中两者构造数据一致；预检额外确认深度 `3`、展开 `6` 未超上限，但多一次事件遍历。没有耗时测量，不能据此判断额外遍历是否值得。 | 仅一条三级无环链且恰好到达双上限；不证明更宽 DAG、其他上限或真实项目都一致，也不构成性能结论。 |
| `depth-over-limit`；`<compare-depth>`；YAML 与上例相同；`2/6` | 拒绝；`document=null`；1 项 `alias-depth-exceeded`，路径 `root`，位置 `6:7`，消息 `alias depth 3 exceeds limit 2`。 | 接受；仍构造出 `root.inner.inner.value == "ok"` 的完整文档；0 项预算诊断。 | 预检使深度超限及最外层 alias 位置可见，并阻止文档进入后续步骤；仅构造保留可用数据，却完全遗漏本次预算违规。 | 与上例只有 `source` 和深度上限不同，隔离的是一个深度缺陷；未覆盖深度与展开同时超限、恢复后投影或生产默认阈值。 |
| `expansion-over-limit`；`<compare-expansion>`；`base: &base [a, b]\nroot:\n  - *base\n  - *base\n  - *base\n`；`1/2` | 拒绝；`document=null`；1 项 `alias-expansion-exceeded`，路径 `root[2]`，位置 `5:5`，消息 `alias expansion 3 exceeds limit 2`。 | 接受；`root` 含三个 `["a", "b"]` 条目；0 项预算诊断。 | 预检在第三次引用处暴露全文档预算超限并拒绝部分结果；仅构造保留三个引用目标，但调用方无法从本策略输出得知第三次跟随会超过实验预算。 | 只有同一短 list 的三次平坦引用；展开次数只是按引用计数的工作量代理，不是实测 CPU、耗时、峰值内存或深拷贝数量。 |
| `two-depth-violations`；`<compare-multiple>`；`a: &a {value: ok}\nb: &b\n  inner: *a\nc: &c\n  inner: *b\nzeta: *c\nalpha: *c\n`；`2/20` | 拒绝；`document=null`；2 项 `alias-depth-exceeded` 按源码顺序为 `zeta` `6:7`、`alpha` `7:8`，消息均为 `alias depth 3 exceeds limit 2`。 | 接受；构造文档含 `a`、`b`、`c`、`zeta`、`alpha`，后两者均有嵌套值 `ok`；0 项预算诊断。 | 预检一次暴露两处位置，便于批量检查；仅构造得到完整数据但两个违规点都不可见。本比较没有测试 fail-fast，不能声称收集两项一定优于只报首项。 | 仅两个同码、不同位置的三级链诊断；未覆盖混合诊断码、诊断数量上限、fail-fast、相同坐标排序或跨进程稳定性。 |
| `null-at-limits`；`<compare-null>`；`empty: &empty\nroot: *empty\n`；`1/1` | 接受；`empty` 与 `root` 均为 `null`；0 项诊断。 | 接受；构造文档相等；0 项预算诊断。 | 两者都保留空值；预检另外表明这一次空 scalar 引用可按当前实验规则恰好计入双上限。没有数据形状差异可支持偏向某一策略。 | 只含一个空 scalar 和一次引用；未覆盖空文档、空集合、多个空引用或空值上的超限诊断。 |
| `unicode-at-limits`；`<compare-unicode>`；`模板: &锚点 {值: "雪"}\n引用: *锚点\n`；`1/1` | 接受；`模板.值 == "雪"`、`引用 == {"值": "雪"}`；0 项诊断。 | 接受；构造文档相等；0 项预算诊断。 | 共用 Loader 后两种策略均接受该 Unicode 对照，说明本行没有预算处理差异；不能把接受结果归功于仅构造策略，也不能外推为通用 Unicode anchor 支持。 | 仅一组中文 key、anchor/alias 和值及一次上限内引用；未验证 Unicode 规范化、全部字符类别、其他解析器或超限诊断。 |

**观察汇总**：`preflight_limits` 接受 `chain-at-limits`、`null-at-limits`、`unicode-at-limits`，三例构造文档均与 `construct_only` 相等；拒绝 `depth-over-limit`、`expansion-over-limit`、`two-depth-violations`，分别产生 1、1、2 项定位诊断。`construct_only` 六例全部接受并返回文档，包括三个超过相应实验预算的输入；它没有产生任何预算诊断。

**探索性结论**：仅在这六组固定输入和上述本地版本内，若研究目标是执行显式 alias 深度/展开预算并让超限位置可见，只有 `preflight_limits` 展示了拒绝与诊断行为；若目标只是构造本地 YAML 数据，`construct_only` 在六例中都返回文档，但三个超限例的预算信息完全缺失。预检的额外事件遍历、仅构造的共享对象表示及任何性能差异均未测量。本比较不选择生产策略，也不构成已批准的 Specry 架构。

## 本地重放

在仓库根目录运行以下命令。它只读取本地原型并处理内联合成字符串，不访问外部模型、付费 API、公网服务或凭据。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path("spikes/spike-06-yaml-hardening/src")))
prototype = importlib.import_module("alias_深度与展开上限")

chain_yaml = (
    "a: &a {value: ok}\n"
    "b: &b\n"
    "  inner: *a\n"
    "c: &c\n"
    "  inner: *b\n"
    "root: *c\n"
)
cases = [
    {
        "id": "chain-at-limits",
        "source": "<compare-chain-at-limits>",
        "yaml": chain_yaml,
        "limits": {"max_alias_depth": 3, "max_alias_expansions": 6},
    },
    {
        "id": "depth-over-limit",
        "source": "<compare-depth>",
        "yaml": chain_yaml,
        "limits": {"max_alias_depth": 2, "max_alias_expansions": 6},
    },
    {
        "id": "expansion-over-limit",
        "source": "<compare-expansion>",
        "yaml": (
            "base: &base [a, b]\n"
            "root:\n"
            "  - *base\n"
            "  - *base\n"
            "  - *base\n"
        ),
        "limits": {"max_alias_depth": 1, "max_alias_expansions": 2},
    },
    {
        "id": "two-depth-violations",
        "source": "<compare-multiple>",
        "yaml": (
            "a: &a {value: ok}\n"
            "b: &b\n"
            "  inner: *a\n"
            "c: &c\n"
            "  inner: *b\n"
            "zeta: *c\n"
            "alpha: *c\n"
        ),
        "limits": {"max_alias_depth": 2, "max_alias_expansions": 20},
    },
    {
        "id": "null-at-limits",
        "source": "<compare-null>",
        "yaml": "empty: &empty\nroot: *empty\n",
        "limits": {"max_alias_depth": 1, "max_alias_expansions": 1},
    },
    {
        "id": "unicode-at-limits",
        "source": "<compare-unicode>",
        "yaml": "模板: &锚点 {值: \"雪\"}\n引用: *锚点\n",
        "limits": {"max_alias_depth": 1, "max_alias_expansions": 1},
    },
]

def construct_only(yaml_text):
    loader = prototype._UnicodeAnchorSafeLoader(yaml_text)
    try:
        return loader.get_single_data()
    finally:
        loader.dispose()

for case in cases:
    checked = prototype.load_document(
        case["yaml"], case["source"], **case["limits"]
    )
    constructed = construct_only(case["yaml"])
    observation = {
        "case": case["id"],
        "source": case["source"],
        "limits": case["limits"],
        "preflight_limits": {
            "outcome": "accept" if checked.valid else "reject",
            "document": checked.document,
            "diagnostics": [
                {
                    "code": item.code,
                    "path": item.path,
                    "source": item.source,
                    "line": item.line,
                    "column": item.column,
                    "message": item.message,
                }
                for item in checked.diagnostics
            ],
        },
        "construct_only": {
            "outcome": "accept",
            "document": constructed,
            "budget_diagnostics": [],
        },
    }
    print(json.dumps(observation, ensure_ascii=False, sort_keys=True))
PY
```

2026-12-03 本次实际运行成功，输出恰好 6 行 JSON Lines，`case` 顺序为 `chain-at-limits`、`depth-over-limit`、`expansion-over-limit`、`two-depth-violations`、`null-at-limits`、`unicode-at-limits`；每行的接受/拒绝状态、文档、诊断码、路径、坐标和消息即上表观察的原始输出。

可用以下命令记录重放环境，版本变化时应重新运行实验而不是沿用本文结果：

```sh
python -c 'import platform, yaml; print("Python " + platform.python_version()); print("PyYAML " + yaml.__version__)'
```

本次输出为 `Python 3.14.4` 和 `PyYAML 6.0.3`。同时运行现有回归测试：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-06-yaml-hardening/tests -v
```

本次实际结果为 `Ran 32 tests`、`OK`。该套件回归现有 `preflight_limits` 原型及其他既有 Spike 06 行为；`construct_only` 的六例观察来自上一条直接重放命令，不把 32 项测试通过误记为仅构造策略的独立测试覆盖。

## 结论限制

- 样本只有六个小型、单文档、无环、本地合成 YAML，不代表真实项目分布、别名宽度炸弹、吞吐量、CPU、峰值内存或错误恢复需求。
- 三个有效对照只覆盖上限处的一条三级链、一个空 scalar 引用和一组 Unicode 引用；三个拒绝案例只覆盖一种深度缺陷、一种总展开缺陷和两个同码深度缺陷。
- `construct_only` 是无预算的实验对照，不是安全替代方案；SafeLoader 的构造器限制不等于 alias 深度、展开次数或资源消耗已经受限。
- 本实验没有执行独立深拷贝，也没有测量事件预检的额外开销；“多一次事件遍历”来自代码路径观察，不是性能排名。
- 重放依赖当前原型的私有 `_UnicodeAnchorSafeLoader`，只保证本文所述本地文件与版本组合可重放；未验证其他 PyYAML 版本、其他解析器或生产加载器。
- 任一诊断时返回 `document=null` 只是当前原型行为；本比较未验证部分文档、修复后继续、诊断上限、投影组合或循环、悬空与重复 anchor。
- 32 项测试通过仅说明当前本地运行时和既有测试输入的结果，不证明 `construct_only` 的资源安全、真实项目行为或生产阈值。

## 未验证假设

- 是否应在生产路径执行事件预检、允许仅构造，或提供不同模式，仍是独立产品决策；本实验不替该决策作批准。
- `max_alias_depth`、`max_alias_expansions`、按引用累计展开次数及达到上限仍接受的规则均是可替换实验选择，长期字段命名、默认值、资源映射与兼容策略尚未验证。
- 超限即拒绝整个文档是否适合编辑器、迁移或错误恢复场景尚未验证；仅构造保留文档也不表示数据适合后续投影。
- 收集多个诊断与 fail-fast 的取舍、诊断数量上限和混合错误排序需要独立实验；本文两个诊断的顺序结果不能回答这些问题。
- 共享 alias 子图是否还需唯一节点预算、循环应如何计数和定位，以及真实项目需要何种阈值，均未由本比较回答。本文所有结论均不批准 Specry 架构。
