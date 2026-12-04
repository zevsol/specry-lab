# Unicode NFC 与 NFD 等价性：NFC canonical 与 NFD canonical 策略比较

本文只记录 Spike-07 任务 6.8 的可替换 Phase-0 本地合成实验。比较结果不构成对 Specry 架构、生产 API、持久化格式、诊断协议、跨平台路径规则或仓库安全策略的批准，也不解决证据基线中的 U01 碰撞责任归属问题。

## 比较范围与两种策略

两种策略使用完全相同的六组固定合成路径对，全部在运行时直接读取 `spikes/spike-07-path-linter-portability/fixtures/unicode-nfc-与-nfd-等价性-valid.json:4-65`，不另选输入、不访问真实文件系统或外部服务。表中 `\uXXXX` 是 code point 转写记号，不是路径中的字面反斜杠和 `u`；重放命令用 `ensure_ascii=True` 输出 JSON，避免终端字体或显示规范化混淆预组成字符与分解序列。

- **策略 A：NFC canonical 后逐字比较。** 复用 `spikes/spike-07-path-linter-portability/src/unicode_nfc_与_nfd_等价性.py:17-19` 的 `normalize_unicode_nfc`，分别处理 `left` 和 `right`，再以 `nfc_left == nfc_right` 判定本实验的词法等价关系。该入口包含既有空串和 4096 code point 上限检查。
- **策略 B：NFD canonical 后逐字比较。** 仅在下文一次性内联 Python 命令中定义 `normalize_nfd`。它先调用 A 以复用相同的空串和长度边界检查，但丢弃 A 的返回值，再对**原始输入**调用 `unicodedata.normalize("NFD", path)`；分别以 `nfd_left == nfd_right` 判定同一词法等价关系。

因此，本次有意比较的唯一规范化差异是 canonical 输出采用 NFC 还是 NFD。B 中调用 A 只是实验内复用边界检查的写法，不是建议生产实现先执行 NFC 再执行 NFD；所有输入都来自有效夹具，本次没有比较 NUL、空串或长度越界行为。B 没有写入持久化原型，下表是它在这六组输入上的实际实验观察，不是完整实现验证。

## 观察结果

下表记录本文所列比较命令的实际输出。`L` 和 `R` 分别表示路径对的 `left` 与 `right`；`等价` 仅指同一策略所得两个 canonical Python 字符串逐字相等。每行同时列出该案例的取舍和结论限制，避免把样本内一致推广为一般算法等价、文件身份或产品决策。

| 案例 | 同一固定输入 | 观察（A：NFC；B：NFD） | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `latin-nfc-nfd-equivalent` | L=`docs/caf\u00e9.txt`<br>R=`docs/cafe\u0301.txt` | A：L/R 均为 `docs/caf\u00e9.txt`，等价=`true`。<br>B：L/R 均为 `docs/cafe\u0301.txt`，等价=`true`。 | 两者都合并了原始拼写差异；A 把分解序列组成 `U+00E9`，B 把预组成字符分解为 `e + U+0301`。canonical 形态不同，但本例关系判定相同。 | 只覆盖一个 Latin-1 预组成字符及对应分解序列，不证明其他组合序列、完整 Unicode 或真实文件身份。 |
| `hangul-jamo-nfc-equivalent` | L=`docs/\ud55c.txt`<br>R=`docs/\u1112\u1161\u11ab.txt` | A：L/R 均为 `docs/\ud55c.txt`，等价=`true`。<br>B：L/R 均为 `docs/\u1112\u1161\u11ab.txt`，等价=`true`。 | A 输出预组成韩文音节，B 输出三个 Jamo code point；两者都提供可比较的 canonical 形态，但暴露给下游的 code point 序列不同。 | 单个韩文音节不能代表全部 Hangul 组合、Unicode 版本差异或操作系统文件系统行为。 |
| `already-nfc-preserved` | L/R=`docs/\u00e9.txt` | A：L/R 均逐字保持 `docs/\u00e9.txt`，等价=`true`。<br>B：L/R 均变为 `docs/e\u0301.txt`，等价=`true`。 | A 保留这个已为 NFC 的输入；B 为取得 NFD canonical 必须改写它。两种策略各自幂等，但 B 不承诺保留原始拼写。 | “already-NFC” 只描述输入，不是跨两种策略的原样保留保证；一个样本不能证明任意输入的幂等性或存储兼容性。 |
| `compatibility-character-not-folded` | L=`docs/\u2460.txt`<br>R=`docs/1.txt` | A：L/R 分别保持 `docs/\u2460.txt`、`docs/1.txt`，等价=`false`。<br>B：输出与 A 相同，等价=`false`。 | 两者都不把兼容性字符 `①` 折叠成 `1`，避免在本实验引入 NFKC/NFKD 的额外合并；若调用方需要兼容性折叠，必须另立策略。 | 只覆盖一个兼容性字符；本例既不能证明所有兼容性字符都不变，也不评估视觉混淆或安全影响。 |
| `case-and-accents-remain-significant` | L=`docs/R\u00e9sum\u00e9.txt`<br>R=`docs/re\u0301sume\u0301.txt` | A：L=`docs/R\u00e9sum\u00e9.txt`，R=`docs/r\u00e9sum\u00e9.txt`，等价=`false`。<br>B：L=`docs/Re\u0301sume\u0301.txt`，R=`docs/re\u0301sume\u0301.txt`，等价=`false`。 | A 组成两侧的 `é`，B 分解两侧；两者都保留 `R`/`r` 差异，不把 Unicode canonical 等价扩张成大小写等价。 | 单个大小写样本不能决定跨平台大小写政策；没有测试 casefold、locale 或真实文件系统的大小写行为。 |
| `percent-and-separator-not-decoded` | L=`docs%2Fcafe\u0301.txt`<br>R=`docs/caf\u00e9.txt` | A：L=`docs%2Fcaf\u00e9.txt`，R=`docs/caf\u00e9.txt`，等价=`false`。<br>B：L=`docs%2Fcafe\u0301.txt`，R=`docs/cafe\u0301.txt`，等价=`false`。 | 两者都仅做 canonical normalization，保留字面 `%2F` 与 `/` 的差异；A/B 的 accent 形态不同，但都不会把编码分隔符变成真实分隔符。 | 只覆盖一个字面 `%2F`；不证明 URL 解码、路径分段、仓库边界或安全裁决，也不覆盖其他 escape。 |

