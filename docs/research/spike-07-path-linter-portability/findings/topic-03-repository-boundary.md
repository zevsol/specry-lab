# Topic 03：UNC 仓库根边界组合回归

本文只记录 Spike-07 任务 3.12 的可替换 Phase-0 合成实验。组合入口、判定字段、拒绝理由和严格穿越策略都不是已批准的 Specry 架构、生产 API、仓库安全策略、真实 Windows 文件系统行为或网络共享政策。

## 仓库观察与实验契约

- 既有 `recognize_unc_path` 只拆分 server、share 和 remainder，不返回仓库边界决定；其原始有效输入契约排除 dot segment。本任务不修改该识别器，也不把含 `.` 或 `..` 的边界案例描述为已通过原始有效输入验证。
- 新增入口为 `spikes/spike-07-path-linter-portability/src/topic_03_repository_boundary.py`，命名夹具为 `fixtures/topic-03-repository-boundary.json`，回归测试为 `tests/test_topic_03_repository_boundary.py`。固定合成根为 `\\server\share\synthetic\work\repo`，七个候选均为同一 UNC server/share 下的字符串；没有创建或读取对应的真实文件或网络共享。
- `classify_unc_repository_path(repository_root, candidate_path)` 先以 `PureWindowsPath.relative_to` 按 UNC anchor 和完整路径段取得根内相对输入。无法取得时返回 `reject / outside_repository_root`，且 `normalized_relative = null`，不使用字符串前缀判断包含关系。
- 对根内相对输入复用既有 POSIX dot-segment 归一化器，再把分隔符恢复为 `\`。结果为 `..` 或以 `..\` 开头时返回 `reject / parent_directory_escape`；否则返回 `allow / within_repository_root`。除根外输入外，结果保留归一化后的相对路径。
- 本实验采用严格穿越历史策略：先出现未匹配 `..` 再看似重入根的路径仍被拒绝，不只按最终文本位置放行。
- 专项 anchor 测试精确断言合成根的 `anchor == "\\\\server\\share\\"`（Python 字符串记法），且 `parts` 将 server/share anchor 与后续 `synthetic`、`work`、`repo` 段分开。

## 合成实验观察

下表由 `test_named_cases_have_clear_allow_and_reject_decisions` 对完整结果字典逐字段精确断言。表中路径按普通文本显示，开头的 `\\` 表示两个实际反斜杠。

| 案例 ID | 候选路径 | `normalized_relative` | 实际判定 |
| --- | --- | --- | --- |
| `allow-repository-root` | `\\server\share\synthetic\work\repo\.` | `.` | `allow / within_repository_root` |
| `allow-dot-segments-staying-inside` | `\\server\share\synthetic\work\repo\docs\.\draft\..\guide.md` | `docs\guide.md` | `allow / within_repository_root` |
| `allow-similar-prefix-directory-inside-root` | `\\server\share\synthetic\work\repo\repo-other\.\guide.md` | `repo-other\guide.md` | `allow / within_repository_root` |
| `reject-leading-parent-escape` | `\\server\share\synthetic\work\repo\..\outside.md` | `..\outside.md` | `reject / parent_directory_escape` |
| `reject-parent-escape-after-normal-segments` | `\\server\share\synthetic\work\repo\docs\..\..\outside.md` | `..\outside.md` | `reject / parent_directory_escape` |
| `reject-similar-prefix-sibling` | `\\server\share\synthetic\work\repo-other\secret.md` | `null` | `reject / outside_repository_root` |
| `reject-parent-escape-before-apparent-reentry` | `\\server\share\synthetic\work\repo\..\repo\docs.md` | `..\repo\docs.md` | `reject / parent_directory_escape` |

专项相似前缀测试还直接断言候选字符串以根字符串开头，同时完整结果为 `reject / outside_repository_root`。因此，根内名为 `repo-other` 的普通目录得到允许，而根外的 `repo-other` 兄弟目录得到拒绝，两者没有混淆。七条命名案例中三条允许、四条拒绝，每条的判定、理由和归一化相对路径都有精确预期。

## 实际运行观察

- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json > /dev/null` 以退出码 `0` 完成。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_03_repository_boundary.py -v` 实际报告 `Ran 3 tests in 0.001s` 和 `OK`。三项测试分别检查七条命名案例的完整允许/拒绝结果、UNC server/share anchor 的保留，以及相似字符串前缀兄弟目录的明确拒绝。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 62 tests in 0.655s` 和 `OK`，列出的 62 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言或性能门槛。
- 所有命令只使用 Python 标准库、本地源码和固定合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 结果只覆盖上述七个使用同一 `\\server\share` anchor 的合成字符串，不证明真实项目路径分布、完整 UNC 输入域、Windows 标准符合性或 SMB 行为。
- 本任务没有测试不同 server、不同 share、server/share 或目录名大小写差异，因此不能把这些输入的边界行为描述为已验证，也没有解决证据基线中 UNC anchor 等价责任的所有未决项。
- 判断是当前 Linux 环境上的纯词法处理，不访问 Windows 实机、文件系统或网络，不解析 DNS/NetBIOS 名称、SMB 连接、凭据、权限、符号链接、重解析点、挂载点、短文件名或真实目录身份；`allow` 不是文件访问授权或完整安全证明。
- 普通 Windows drive、drive-relative、有 root 无 drive、普通相对路径、device/extended UNC、正斜杠、mixed separator、重复或末尾分隔符、percent-encoding、Unicode normalization、NUL、保留设备名和 ADS 均不在本实验范围内。
- `PureWindowsPath.relative_to` 与既有 POSIX dot-segment 归一化器的组合只覆盖本任务输入；既有 UNC 识别器的独立诊断、长度上限和其他输入约束没有整合成统一生产入口。

## 未验证假设

- 假设“显式允许候选与仓库根共享同一 UNC server/share anchor”适合作为本次实验策略；后续 linter 是否应直接拒绝 UNC 根仍未经过产品决策或真实调用方验证。
- 假设“先要求候选位于根的词法子树，再拒绝未匹配前导 `..`”适合作为本次严格回归策略；是否允许越界后重入仍未决定。
- 假设 `allow/reject`、三个 `reason` 值和以反斜杠表示的 `normalized_relative` 足以清楚表达本实验结果；这些字段不是稳定生产诊断契约。
- 假设先转换为 POSIX 分段形式、归一化后再恢复反斜杠足以隔离本次 UNC dot-segment 案例；其对其他 UNC 或 Windows 语法的适用性尚未验证。
- 假设七条合成案例覆盖本任务最小允许/拒绝边界；样本代表性、调用方需求和长期错误处理方式均未验证。本实验没有把探索性规则提升为已批准的 Specry 架构。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json > /dev/null
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_03_repository_boundary.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次观察的通过条件为 JSON 命令退出码 `0`、三项专项测试通过，以及完整套件 `Ran 62 tests`、`OK`；不断言固定耗时。
