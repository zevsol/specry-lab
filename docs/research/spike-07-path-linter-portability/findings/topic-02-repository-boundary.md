# Topic 02：Windows 仓库根边界组合回归

本文只记录 Spike-07 任务 2.12 的可替换 Phase-0 合成实验。组合入口、判定字段、拒绝理由和严格穿越策略都不是已批准的 Specry 架构、生产 API、仓库安全策略或真实 Windows 文件系统行为。

## 仓库观察与实验契约

- 既有 `classify_windows_drive_path` 只分类 drive/root，不返回仓库边界决定；既有 Topic 01 根边界入口使用 `PurePosixPath`，不能作为 Windows drive/root 输入的裁决证据。
- 新增入口为 `spikes/spike-07-path-linter-portability/src/topic_02_repository_boundary.py`，命名夹具为 `fixtures/topic-02-repository-boundary.json`，回归测试为 `tests/test_topic_02_repository_boundary.py`。固定合成根为 `C:\synthetic\work\repo`，七个候选均为同一 drive 的 drive-absolute 字符串；没有创建或读取对应的真实文件。
- `classify_windows_repository_path(repository_root, candidate_path)` 先以 `PureWindowsPath.relative_to` 按完整路径段取得根内相对输入。无法取得时返回 `reject / outside_repository_root`，且 `normalized_relative = null`，不使用字符串前缀判断包含关系。
- 对根内相对输入复用既有 dot-segment 归一化器，再把分隔符恢复为 `\`。结果为 `..` 或以 `..\` 开头时返回 `reject / parent_directory_escape`；否则返回 `allow / within_repository_root`。除相似前缀兄弟目录外，结果保留归一化后的相对路径。
- 本实验采用严格穿越历史策略：先出现未匹配 `..` 再看似重入根的路径仍被拒绝，不只按最终文本位置放行。

## 合成实验观察

下表由 `test_named_cases_have_clear_allow_and_reject_decisions` 对完整结果字典逐字段精确断言。

| 案例 ID | 候选路径 | `normalized_relative` | 实际判定 |
| --- | --- | --- | --- |
| `allow-repository-root` | `C:\synthetic\work\repo\.` | `.` | `allow / within_repository_root` |
| `allow-dot-segments-staying-inside` | `C:\synthetic\work\repo\docs\.\draft\..\guide.md` | `docs\guide.md` | `allow / within_repository_root` |
| `allow-similar-prefix-directory-inside-root` | `C:\synthetic\work\repo\repo-other\.\guide.md` | `repo-other\guide.md` | `allow / within_repository_root` |
| `reject-leading-parent-escape` | `C:\synthetic\work\repo\..\outside.md` | `..\outside.md` | `reject / parent_directory_escape` |
| `reject-parent-escape-after-normal-segments` | `C:\synthetic\work\repo\docs\..\..\outside.md` | `..\outside.md` | `reject / parent_directory_escape` |
| `reject-similar-prefix-sibling` | `C:\synthetic\work\repo-other\secret.md` | `null` | `reject / outside_repository_root` |
| `reject-parent-escape-before-apparent-reentry` | `C:\synthetic\work\repo\..\repo\docs.md` | `..\repo\docs.md` | `reject / parent_directory_escape` |

专项相似前缀测试还直接断言候选字符串以根字符串开头，同时完整结果为 `reject / outside_repository_root`。因此，根内名为 `repo-other` 的普通目录得到允许，而根外的 `repo-other` 兄弟目录得到拒绝，两者没有混淆。

## 实际运行观察

- 修改前，从仓库根目录运行指定 `unittest` 命令，实际为 `Ran 35 tests in 0.481s`、`OK`。
- 新增入口、七条命名案例和两项回归测试后，聚焦命令实际为 `Ran 2 tests in 0.001s`、`OK`。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json > /dev/null` 以退出码 `0` 完成。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际为 `Ran 37 tests in 0.480s`、`OK`，列出的 37 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 所有命令只使用 Python 标准库、本地源码和固定合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 结果只覆盖上述七个同一 `C:` drive 的 drive-absolute 合成字符串，不证明真实项目路径分布、完整 Windows 输入域或 Windows 标准符合性。
- 本任务没有测试 drive 不匹配、drive-relative、有 root 无 drive、普通相对路径、drive 或目录名大小写差异，因此不能把这些输入的边界行为描述为已验证。
- 判断是当前 Linux 环境上的纯词法处理，不访问 Windows 实机或文件系统，不读取当前 drive/目录，不解析符号链接、重解析点、挂载点、短文件名或真实目录身份；`allow` 不是文件访问授权或完整安全证明。
- UNC/device 前缀、mixed separator、重复分隔符、末尾分隔符、percent-encoding、Unicode normalization、NUL、保留设备名和 ADS 均不在本实验范围内。
- `PureWindowsPath.relative_to` 与既有 POSIX dot-segment 归一化器的组合只覆盖本任务输入；既有分类器的独立诊断、长度上限和其他输入约束没有整合成统一生产入口。

## 未验证假设

- 假设“先要求候选位于根的词法子树，再拒绝未匹配前导 `..`”适合作为本次严格回归策略；是否允许越界后重入仍未经过产品决策或真实调用方验证。
- 假设 `allow/reject`、三个 `reason` 值和以反斜杠表示的 `normalized_relative` 足以清楚表达本实验结果；这些字段不是稳定生产诊断契约。
- 假设先转换为 POSIX 分段形式、归一化后再恢复反斜杠足以隔离本次 dot-segment 案例；其对其他 Windows 语法的适用性尚未验证。
- 假设七条合成案例覆盖本任务最小允许/拒绝边界；样本代表性、调用方需求和长期错误处理方式均未验证。
- 本实验没有解决证据基线中的 U01，也没有把探索性规则提升为已批准的 Specry 架构。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-02-repository-boundary.json > /dev/null
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_02_repository_boundary.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次观察的通过条件为 JSON 命令退出码 `0`、两项专项测试通过，以及完整套件 `Ran 37 tests`、`OK`；不断言固定耗时。
