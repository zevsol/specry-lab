# Topic 01：仓库根边界组合回归

本文只记录 Spike-07 任务 1.12 的可替换 Phase-0 合成实验。组合入口、判定字段和拒绝理由都不是已批准的 Specry 架构、生产 API 或仓库安全策略，也不解决长期边界责任归属。

## 合成实验契约

实验源码为 `spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py`，命名输入位于 `spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json`，回归测试位于 `spikes/spike-07-path-linter-portability/tests/test_topic_01_repository_boundary.py`。固定合成仓库根为 `/synthetic/work/repo`，候选输入均为绝对 POSIX 字符串；没有创建或读取这些路径对应的真实文件。

`classify_repository_path(repository_root, candidate_path)` 按以下顺序组合现有 dot-segment 原型与边界判断：

1. 使用 `PurePosixPath.relative_to` 按完整路径段取得候选相对根的词法输入；候选不在根的词法子树中时返回 `decision = reject`、`reason = outside_repository_root`，不使用字符串前缀作为包含判断。
2. 对相对输入调用既有 `normalize_posix_dot_segments`，删除 `.` 并抵消可匹配的普通段与 `..`。
3. 归一化结果等于 `..` 或以 `../` 开头时返回 `decision = reject`、`reason = parent_directory_escape`；否则返回 `decision = allow`、`reason = within_repository_root`。
4. 每次结果都包含 `normalized_relative`。相似前缀兄弟目录无法取得根内相对输入，因此该字段为 `null`；其他案例保留实际词法结果，便于区分“归一化得到什么”与“边界是否允许”。

本实验采用严格的穿越历史策略：候选必须先位于根的词法子树内，并且从根开始的相对输入不得含未匹配前导 `..`。因此 `repo/../repo/docs.md` 即使最终文本可能重新指向根内，也在本实验中被拒绝。

## 合成案例与观察结果

下表的判定由回归测试逐字段精确断言；测试通过表示实现输出与表中完整字典一致。

| 案例 ID | 候选路径 | `normalized_relative` | 判定与理由 |
| --- | --- | --- | --- |
| `allow-repository-root` | `/synthetic/work/repo/.` | `.` | `allow / within_repository_root`：恰好位于仓库根。 |
| `allow-dot-segments-staying-inside` | `/synthetic/work/repo/docs/./draft/../guide.md` | `docs/guide.md` | `allow / within_repository_root`：`.` 与可抵消的 `draft/..` 不越过根。 |
| `allow-similar-prefix-directory-inside-root` | `/synthetic/work/repo/repo-other/./guide.md` | `repo-other/guide.md` | `allow / within_repository_root`：`repo-other` 是根内普通目录名，不与根名混淆。 |
| `reject-leading-parent-escape` | `/synthetic/work/repo/../outside.md` | `../outside.md` | `reject / parent_directory_escape`：首个父目录段就越过根。 |
| `reject-parent-escape-after-normal-segments` | `/synthetic/work/repo/docs/../../outside.md` | `../outside.md` | `reject / parent_directory_escape`：`docs/..` 抵消后仍有未匹配的 `..`。 |
| `reject-similar-prefix-sibling` | `/synthetic/work/repo-other/secret.md` | `null` | `reject / outside_repository_root`：`repo-other` 是兄弟目录，不是 `repo` 的子目录。 |
| `reject-parent-escape-before-apparent-reentry` | `/synthetic/work/repo/../repo/docs.md` | `../repo/docs.md` | `reject / parent_directory_escape`：严格策略拒绝先越界再看似重入，而不是只看最终文本位置。 |

专项相似前缀测试还直接断言 `/synthetic/work/repo-other/secret.md`.startswith(`/synthetic/work/repo`) 为真，同时边界结果为拒绝。这一对照防止把字符串前缀相等误当成路径段包含关系。

## 实际运行观察

- 修改前，从仓库根目录运行指定 `unittest` 命令，实际为 `Ran 11 tests`、`OK`。
- 新增组合入口、七条命名案例和两项回归测试后，同一命令实际为 `Ran 13 tests in 0.098s`、`OK`；列出的 13 项测试全部为 `ok`。耗时只是本次环境观察，不是重放断言。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json > /dev/null` 以退出码 `0` 完成。
- 实验只使用 Python 标准库、本地源码和固定合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 结果只覆盖上述七个绝对 POSIX 合成字符串，不证明真实项目路径分布、完整输入域或 POSIX 标准符合性。
- 判断是纯词法处理，不访问文件系统，不解析符号链接、挂载点、权限或实际目录身份；允许结果不是文件访问授权或完整安全证明。
- 本任务没有验证 Windows drive、UNC、mixed separator、percent-encoding、Unicode normalization、大小写折叠、NUL、重复 `/` 或末尾 `/`。
- `PurePosixPath` 与现有归一化器的组合只在本实验输入上得到测试；既有空串、长度上限和独立诊断函数并未整合成统一生产入口。
- 两项新增测试及全套通过不表示其他主题或后续端到端 linter 已验证。

## 未验证假设

- 假设“先要求候选位于根的词法子树，再拒绝未匹配前导 `..`”适合作为本次严格回归策略；只检查最终位置是否更合理、是否允许越界后重入，仍未经过产品决策或调用方验证。
- 假设 `allow/reject`、三个 `reason` 值和 `normalized_relative` 足以清楚表达本实验结果；这些字段不是稳定生产诊断契约。
- 假设 `PurePosixPath.relative_to` 的完整段比较足以隔离本次相似前缀问题；其他路径语法和真实文件系统身份尚未验证。
- 假设七条合成案例能覆盖本任务所需最小回归边界；样本代表性、调用方需求和长期错误处理方式均未验证。
- 证据基线中的 U01 尚未被本实验提升为架构决定；本文件只记录一种可替换的组合策略及其实测行为。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

当前工作树的通过条件为 JSON 命令退出码 `0`，以及测试汇总 `Ran 13 tests`、`OK`；不断言固定耗时。
