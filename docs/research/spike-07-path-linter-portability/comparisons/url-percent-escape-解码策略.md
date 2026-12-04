# URL percent escape 解码策略：单次解码与残余 escape 拒绝比较

本文只记录 Spike-07 任务 5.8 的可替换 Phase-0 合成实验。比较结果不构成对 Specry 架构、生产 API、诊断协议、URL 标准、路径等价规则或仓库安全策略的批准，也不解决证据基线中的 U01 责任归属问题。

## 比较范围与两种策略

比较对两种策略使用完全相同的十个固定合成输入：前五例直接读取 `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-valid.json:4-30`，第六例直接读取 `spikes/spike-07-path-linter-portability/fixtures/url-percent-escape-解码策略-invalid.json:4-10`，其余四例在本文比较命令的 `cases` 列表中逐字固定。额外加入 `double-encoded-literal-percent`，用于观察残余 escape 拒绝是否只影响编码分隔符。命令不另选输入、不访问真实文件系统或外部服务。

- **策略 A：单次严格解码。** 复用 `spikes/spike-07-path-linter-portability/src/url_percent_escape_解码策略.py:28-69` 的 `decode_url_percent_escapes`。它执行既有空串和 4096 code point 上限检查，严格检查 `%HH`，拒绝编码 `/` 与 `\`，按严格 UTF-8 解码，并且只扫描原始输入一次。
- **策略 B：单次严格解码后拒绝残余 `%HH`。** 仅在下文一次性内联 Python 命令中定义 `reject_residual_percent_escape`。它先调用 A，再从左到右扫描解码结果；遇到第一个后随两个 ASCII 十六进制数字的 `%` 时抛出 `ValueError("residual_percent_escape at decoded_path[N]")`，否则返回 A 的结果。

因此，两者唯一有意增加的规则是“一次解码后仍呈合法 `%HH` 外形的文本是否立即拒绝”。B 不重复解码，也不把 `+` 转为空格。`N` 是**解码结果**中从零开始的 Python code point 偏移；A 的拒绝位置则是原始输入偏移。两种坐标不能直接比较，B 的错误文本也只是本实验标记，不是稳定诊断契约。B 没有写入原型源码；下表是它在这十个固定输入上的实际实验观察，不是完整实现验证。

## 观察结果

下表输出来自本文所列本地比较命令的实际运行。每行同时记录该输入下的取舍和结论限制，避免把样本内一致或差异推广为一般等价性、安全收益或产品决策。

| 案例 | 固定输入 | 观察（A：单次解码；B：拒绝残余 `%HH`） | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `utf8-multibyte` | `docs/caf%C3%A9.txt` | A：`docs/café.txt`；B：相同。 | 两例都把连续 escape 组成的 UTF-8 字节解为 `é`，输出没有残余 `%HH`，本例不需要在保留与拒绝之间选择。 | 只覆盖一个双字节 UTF-8 字符，不证明其他序列、Unicode 等价或真实文件身份。 |
| `ascii-space-and-literal-plus` | `docs/a+b%20c.txt` | A：`docs/a+b c.txt`；B：相同。 | 两者都把 `%20` 解为空格并保留原始 `+`；B 没有增加调用方成本。 | 只证明这个精确输入的结果一致，不覆盖 form encoding、query 或完整 URL 解析。 |
| `plain-unicode-unchanged` | `共享/café.txt` | A：`共享/café.txt`；B：相同。 | 无 escape 时两者都逐字保留；B 的额外扫描没有改变结果。 | 不证明 NFC/NFD 等价、大小写折叠、跨平台碰撞或路径存在性。 |
| `encoded-dot-segment-decoded-only` | `docs/%2E%2E/guide.md` | A：`docs/../guide.md`；B：相同。 | 两者都只解码，不消解或拒绝所得 `..`；B 只检查残余 `%HH`，没有增加路径边界裁决。 | 返回值不是仓库边界通过结论；本例没有验证 dot segment 处理责任或符号链接语义。 |
| `double-encoded-separator-one-pass` | `docs/%252Fguide.md` | A：`docs/%2Fguide.md`；B：`REJECT: residual_percent_escape at decoded_path[5]`。 | A 保留一次解码所得文本并把 U01 留给后续层，便于隔离词法解码，但调用方不能把它当作已完成双编码裁决；B 阻止该结果返回，为成功输出增加“无合法残余 `%HH`”的局部约束，但缩小可接收输入域并要求调用方处理新拒绝。 | 单个编码分隔符样本不能证明 B 的安全收益，也不能决定检测应在解码器、后续 linter 还是其他层执行；B 没有再次解码为 `/`。 |
| `malformed-short-escape` | `docs/bad%2.txt` | A：`REJECT: malformed_percent_encoding at path[8]`；B：相同。 | B 先复用 A，因此畸形原始 escape 在残余扫描前已被拒绝；两者使用相同原始位置，没有额外错误优先级差异。 | 只覆盖一个不足两位的 escape，不证明所有畸形输入、多个缺陷或诊断聚合行为一致。 |
| `invalid-percent-utf8` | `docs/%FF.txt` | A：`REJECT: invalid_percent_utf8 at path[5]`；B：相同。 | 两者都严格拒绝无效 UTF-8，B 不提供 Latin-1、replacement character 或其他回退。 | 不覆盖其他字符集、所有非法序列或真实 URL 编码来源；相同样本结果不构成完整错误等价证明。 |
| `encoded-posix-separator` | `docs%2Fguide.md` | A：`REJECT: encoded_separator at path[4]`；B：相同。 | A 已在原始扫描阶段拒绝编码 `/`，所以 B 的残余规则没有额外作用。 | 只覆盖一个编码正斜杠，不证明完整路径分段、安全边界或 POSIX 文件系统行为。 |
| `encoded-windows-separator-lowercase-hex` | `docs%5cguide.md` | A：`REJECT: encoded_separator at path[4]`；B：相同。 | 两者都识别小写十六进制编码反斜杠并在 A 阶段拒绝；本例没有残余扫描取舍。 | 只覆盖一个编码反斜杠，不验证 Windows drive、UNC、保留名或真实 Windows 语义。 |
| `double-encoded-literal-percent` | `docs/%2525.txt` | A：`docs/%25.txt`；B：`REJECT: residual_percent_escape at decoded_path[5]`。 | A 保留字面 `%25` 外形文本；B 不区分它是否代表分隔符，也不判断调用方是否真想保留该文本，一律拒绝。这暴露了保守检测与保留合法字面内容之间的成本。 | 一个合成输入不能证明该文本在任何真实项目中的意图，也不能估计误报率；它只证明当前 B 对非分隔符残余 escape 同样拒绝。 |

十个案例中，八例的观察字符串完全相同：四例共同成功返回，四例共同在 A 阶段拒绝。只有 `double-encoded-separator-one-pass` 和 `double-encoded-literal-percent` 出现差异，二者都在一次解码后留下合法 `%HH` 外形文本。这只是固定样本内的观察，不声称两种算法在全输入域只有这些差异。

## 综合结论

在这组输入上，选择两种策略实质上是选择**双编码外形文本的裁决责任**：A 保持单次词法解码与后续检测解耦，为十个输入中的六个提供确定性解码文本，但把残余 `%HH` 如何处理留给调用方；B 复用 A 的全部词法与 UTF-8 拒绝，并在成功返回前增加保守检查，同时拒绝编码分隔符和非分隔符字面百分号案例。B 的代价是缩小输入域、引入解码后坐标，并可能把内容意图判断提前到解码层。现有证据不足以替真实调用方选择其中之一，U01 仍未解决，本文不推荐把任何一种直接提升为 Specry 长期架构。

## 限制

- 比较只使用上述十个固定合成字符串。空串、4096/4097 code point 边界、NUL、unpaired surrogate、原始混合分隔符、非 BMP 字符、组合序列和长度膨胀均未用于本次两策略比较。
- 八例观察一致只证明这些精确输入上的结果一致，不证明算法等价；两例新增拒绝也只证明内联 B 的当前分支行为。样本不能代表真实项目路径分布或误报率。
- B 只识别解码结果中后随两个 ASCII 十六进制数字的 `%`。它不拒绝所有解码所得 `%`，不重复解码，不证明双编码已被完备检测，也不提供原始输入位置映射。
- B 只在比较命令中运行，没有独立持久化原型或单元测试。下文完整测试套件验证的是现有 A、诊断函数和本 Spike 其他既有行为，不应被描述为 B 的单元测试覆盖；比较命令中的精确断言覆盖本文十例 A/B 结果及重复调用一致性。
- B 的 `ValueError` 文本和 `decoded_path[N]` 只是本实验标记，不是稳定错误码或生产诊断。`N` 是解码后 Python 字符串的零基 code point 位置，不是原始输入位置、UTF-8 字节、UTF-16 code unit、行列号或显示列。
- 两种策略均为纯词法处理，不执行 URL scheme/authority/query/fragment 解析、form `+` 规则、Unicode normalization、大小写折叠、dot segment 消解、mixed-separator 处理或仓库边界裁决。
- A 的返回不表示路径有效、存在、可访问、位于仓库内或应被 linter 允许；B 对两个样本的拒绝也不构成完整安全边界。实验没有测量性能、内存或跨平台文件系统行为。

## 未验证假设

- 假设“解码后仍存在合法 `%HH` 外形”足以作为本 Spike 的双编码风险探针；它是否对应真实攻击、输入意图或调用方需求尚未验证。
- 假设 A 的调用方会在需要时另外执行残余 escape 检查，或 B 的调用方能够处理新增拒绝；两种调用链均未集成或测试。
- 假设保守拒绝所有残余 `%HH` 对真实路径可接受；`double-encoded-literal-percent` 只暴露潜在兼容性成本，没有验证哪些字面百分号内容必须支持。
- 假设解码后偏移足以定位本实验的 B 拒绝点；真实工具需要原始 `%` 位置、字节映射还是聚合诊断尚未决定。
- 严格 UTF-8、拒绝编码分隔符、单次解码及当前输入边界仍是候选实验策略，不构成 RFC 3986 完整符合性、安全政策或跨 Spike 协议。
- 残余 escape 检测应由解码器、独立检测层、后续 linter 还是其他组件负责，以及它与 Unicode normalization、路径归一化和仓库边界检查的组合顺序，仍是未决问题。

## 本地重放与实际结果

从仓库根目录运行以下命令。比较命令只使用 Python 标准库、现有本地夹具和现有策略 A；其中 B 完全定义在内联脚本中。

```sh
python - <<'PY'
import json
from pathlib import Path
import sys

