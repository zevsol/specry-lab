# POSIX dot segment 归一化：保留与拒绝策略比较

本文只记录 Spike-07 任务 1.8 的可替换 Phase-0 合成实验。比较结果不构成对 Specry 架构、生产 API、诊断协议或仓库安全策略的批准，也不解决证据基线中的 U01 责任归属问题。

## 比较范围与两种策略

固定输入全部来自 `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json` 的六个本地合成案例；比较命令在运行时直接读取该文件，不另选输入、不访问真实文件系统或外部服务。

- **策略 A：词法保留。** 复用 `spikes/spike-07-path-linter-portability/src/posix_dot_segment_归一化.py:4-22` 的 `normalize_posix_dot_segments`。删除 `.`，抵消可匹配的 `普通段/..`，保留未匹配的前导 `..`，空结果表示为 `.`。
- **策略 B：越界拒绝。** 仅在下文一次性内联 Python 命令中定义 `strict_normalize`。分段和抵消规则与 A 相同，但当 `..` 没有可弹出的普通段时立即抛出 `ValueError`，不返回部分结果。消息中的 `segment N` 是原始 `path.split("/")` 的零基段索引，不是字符偏移或已批准诊断。

因此，两者唯一有意改变的规则是“遇到未匹配 `..` 时保留还是拒绝”。B 没有被写入原型源码；下表是它在这六个固定输入上的实际实验观察，不是完整实现验证。

## 观察结果

下表的输出取自本文所列本地比较命令的实际运行结果。每行同时记录该输入下的取舍和结论限制，避免把样本内一致或差异推广为一般等价性或产品决策。

| 案例 | 固定输入 | 观察（实际输出） | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `dot-current-directory` | `capabilities/./en/authentication` | A：`capabilities/en/authentication`；B：相同。 | 本例只删除中间 `.`，两种策略没有行为或调用方成本差异，因而不能据此选择边界策略。 | 只覆盖一个中间 `.`，不证明其他位置、重复 `/` 或末尾 `/` 的等价性。 |
| `dot-parent-cancels-name` | `capabilities/en/../ja/認証` | A：`capabilities/ja/認証`；B：相同。 | B 只拒绝无法抵消的 `..`，并不拒绝所有父目录段；本例中两种策略都允许局部抵消。 | 只证明这个可抵消序列的词法输出一致，不证明符号链接语义、Unicode 等价或真实文件系统结果。 |
| `dot-parent-unmatched-prefix` | `../capabilities/./en` | A：`../capabilities/en`；B：`REJECT: segment 0: unmatched ..`。 | A 保留词法信息并把边界处理留给后续步骤，但调用方必须额外检查，不能把返回值直接当作根内路径；B 在返回前阻止该越界结果，但把“相对根”判断并入归一化并缩小可接收输入域。 | 单个起始越界案例不能决定检查应由归一化器还是后续 linter 负责，也没有验证长期错误码、调用方恢复方式或安全收益。 |
| `dot-parent-cancels-to-current` | `capabilities/en/../..` | A：`.`；B：相同。 | 两种策略都允许恰好回到相对根，并以 `.` 表示空结果；本例不需要在保留与拒绝之间取舍。 | 不覆盖原始空串，也不证明所有恰好回到根的排列或系统路径语义。 |
| `dot-parent-stacked-boundary` | `capabilities/../../outside` | A：`../outside`；B：`REJECT: segment 2: unmatched ..`。 | A 先抵消一个普通段并保留剩余 `..`，便于分离词法结果与边界裁决；B 在第二个 `..` 处失败，避免返回带前导 `..` 的结果，但调用方无法从返回值取得该词法结果且需要处理异常。 | 只覆盖一个连续父目录段序列；B 的拒绝不是完整仓库边界或符号链接安全证明，A 的返回也不是 linter 通过裁决。 |
| `dot-only-current` | `./.` | A：`.`；B：相同。 | 本例没有父目录段，两个策略共享删除 `.` 和空结果表示，取舍不变。 | 只证明这个重复当前目录段输入，不覆盖空段、重复 `/` 或末尾斜杠。 |

六个案例中，四例的返回字符串完全一致；只有 `dot-parent-unmatched-prefix` 和 `dot-parent-stacked-boundary` 出现差异，二者都包含至少一个无法抵消的 `..`。这只是固定样本内的观察，不声称两种算法在全输入域只有这两处差异。