六组案例中，A 与 B 的等价判定全部一致：三例为 `true`，三例为 `false`。其中五组案例至少一侧的 NFC 与 NFD canonical 字符串不同；只有 `compatibility-character-not-folded` 的两侧输出在 A/B 间逐字相同。比较命令还精确断言六组 A 输出与有效夹具一致、六组 B 输出与内联固定预期一致、两种策略重复调用结果一致，以及每个 canonical 输出对各自策略幂等。这些只是固定样本和当前运行时的观察，不声称两种算法在全输入域只有上述差异。

## 综合结论

在这组固定输入上，选择 NFC 或 NFD canonical **没有改变词法等价判定，但改变了多数案例的 canonical code point 序列**。若下游只按同一策略的 canonical 字符串逐字比较，本样本中两种策略都能区分预期的等价与不等价路径对；若下游直接展示、散列、存储或交换 canonical 字符串，则本实验已经观察到输出不可逐字替换。现有证据不足以选择长期 canonical 形式，也没有验证任何真实消费者。NFC canonical 或 NFD canonical 相等都不等于仓库允许、无重复碰撞或真实文件身份相同，本文不推荐把任一策略直接提升为 Specry 长期架构。

## 限制

- 比较只使用上述六组固定有效路径对，共十二个输入字符串。NUL 无效夹具、空串、4096/4097 code point 边界、非 BMP 字符、unpaired surrogate 和 mutation 输入均未用于本次两策略比较。
- 六例判定一致只证明这些精确输入上的结果一致，不证明算法等价，也不能代表完整 Unicode、真实项目路径分布、误报率或碰撞率。五例 canonical 不同同样只描述这些输入。
- B 只在比较命令中运行，没有独立持久化原型或单元测试。下文完整测试套件验证现有 A、诊断函数和本 Spike 其他既有行为，不应被描述为 B 的单元测试覆盖；B 的精确输出、重复调用和幂等性仅由比较命令中的内联断言核对。
- B 通过调用 A 复用空串和长度检查，然后丢弃 A 输出并处理原始输入；本次没有独立验证 B 对无效输入的诊断、NUL 或 unpaired surrogate 行为，也没有测量这次额外调用的性能或内存成本。
- 实际运行环境为 Python `3.14.4`、Unicode 数据 `16.0.0`。没有验证其他 Python 或 Unicode 数据库版本，也未证明跨版本字节一致性。
- 两种策略均为纯词法处理，不执行 NFKC/NFKD、大小写折叠、percent decoding、斜杠替换、dot segment 消解、仓库边界检查或碰撞裁决；没有测试真实 POSIX、Windows、macOS 或网络文件系统。
- canonical 相等不表示路径存在、可访问、位于仓库内、指向同一文件或应被 linter 允许。两种规范化都会改变部分原始拼写，本实验不保留原始名称、来源偏移或碰撞成员关系。

## 未验证假设

