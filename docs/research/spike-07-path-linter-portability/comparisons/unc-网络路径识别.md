# UNC 网络路径识别：直接识别与诊断门禁策略比较

本文只记录 Spike-07 任务 3.8 的可替换 Phase-0 合成实验。比较结果不构成对 Specry 架构、生产 API、诊断协议或仓库安全策略的批准，也不解决证据基线中的 U01 anchor 责任归属问题。

## 比较范围与两种策略

固定输入依次来自 `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-valid.json` 的四个有效案例和 `spikes/spike-07-path-linter-portability/fixtures/unc-网络路径识别-invalid.json` 的一个空 share 案例。比较命令在运行时直接读取这两个文件，不另选输入、不访问真实文件系统或外部服务。无效案例被有意纳入同一组输入，用于观察候选输入契约之外的词法字符串在两种策略下的差异；这不把该字符串重新定义为有效 UNC。

- **策略 A：直接词法识别。** 复用 `spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py:15-27` 的 `recognize_unc_path`。除既有空串和长度检查外，它去掉前两个字符、拆分 server/share/remainder 并返回六字段字典，不调用诊断函数。返回字典不表示输入符合完整候选语法，也不表示 linter 允许或仓库边界通过。
- **策略 B：诊断门禁后识别。** 仅在下文一次性内联 Python 命令中定义 `diagnose_then_recognize`。它先调用 `spikes/spike-07-path-linter-portability/src/unc_网络路径识别.py:39-110` 的 `diagnose_unc_path`；若列表非空，则按既有排序取第一项并抛出带错误码和位置的 `ValueError`，否则调用 A 并返回其结果。

因此，本实验有意增加的唯一处理步骤是“返回识别结果前是否先执行现有诊断门禁”。B 没有写入原型源码；下表是它在这五个固定输入上的实际实验观察，不是完整实现验证或完整语法验证器比较。

## 观察结果

下表取自本文所列本地比较命令的实际运行结果。路径按实际字符写入代码格式；重放命令的 JSON 输出会按 JSON 规则转义反斜杠。A/B 的观察摘要列出关键字段，“B：相同”表示 B 返回与 A 完全相同的六字段字典；重放输出保留完整字段。

| 案例 | 固定输入 | 观察（实际输出摘要） | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `unc-with-remainder` | `\\server\share\docs\guide.md` | A：`unc-path`，anchor `\\server\share`，remainder `docs\guide.md`，`is_absolute=True`；B：相同。 | 本例没有现有诊断可报告，B 的门禁不改变结果；A 少一次诊断遍历，B 增加已知缺陷检查，但本实验没有测量该成本。 | 只证明该词法输入的输出一致，不证明 server/share 存在、可连接、可访问或路径位于仓库内。 |
| `unc-share-root` | `\\server\share` | A：`unc-share-root`，anchor `\\server\share`，remainder `""`，`is_absolute=True`；B：相同。 | 两种策略都把 share 根与含 remainder 的路径区分开；B 不会仅因 remainder 为空而拒绝。 | 只覆盖一个词法 share 根，不验证共享资源身份、根目录内容或是否应允许作为仓库根。 |
| `unc-case-and-unicode-preserved` | `\\Server\共享\目录\café.txt` | A：server `Server`、share `共享`、remainder `目录\café.txt` 均逐字保留；B：相同。 | 门禁不增加大小写折叠或 Unicode normalization，保留原始拼写的取舍不变。 | 单个大小写与 Unicode 案例不证明 NFC/NFD 等价、大小写等价、跨平台碰撞或真实文件身份。 |
| `unc-punctuation-in-anchor` | `\\file-server01\team.share\drafts` | A：server `file-server01`、share `team.share`、remainder `drafts`，`kind=unc-path`；B：相同。 | 两种策略都保留连字符和点号；B 没有引入额外主机名或共享名语法限制。 | 不验证 DNS、NetBIOS、SMB 或操作系统名称规则，也不证明这些标点在所有真实环境中有效。 |
| `empty-share-rejected` | `\\server\\share` | A：`server="server"`、`share=""`、`remainder="share"`、`kind="unc-path"`，仍返回六字段字典；B：`REJECT: empty_share at path[9]`。 | A 将诊断责任留给调用方，但调用方若把返回值当成已验证 UNC，会忽略空 share；B 阻止这个已知缺陷继续返回并保留位置，却改变异常契约、不能返回部分字段，且检查能力受现有诊断覆盖范围限制。 | A 的结果是对契约外输入的直接处理观察，不是有效识别或允许结论；B 只证明能拦截这个空 share 案例，不证明其他无效输入都会被诊断。 |

五个案例中，A 均返回六字段字典，其中空 share 案例明确属于候选输入契约之外；B 在四个有效案例返回与 A 完全相同的字典，在空 share 案例拒绝。该差异只描述固定样本和内联 B 的当前分支，不声称两种策略在全输入域只有这一处差异，也不把 A 的返回或 B 的未拒绝解释为 linter 允许。

## 综合结论

