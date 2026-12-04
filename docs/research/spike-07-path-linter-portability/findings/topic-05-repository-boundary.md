# Topic 05：URL percent escape 仓库根边界组合回归

本文只记录 Spike-07 任务 5.12 的可替换 Phase-0 合成实验。组合入口、处理顺序、判定字段和严格穿越策略都不是已批准的 Specry 架构、生产 API、URL 标准、仓库安全策略或真实文件系统行为。

## 仓库观察与实验契约

- 既有 `decode_url_percent_escapes` 对完整输入执行一次严格 UTF-8 percent decode，拒绝畸形 escape、编码 `/` 与 `\`，但不执行 dot-segment 归一化或仓库边界裁决。
- 既有 `classify_repository_path` 使用 `PurePosixPath.relative_to` 按完整路径段判断根包含关系，再执行 POSIX dot-segment 归一化并检查未匹配的前导 `..`。它不是字符串前缀包含检查。
- 新增入口为 `spikes/spike-07-path-linter-portability/src/topic_05_repository_boundary.py`，命名夹具为 `fixtures/topic-05-repository-boundary.json`，回归测试为 `tests/test_topic_05_repository_boundary.py`。固定合成根为 `/synthetic/work/repo`，七个候选均为本地字符串，不对应真实文件或目录。
- `classify_url_percent_escape_repository_path(repository_root, candidate_path)` 先分别对根和候选执行一次 percent decode，再把结果交给上述 POSIX 词法边界入口。本任务不修改两个被复用的实现。
- 输出沿用 `decision`、`reason` 和 `normalized_relative`。根外候选返回 `reject / outside_repository_root` 且相对路径为 `null`；未匹配前导 `..` 返回 `reject / parent_directory_escape`；其余根内案例返回 `allow / within_repository_root`。先越界再看似重入根的路径仍按本实验的严格穿越历史策略拒绝。

## 合成实验观察

下表由 `test_named_cases_have_clear_allow_and_reject_decisions` 对完整结果字典逐字段精确断言。

| 案例 ID | 解码后的候选路径 | `normalized_relative` | 实际判定 |
| --- | --- | --- | --- |
| `allow-repository-root` | `/synthetic/work/repo/.` | `.` | `allow / within_repository_root` |
| `allow-dot-segments-staying-inside` | `/synthetic/work/repo/docs/./draft/../guide.md` | `docs/guide.md` | `allow / within_repository_root` |
| `allow-similar-prefix-directory-inside-root` | `/synthetic/work/repo/repo-other/./guide.md` | `repo-other/guide.md` | `allow / within_repository_root` |
| `reject-leading-parent-escape` | `/synthetic/work/repo/../outside.md` | `../outside.md` | `reject / parent_directory_escape` |
| `reject-parent-escape-after-normal-segments` | `/synthetic/work/repo/docs/../../outside.md` | `../outside.md` | `reject / parent_directory_escape` |
| `reject-similar-prefix-sibling` | `/synthetic/work/repo-other/secret.md` | `null` | `reject / outside_repository_root` |
| `reject-parent-escape-before-apparent-reentry` | `/synthetic/work/repo/../repo/docs.md` | `../repo/docs.md` | `reject / parent_directory_escape` |

七条原始候选都包含至少一个实际改变字符串的 percent escape。`test_encoded_and_decoded_spellings_have_identical_results` 逐条确认这一输入属性，并断言组合入口与“先独立解码、再直接调用既有边界入口”的完整判定结果相同。专项相似前缀测试还确认 `/synthetic/work/repo%2Dother/secret.md` 及其解码结果都以根字符串开头，同时完整结果为 `reject / outside_repository_root`。因此，根内名为 `repo-other` 的普通目录得到允许，根外相似前缀兄弟目录得到拒绝。七条命名案例中三条允许、四条拒绝，每条的判定、理由和归一化相对路径都有精确预期。

## 实际运行观察

- 改动前基线命令实际报告 `Ran 108 tests in 1.305s` 和 `OK`。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json > /dev/null` 以退出码 `0` 完成。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_05_repository_boundary.py -v` 实际报告 `Ran 3 tests in 0.001s` 和 `OK`。
- 指定完整命令 `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 111 tests in 1.277s` 和 `OK`，列出的 111 项测试全部为 `ok`。本次新增三项专项测试；耗时只是当前环境观察，不是重放断言或性能门槛。
- 所有命令只使用 Python 标准库、本地源码和固定合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 结果只覆盖上述七个合成字符串及一个不含 percent escape 的 POSIX 词法根，不证明真实项目路径分布、完整 URL 或 POSIX 输入域、Windows/UNC 语义以及根自身编码场景。
- 判断是当前 Linux 环境上的纯词法处理，不访问文件系统，不解析符号链接、挂载点、权限或真实目录身份；`allow` 不是文件访问授权或完整安全证明。
- 所有组合案例都能成功解码。本任务没有验证畸形 escape、无效 UTF-8 或编码分隔符与边界诊断的组合，也没有为这些解码失败定义新的 `allow/reject` 结果。
- 组合保持单次解码，不检测或再次解码 `%252E` 等双编码外形文本，不覆盖 Unicode normalization、mixed separator、NUL、重复分隔符或非法路径语义。
- 既有成对比较器与本组合入口仍是不同实验层；本任务没有决定 percent decode、其他规范化和仓库边界检查的长期组合责任。

## 未验证假设

- 假设先执行一次 URL percent escape 解码、再复用 POSIX 根边界入口，足以隔离本任务的回归主题；该处理顺序尚未经过产品决策或真实调用方验证。
- 假设 `allow/reject`、三个 `reason` 值和以 `/` 表示的 `normalized_relative` 足以清楚表达本实验结果；这些字段不是稳定生产诊断契约。
- 假设根外相似前缀应拒绝、根内同名前缀普通目录可允许，以及先越界再重入仍应拒绝，适合作为本次最小回归策略；这些规则均未提升为已批准的仓库安全政策。
- 假设七条合成案例覆盖本任务最小允许/拒绝边界；样本代表性、其他路径语法和长期错误处理方式均未验证。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-05-repository-boundary.json > /dev/null
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_05_repository_boundary.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次观察的通过条件为 JSON 命令退出码 `0`、三项专项测试通过，以及完整套件 `Ran 111 tests`、`OK`；不断言固定耗时。
