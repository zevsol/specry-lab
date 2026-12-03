# Windows drive 与根目录语义：保留分类与部分 anchor 拒绝策略比较

本文只记录 Spike-07 任务 2.8 的可替换 Phase-0 合成实验。比较结果不构成对 Specry 架构、生产 API、诊断协议或仓库安全策略的批准，也不解决证据基线中的 U01 责任归属问题。

## 比较范围与两种策略

固定输入全部来自 `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json` 的七个本地合成案例。比较命令在运行时直接读取该文件，不另选输入、不访问真实文件系统或外部服务。

- **策略 A：纯词法保留分类。** 复用 `spikes/spike-07-path-linter-portability/src/windows_drive_与根目录语义.py:15-45` 的 `classify_windows_drive_path`，逐字保留 drive、root 和 remainder，并用 `kind` 区分四类输入。返回分类不表示 linter 允许或仓库边界通过。
- **策略 B：部分 anchor 即拒绝。** 仅在下文一次性内联 Python 命令中定义 `reject_partial_anchor`。它先调用 A；当且仅当 `bool(drive) != bool(root)` 时抛出 `ValueError`，即拒绝 `drive-relative` 和 `rooted-without-drive`。drive/root 同时存在的 `drive-absolute`，以及同时缺失的 `relative`，都原样返回 A 的六字段字典。

因此，两者唯一有意改变的规则是“输入只含 drive/root 之一时，保留分类供后续处理，还是在当前步骤拒绝”。B 不读取或推断当前 drive、当前目录，也不补全缺失上下文；它没有写入原型源码。下文是 B 在这七个固定输入上的实际实验观察，不是完整实现验证。

## 观察结果

下表取自本文所列本地比较命令的实际运行结果。A 的观察摘要列出 `kind`、`anchor`、`remainder` 和 `is_absolute`；重放命令还输出完整 `drive` 和 `root` 字段。`""` 表示空字符串，“B：相同”表示 B 返回与 A 完全相同的六字段字典。