在这组输入上，两种策略比较的是**词法缺陷由识别入口拦截还是留给调用方处理**：A 保持识别与诊断分离，但返回值本身不构成语法有效保证，调用方必须另行诊断；B 为现有诊断覆盖到的缺陷建立返回前门门禁，避免空 share 结果继续流动，但把识别结果与当前诊断覆盖及异常处理耦合。现有证据不足以替真实调用方选择其中之一，也未回答 UNC anchor 如何参与仓库边界与等价裁决；U01 仍未解决，本文不推荐把任何一种直接提升为 Specry 长期架构。

## 限制

- 比较只使用五个本地合成输入，其中四个符合有效夹具契约、一个具有空 share 缺陷。样本不能代表真实项目路径分布、完整 UNC 输入域或误报率。
- 空 share 输入超出有效识别函数的候选输入域；A 对该输入的字段输出只用于暴露缺少门禁的后果，不是合法 UNC 的验收结果。
- B 只在比较命令中运行，没有独立持久化原型或单元测试。下文完整测试验证现有 A、诊断函数和任务 3.7 边界，不应被描述为 B 的集成测试覆盖。
- B 只能拦截 `diagnose_unc_path` 已覆盖的情况。缺失 UNC 前缀、空 server、缺失 share、混合斜杠、device/extended UNC、dot segment、NUL、percent-encoding、普通段中的 `:` 和其他未实现约束仍可能产生异常、误分类或返回结果；本实验没有逐一探测这些行为。
- B 的 `ValueError` 文本和 `REJECT:` 前缀只是本次实验标记，不是新增稳定错误码或生产异常契约；位置仍是 Python 字符串偏移，不是字节、UTF-16 code unit 或编辑器列号。
- 两种策略均为纯词法处理，不访问文件系统或网络，不验证存在性、权限、符号链接、重解析点、大小写折叠或 Unicode normalization；任何返回或拒绝都不构成仓库边界、文件访问或安全裁决。
- 本实验没有测量性能、内存或真实项目路径分布，也没有进行 Windows 实机、SMB 连接或跨平台文件系统验证。

## 未验证假设

- 假设直接识别的调用方会独立执行并正确处理诊断，或诊断门禁的调用方希望在识别前失败；两种真实调用链均未集成或验证。
- 假设遇到多个诊断时只把排序后的第一项转换成异常适合本实验；生产调用方需要首错、全部诊断还是联合返回类型尚未决定。
- 假设先诊断再识别不会引入不可接受的重复处理成本；本任务没有进行性能测量，任务 3.9 的规模实验也不自动验证这一集成策略。
- 假设当前诊断列表足以作为局部实验门禁；它是否应扩展为完整语法验证、是否应与识别共享扫描以及长期错误契约均未决定。
- UNC anchor 的保留、等价比较和仓库边界责任仍是未决项；本实验不以 `is_absolute=True`、空诊断列表或拒绝字符串替代这些产品决策。

## 本地重放与实际结果

从仓库根目录运行以下命令。比较命令只使用 Python 标准库、现有本地夹具和现有策略 A/诊断函数；其中 B 完全定义在内联脚本中。

```sh
python - <<'PY'
import json
from pathlib import Path
import sys

spike_dir = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike_dir / "src"))
from unc_网络路径识别 import diagnose_unc_path, recognize_unc_path


def diagnose_then_recognize(path):
    diagnostics = diagnose_unc_path(path)
    if diagnostics:
        first = diagnostics[0]
        raise ValueError(f"{first['code']} at path[{first['offset']}]")
    return recognize_unc_path(path)


cases = []
for fixture_name in (
    "unc-网络路径识别-valid.json",
    "unc-网络路径识别-invalid.json",
):
    fixture_path = spike_dir / "fixtures" / fixture_name
    with fixture_path.open(encoding="utf-8") as fixture_file:
        cases.extend(json.load(fixture_file)["cases"])

for case in cases:
    direct = recognize_unc_path(case["path"])
    if "expected" in case:
        assert direct == case["expected"]
    try:
        gated = diagnose_then_recognize(case["path"])
    except ValueError as error:
        gated = f"REJECT: {error}"
    print(json.dumps({
        "id": case["id"],
        "input": case["path"],
        "direct": direct,
        "diagnostics_first": gated,
    }, ensure_ascii=False))
PY
```

本次实际运行退出码为 `0`，按有效夹具后无效夹具的顺序输出五行 JSON；每行的 `input`、`direct` 和 `diagnostics_first` 已摘要记录在上表。命令中的断言还确认四个有效案例的 A 结果均逐字段等于有效夹具的 `expected`。

再运行现有本地测试：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次实际运行退出码为 `0`，结果为 `Ran 52 tests in 0.664s`、`OK`，52 个测试均显示 `ok`。耗时是本次环境观察而非重放时的固定断言；这些测试全部通过不增加上述内联策略 B 的覆盖范围。比较和测试均只使用本地源码与合成数据，没有调用外部模型、付费 API 或公网服务。