## 综合结论

在这组输入上，选择两种策略实质上是选择**未匹配 `..` 的边界责任**，而不是判断哪一种普通 dot-segment 抵消更正确：A 保持纯词法处理与后续边界检查的解耦，但给调用方留下必须执行的检查；B 对这组相对路径提供“不返回未匹配前导 `..`”的局部输出约束，但改变函数契约并要求定义拒绝诊断。现有证据不足以替真实调用方选择其中之一，U01 仍未解决，本文不推荐把任何一种直接提升为 Specry 长期架构。

## 限制

- 比较只使用六个有效、非空、相对 POSIX 合成输入。绝对路径、反斜杠、空串、4096/4097 code point 边界、NUL、空段、重复 `/`、末尾 `/`、Windows drive、UNC 和 percent-encoding 均未用于本次两策略比较。
- 四例输出一致只证明这些精确输入上的观察一致，不证明算法等价；两例拒绝也只证明内联 B 的当前分支行为。
- B 只在比较命令中运行，没有独立持久化原型或单元测试。下文七项单元测试验证的是现有 A、诊断函数和任务 1.7 边界，不应被描述为 B 的测试覆盖。
- B 的 `ValueError` 文本只是便于定位本次输出的实验标记，不是稳定诊断码、字符偏移或生产错误契约。
- 两种策略均为纯词法处理，不访问文件系统，不验证存在性、权限、符号链接、大小写折叠或 Unicode normalization；A 保留 `../...` 不表示允许访问仓库外内容，B 拒绝样本也不构成完整安全边界。
- 本实验没有测量性能、内存或真实项目路径分布，也没有比较跨平台文件系统行为。

## 未验证假设

- 假设把输入起点视为 B 的相对根符合某些调用方意图；实际调用方是否使用其他基准目录尚未验证。
- 假设 A 的后续调用方一定会检查保留的 `..`，或 B 的调用方能够处理归一化阶段异常；两种调用链都尚未集成或测试。
- 假设零基段索引足以定位本实验拒绝点；真实工具需要字符、字节、行列号还是结构化段位置尚未决定。
- 假设这六个案例足以暴露本次责任边界差异；它们对真实输入分布和其他路径语法的代表性未验证。
- 普通段逐字保留是否符合长期跨平台等价规则仍未验证；本实验没有据此推断真实文件系统身份。

## 本地重放与实际结果

从仓库根目录运行以下命令。比较命令只使用 Python 标准库、现有本地夹具和现有策略 A；其中 B 完全定义在内联脚本中。

```sh
python - <<'PY'
import json
from pathlib import Path
import sys

spike_dir = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike_dir / "src"))
from posix_dot_segment_归一化 import normalize_posix_dot_segments


def strict_normalize(path):
    segments = []
    for index, segment in enumerate(path.split("/")):
        if segment == ".":
            continue
        if segment == "..":
            if not segments:
                raise ValueError(f"segment {index}: unmatched ..")
            segments.pop()
        else:
            segments.append(segment)
    return "/".join(segments) or "."


fixture_path = spike_dir / "fixtures" / "posix-dot-segment-归一化-valid.json"
with fixture_path.open(encoding="utf-8") as fixture_file:
    cases = json.load(fixture_file)["cases"]

for case in cases:
    preserved = normalize_posix_dot_segments(case["path"])
    assert preserved == case["expected_normalized"]
    try:
        strict = strict_normalize(case["path"])
    except ValueError as error:
        strict = f"REJECT: {error}"
    print(json.dumps({
        "id": case["id"],
        "input": case["path"],
        "preserve": preserved,
        "strict": strict,
    }, ensure_ascii=False))
PY
```

本次实际运行退出码为 `0`，输出六行 JSON；每行的 `input`、`preserve` 和 `strict` 已逐字记录在上表。命令中的断言还确认六个 A 结果均等于有效夹具的 `expected_normalized`。

再运行现有本地测试：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次实际结果为 `Ran 7 tests in 0.001s`、`OK`，七个测试均显示 `ok`。耗时是本次环境观察而非重放时的固定断言；这些测试全部通过不增加上述策略 B 的覆盖范围。