- 假设以相同 canonical 形式处理两侧并逐字比较，足以表达本 Spike 的最小词法等价关系；它是否适合长期 API、索引、诊断或仓库语义尚未验证。
- 假设 NFC 与 NFD 都是值得比较的候选 canonical 表示；真实调用方对预组成形式、分解形式、存储字节、跨系统交换或原样保留的需求尚未验证。
- 假设在本实验内复用 A 的边界检查足以隔离 canonical 形式差异；长期 NFD 入口是否应共享同一验证责任、结果结构和诊断策略仍未决定。
- 假设固定运行时与显式预期足以重放这些稳定字符；更广输入在不同 Unicode 数据版本下是否保持相同结果尚未验证。
- 原始拼写不同但 canonical 相同的路径应被视为等价引用还是重复碰撞、由哪一层报告及如何保留原始名称，仍是证据基线中的 U01，而非本文已作出的决策。

## 本地重放与实际结果

从仓库根目录运行以下命令。比较命令只使用 Python 标准库、现有本地夹具和现有策略 A；B 完全定义在内联脚本中。`PYTHONDONTWRITEBYTECODE=1` 只禁止生成 Python 字节码缓存，不改变比较逻辑。

```sh
PYTHONDONTWRITEBYTECODE=1 python - <<'PY'
import json
from pathlib import Path
import sys
import unicodedata

spike_dir = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike_dir / "src"))
from unicode_nfc_与_nfd_等价性 import normalize_unicode_nfc


def normalize_nfd(path):
    normalize_unicode_nfc(path)
    return unicodedata.normalize("NFD", path)


fixture_path = spike_dir / "fixtures" / "unicode-nfc-与-nfd-等价性-valid.json"
with fixture_path.open(encoding="utf-8") as fixture_file:
    pairs = json.load(fixture_file)["pairs"]

expected_nfd = {
    "latin-nfc-nfd-equivalent": (
        "docs/cafe\u0301.txt",
        "docs/cafe\u0301.txt",
    ),
    "hangul-jamo-nfc-equivalent": (
        "docs/\u1112\u1161\u11AB.txt",
        "docs/\u1112\u1161\u11AB.txt",
    ),
    "already-nfc-preserved": (
        "docs/e\u0301.txt",
        "docs/e\u0301.txt",
    ),
    "compatibility-character-not-folded": (
        "docs/\u2460.txt",
        "docs/1.txt",
    ),
    "case-and-accents-remain-significant": (
        "docs/Re\u0301sume\u0301.txt",
        "docs/re\u0301sume\u0301.txt",
    ),
    "percent-and-separator-not-decoded": (
        "docs%2Fcafe\u0301.txt",
        "docs/cafe\u0301.txt",
    ),
}
assert len(pairs) == len(expected_nfd) == 6
print(json.dumps({
    "python": sys.version.split()[0],
    "unicode_data": unicodedata.unidata_version,
}))
for case in pairs:
    left = case["left"]
    right = case["right"]
    nfc_left = normalize_unicode_nfc(left)
    nfc_right = normalize_unicode_nfc(right)
    nfd_left = normalize_nfd(left)
    nfd_right = normalize_nfd(right)
    expected = case["expected"]

    assert (nfc_left, nfc_right) == (
        expected["left_canonical"],
        expected["right_canonical"],
    )
    assert (nfd_left, nfd_right) == expected_nfd[case["id"]]
    assert (nfc_left == nfc_right) == expected["equivalent"]
    assert (nfd_left == nfd_right) == expected["equivalent"]
    assert (nfc_left, nfc_right) == (
        normalize_unicode_nfc(left),
        normalize_unicode_nfc(right),
    )
    assert (nfd_left, nfd_right) == (normalize_nfd(left), normalize_nfd(right))
    assert normalize_unicode_nfc(nfc_left) == nfc_left
    assert normalize_unicode_nfc(nfc_right) == nfc_right
    assert normalize_nfd(nfd_left) == nfd_left
    assert normalize_nfd(nfd_right) == nfd_right
    print(json.dumps({
        "id": case["id"],
        "left": left,
        "right": right,
        "nfc_left": nfc_left,
        "nfc_right": nfc_right,
        "nfc_equivalent": nfc_left == nfc_right,
        "nfd_left": nfd_left,
        "nfd_right": nfd_right,
        "nfd_equivalent": nfd_left == nfd_right,
    }, ensure_ascii=True))
PY
```

本次实际运行退出码为 `0`，输出七行 JSON：首行是 `{"python": "3.14.4", "unicode_data": "16.0.0"}`，后六行分别对应上表六组输入。命令中的精确断言核对所有 A/B canonical 输出和等价关系，并确认重复调用及各自幂等性；命令不需要网络、凭据、外部模型或付费 API。

再运行现有本地完整测试：

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次实际运行退出码为 `0`，结果为 `Ran 126 tests in 1.510s` 和 `OK`，126 项测试均显示 `ok`。耗时是本次环境观察而非固定门槛；测试数量和耗时可能随后续任务变化，这些测试通过不增加上述内联策略 B 的单元测试覆盖范围。