spike_dir = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike_dir / "src"))
from url_percent_escape_解码策略 import (
    UrlPercentEscapeRejection,
    decode_url_percent_escapes,
)

HEX_DIGITS = frozenset("0123456789abcdefABCDEF")


def reject_residual_percent_escape(path):
    decoded = decode_url_percent_escapes(path)
    for offset, character in enumerate(decoded):
        if character != "%":
            continue
        digits = decoded[offset + 1 : offset + 3]
        if len(digits) == 2 and all(digit in HEX_DIGITS for digit in digits):
            raise ValueError(f"residual_percent_escape at decoded_path[{offset}]")
    return decoded


def observe(strategy, path):
    try:
        return strategy(path)
    except UrlPercentEscapeRejection as error:
        return f"REJECT: {error.code} at path[{error.offset}]"
    except ValueError as error:
        return f"REJECT: {error}"


def load_cases(filename):
    with (spike_dir / "fixtures" / filename).open(encoding="utf-8") as fixture_file:
        return json.load(fixture_file)["cases"]


cases = (
    load_cases("url-percent-escape-解码策略-valid.json")
    + load_cases("url-percent-escape-解码策略-invalid.json")
    + [
        {"id": "invalid-percent-utf8", "path": "docs/%FF.txt"},
        {"id": "encoded-posix-separator", "path": "docs%2Fguide.md"},
        {
            "id": "encoded-windows-separator-lowercase-hex",
            "path": "docs%5cguide.md",
        },
        {"id": "double-encoded-literal-percent", "path": "docs/%2525.txt"},
    ]
)
expected = {
    "utf8-multibyte": ("docs/café.txt", "docs/café.txt"),
    "ascii-space-and-literal-plus": ("docs/a+b c.txt", "docs/a+b c.txt"),
    "plain-unicode-unchanged": ("共享/café.txt", "共享/café.txt"),
    "encoded-dot-segment-decoded-only": ("docs/../guide.md", "docs/../guide.md"),
    "double-encoded-separator-one-pass": (
        "docs/%2Fguide.md",
        "REJECT: residual_percent_escape at decoded_path[5]",
    ),
    "malformed-short-escape": (
        "REJECT: malformed_percent_encoding at path[8]",
        "REJECT: malformed_percent_encoding at path[8]",
    ),
    "invalid-percent-utf8": (
        "REJECT: invalid_percent_utf8 at path[5]",
        "REJECT: invalid_percent_utf8 at path[5]",
    ),
    "encoded-posix-separator": (
        "REJECT: encoded_separator at path[4]",
        "REJECT: encoded_separator at path[4]",
    ),
    "encoded-windows-separator-lowercase-hex": (
        "REJECT: encoded_separator at path[4]",
        "REJECT: encoded_separator at path[4]",
    ),
    "double-encoded-literal-percent": (
        "docs/%25.txt",
        "REJECT: residual_percent_escape at decoded_path[5]",
    ),
}
assert len(cases) == len(expected) == 10
for case in cases:
    path = case["path"]
    single_pass = observe(decode_url_percent_escapes, path)
    residual_rejected = observe(reject_residual_percent_escape, path)
    assert (single_pass, residual_rejected) == expected[case["id"]]
    assert single_pass == observe(decode_url_percent_escapes, path)
    assert residual_rejected == observe(reject_residual_percent_escape, path)
    print(json.dumps({
        "id": case["id"],
        "input": path,
        "single_pass": single_pass,
        "reject_residual": residual_rejected,
    }, ensure_ascii=False))
PY
```

本次实际运行退出码为 `0`，输出十行 JSON；每行的 `input`、`single_pass` 和 `reject_residual` 已逐字记录在上表。命令中的精确断言核对十例 A/B 结果，并确认两种策略对每个输入重复调用所得观察相同。命令不需要网络、凭据、外部模型或付费 API。

再运行现有本地测试：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次实际运行退出码为 `0`，结果为 `Ran 101 tests in 1.088s` 和 `OK`，101 项测试均显示 `ok`。耗时是本次环境观察而非固定门槛；测试数量和耗时可能随后续任务变化，这些测试通过不增加上述策略 B 的单元测试覆盖范围。