| 案例 | 固定输入 | 观察（实际输出摘要） | 取舍 | 结论限制 |
| --- | --- | --- | --- | --- |
| `drive-absolute-with-remainder` | `C:\repo\docs` | A：`drive-absolute`，anchor `C:\`，remainder `repo\docs`，`is_absolute=True`；B：相同。 | drive/root 同时存在，本例没有缺失上下文，两种策略无需在保留与拒绝之间取舍。 | 只证明该纯词法分类一致，不证明 drive 存在、目标可访问或路径位于仓库内。 |
| `drive-relative-with-remainder` | `C:repo\docs` | A：`drive-relative`，anchor `C:`，remainder `repo\docs`，`is_absolute=False`；B：`REJECT: drive-relative: partial anchor`。 | A 保留 drive-relative 信息，供后续显式上下文处理，但调用方不能把它误当作普通相对路径；B 阻止缺少 root 的结果继续返回，却排除了后续按明确规则解析它的可能。 | 未读取 Windows per-drive 当前目录，也未验证这种上下文是否应由调用方提供；B 的拒绝不是仓库边界裁决。 |
| `rooted-without-drive` | `\repo\docs` | A：`rooted-without-drive`，anchor `\`，remainder `repo\docs`，`is_absolute=False`；B：`REJECT: rooted-without-drive: partial anchor`。 | A 保留“有 root 无 drive”的区别，避免静默套用当前 drive；B 直接暴露上下文缺口，但无法在后续结合显式 drive 继续处理。 | 不覆盖真实当前 drive、UNC share 或挂载语义，也不决定应拒绝还是补全。 |
| `plain-relative` | `repo\docs` | A：`relative`，anchor `""`，remainder `repo\docs`，`is_absolute=False`；B：相同。 | drive/root 同时缺失，不属于 B 定义的“部分 anchor”；严格化不会把所有非绝对路径一概拒绝。 | 一致输出不表示已相对仓库根解析，也不证明普通相对路径安全或存在。 |
| `drive-root-only` | `C:\` | A：`drive-absolute`，anchor `C:\`，remainder `""`，`is_absolute=True`；B：相同。 | 空 remainder 与缺失 root 是不同状态，两种策略都保留完整的 drive root，不因 remainder 为空而拒绝。 | 只覆盖一个词法根，不验证 drive 有效性、根目录内容或操作系统路径限制。 |
| `drive-only` | `C:` | A：`drive-relative`，anchor `C:`，remainder `""`，`is_absolute=False`；B：`REJECT: drive-relative: partial anchor`。 | A 明确区分 `C:` 与 `C:\`；B 即使 remainder 为空也拒绝缺少 root 的 drive，避免把二者折叠为同一 anchor。 | 不证明 `C:` 在真实 Windows 上如何解析，也不证明 B 的拒绝适合所有调用方。 |
| `root-only` | `\` | A：`rooted-without-drive`，anchor `\`，remainder `""`，`is_absolute=False`；B：`REJECT: rooted-without-drive: partial anchor`。 | A 区分无 drive 的 root、drive root 和普通相对空 remainder；B 拒绝该不完整 anchor，避免隐式选择 drive。 | 未验证当前 drive 根目录、UNC 根或真实文件系统身份；拒绝也不是稳定诊断契约。 |

七个案例中，A 均返回六字段分类；B 在三例返回与 A 完全相同的字典，在四个部分 anchor 案例拒绝。四例分别是两个 `drive-relative` 和两个 `rooted-without-drive` 输入。这只是固定样本内观察，不声称两种策略在全输入域只有这些差异，也不把 A 的返回或 B 的未拒绝解释为 linter 允许。

## 综合结论

在这组输入上，两种策略比较的是**部分 anchor 的上下文缺口由谁处理**：A 保留词法事实并推迟裁决，但要求后续调用方显式处理 `drive-relative` 与 `rooted-without-drive`，不能把 `is_absolute=False` 当成普通相对路径或安全结论；B 在返回前排除这两类结果，避免当前步骤静默猜测上下文，但缩小了可处理输入域，也使后续层失去基于这些分类补全上下文的机会。现有证据不足以替真实调用方选择其中之一，U01 仍未解决，本文不推荐把任何一种直接提升为 Specry 长期架构。

## 限制

- 比较只使用七个符合候选语法的本地合成输入。空串、4096/4097 code point 边界、Unicode 边界、无效夹具、混合斜杠、UNC/device 前缀、dot segment、percent-encoding、保留名和 ADS 均未用于本次两策略比较。
- 三例输出一致只证明这些精确输入上的观察一致，不证明算法等价；四例拒绝也只证明内联 B 的当前分支行为。
- B 只在比较命令中运行，没有独立持久化原型或单元测试。下文完整测试验证现有 A、诊断函数和任务 2.7 边界，不应被描述为 B 的测试覆盖。
- B 的 `ValueError` 文本和 `REJECT:` 前缀只是本次实验标记，不是稳定错误码、字符偏移、结构化诊断或生产错误契约。
- 两种策略均为纯词法处理，不访问文件系统，不读取当前 drive/目录，不验证存在性、权限、符号链接、重解析点、大小写折叠或 Unicode normalization；任何返回或拒绝都不构成仓库边界或安全裁决。
- 本实验没有测量性能、内存或真实项目路径分布，也没有进行 Windows 实机或跨平台文件系统验证。

## 未验证假设

- 假设用 `bool(drive) != bool(root)` 界定“部分 anchor”足以隔离本实验；真实调用方是否采用相同边界尚未验证。
- 假设 A 的调用方会保留并正确处理部分 anchor，或 B 的调用方希望在当前步骤直接拒绝；两种调用链均未集成或验证。
- 缺少 drive/root 之一时，应直接拒绝还是结合显式 `repository_root`、drive 或其他上下文处理，仍是证据基线中的 U01 未决项。
- `is_absolute = (drive 与 root 同时存在)` 仍只是本 Spike 的最小候选分类规则，不应被解释为已批准的 Specry 可移植性政策。
- 假设这七个案例足以暴露本次责任边界差异；它们对真实输入分布和其他 Windows 路径语法的代表性未验证。

## 本地重放与实际结果

从仓库根目录运行以下命令。比较命令只使用 Python 标准库、现有本地夹具和现有策略 A；其中 B 完全定义在内联脚本中。

```sh
python - <<'PY'
import json
from pathlib import Path
import sys

spike_dir = Path("spikes/spike-07-path-linter-portability")
sys.path.insert(0, str(spike_dir / "src"))
from windows_drive_与根目录语义 import classify_windows_drive_path


def reject_partial_anchor(path):
    classification = classify_windows_drive_path(path)
    if bool(classification["drive"]) != bool(classification["root"]):
        raise ValueError(f"{classification['kind']}: partial anchor")
    return classification


fixture_path = spike_dir / "fixtures" / "windows-drive-与根目录语义-valid.json"
with fixture_path.open(encoding="utf-8") as fixture_file:
    cases = json.load(fixture_file)["cases"]

for case in cases:
    preserved = classify_windows_drive_path(case["path"])
    assert preserved == case["expected"]
    try:
        strict = reject_partial_anchor(case["path"])
    except ValueError as error:
        strict = f"REJECT: {error}"
    print(json.dumps({
        "id": case["id"],
        "input": case["path"],
        "preserve": preserved,
        "reject_partial_anchor": strict,
    }, ensure_ascii=False))
PY
```

本次实际运行退出码为 `0`，按夹具顺序输出七行 JSON；每行的 `input`、`preserve` 和 `reject_partial_anchor` 已摘要记录在上表。命令中的断言还确认七个 A 结果均逐字段等于有效夹具的 `expected`。

再运行现有本地测试：

```sh
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次实际结果为 `Ran 28 tests in 0.286s`、`OK`，28 个测试均显示 `ok`。耗时是本次环境观察而非重放时的固定断言；这些测试全部通过不增加上述策略 B 的覆盖范围。
