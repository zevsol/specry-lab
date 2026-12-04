# Topic 04：混合斜杠仓库根边界组合回归

本文只记录 Spike-07 任务 4.12 的可替换 Phase-0 合成实验。组合入口、判定字段、处理顺序和严格穿越策略都不是已批准的 Specry 架构、生产 API、仓库安全策略或真实文件系统行为。

## 仓库观察与实验契约

- 既有 `normalize_mixed_separators` 只在候选输入域内把 `\` 替换为 `/`，不作仓库边界裁决。既有 `classify_repository_path` 使用 `PurePosixPath.relative_to` 按完整路径段判断根包含关系，再执行 dot-segment 归一化和未匹配前导 `..` 检查。
- 新增入口为 `spikes/spike-07-path-linter-portability/src/topic_04_repository_boundary.py`，命名夹具为 `fixtures/topic-04-repository-boundary.json`，回归测试为 `tests/test_topic_04_repository_boundary.py`。固定合成根为 `/synthetic/work/repo`，七个候选均为本地字符串，不对应真实文件或目录。
- `classify_mixed_separator_repository_path(repository_root, candidate_path)` 先分别规范化根和候选的分隔符，再把结果交给上述既有 POSIX 词法边界入口。该组合不使用字符串前缀判断包含关系，也不修改两个被复用的实现。
- 输出沿用 `decision`、`reason` 和 `normalized_relative`。根外候选返回 `reject / outside_repository_root` 且相对路径为 `null`；未匹配前导 `..` 返回 `reject / parent_directory_escape`；其余根内案例返回 `allow / within_repository_root`。先越界再看似重入根的路径仍按本实验的严格穿越历史策略拒绝。

## 合成实验观察

下表由 `test_named_cases_have_clear_allow_and_reject_decisions` 对完整结果字典逐字段精确断言。

| 案例 ID | 混合斜杠候选路径 | `normalized_relative` | 实际判定 |
| --- | --- | --- | --- |
| `allow-repository-root` | `/synthetic/work/repo\.` | `.` | `allow / within_repository_root` |
| `allow-dot-segments-staying-inside` | `/synthetic/work/repo\docs/./draft\../guide.md` | `docs/guide.md` | `allow / within_repository_root` |
| `allow-similar-prefix-directory-inside-root` | `/synthetic/work/repo\repo-other/.\guide.md` | `repo-other/guide.md` | `allow / within_repository_root` |
| `reject-leading-parent-escape` | `/synthetic/work/repo\../outside.md` | `../outside.md` | `reject / parent_directory_escape` |
| `reject-parent-escape-after-normal-segments` | `/synthetic/work/repo/docs\../../outside.md` | `../outside.md` | `reject / parent_directory_escape` |
| `reject-similar-prefix-sibling` | `/synthetic/work/repo-other\secret.md` | `null` | `reject / outside_repository_root` |
| `reject-parent-escape-before-apparent-reentry` | `/synthetic/work/repo\../repo/docs.md` | `../repo/docs.md` | `reject / parent_directory_escape` |

七条候选都同时包含 `/` 和 `\`。`test_mixed_and_normalized_spellings_have_identical_results` 逐条确认这一输入属性，并断言混合写法与其全 `/` 规范化写法的完整判定结果相同。专项相似前缀测试还直接断言 `/synthetic/work/repo-other\secret.md` 以根字符串开头，同时完整结果为 `reject / outside_repository_root`。因此，根内名为 `repo-other` 的普通目录得到允许，根外的相似前缀兄弟目录得到拒绝。七条命名案例中三条允许、四条拒绝，每条的判定、理由和归一化相对路径都有精确预期。

## 实际运行观察

- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-repository-boundary.json > /dev/null` 以退出码 `0` 完成。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_04_repository_boundary.py -v` 实际报告 `Ran 3 tests in 0.001s` 和 `OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 85 tests in 0.937s` 和 `OK`，列出的 85 项测试全部为 `ok`。改动前基线为 82 项通过，本次新增三项专项测试；耗时只是本次环境观察，不是重放断言或性能门槛。
- 所有命令只使用 Python 标准库、本地源码和固定合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 结果只覆盖上述七个混合斜杠合成字符串及一个 POSIX 词法根，不证明真实项目路径分布、完整 POSIX 输入域或跨平台语义。真实 POSIX 文件名中的反斜杠可以是普通字符，本实验只在显式把两种字符都视为分隔符的候选模型内成立。
- 判断是当前 Linux 环境上的纯词法处理，不访问文件系统，不解析符号链接、挂载点、权限或真实目录身份；`allow` 不是文件访问授权或完整安全证明。
- 本任务没有扩展 Windows drive、UNC、percent-encoding、Unicode normalization、重复分隔符或非法输入的组合覆盖，也没有验证真实调用方是否接受先规范化再检查边界的顺序。
- 既有成对比较器对单路径混合分隔符采取拒绝策略，而本组合实验先归一化再判定边界。两者仍是不同实验层的候选行为，本任务没有解决其长期组合责任或策略冲突。

## 未验证假设

- 假设先复用混合斜杠规范化、再复用 POSIX 根边界入口，足以隔离本任务的回归主题；该处理顺序尚未经过产品决策或真实调用方验证。
- 假设 `allow/reject`、三个 `reason` 值和以 `/` 表示的 `normalized_relative` 足以清楚表达本实验结果；这些字段不是稳定生产诊断契约。
- 假设根外相似前缀应拒绝、根内同名前缀普通目录可允许，以及先越界再重入仍应拒绝，适合作为本次最小回归策略；这些规则均未提升为已批准的仓库安全政策。
- 假设七条合成案例覆盖本任务最小允许/拒绝边界；样本代表性、其他路径语法和长期错误处理方式均未验证。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-repository-boundary.json > /dev/null
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_04_repository_boundary.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次观察的通过条件为 JSON 命令退出码 `0`、三项专项测试通过，以及完整套件 `Ran 85 tests`、`OK`；不断言固定耗时。
