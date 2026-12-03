# Topic 04：混合斜杠拒绝路径与建议修复安全测试

本文只记录 Spike-07 任务 4.16 的可替换 Phase-0 合成实验。建议结果结构、人工修复动作和测试对照都不是已批准的 Specry 架构、生产 API、自动修复协议或仓库安全策略。

## 仓库观察与实验契约

- 新入口 `spikes/spike-07-path-linter-portability/src/topic_04_safety_suggestions.py` 中的 `classify_mixed_separator_repository_path_with_suggestion` 复用任务 4.12 的 `classify_mixed_separator_repository_path`，不重新实现分隔符规范化、dot-segment 归一化或边界判断。
- 四条命名输入及精确预期位于 `spikes/spike-07-path-linter-portability/fixtures/topic-04-safety-suggestions.json`；测试位于 `spikes/spike-07-path-linter-portability/tests/test_topic_04_safety_suggestions.py`。
- 对拒绝结果，入口保留原始 `candidate`、`decision`、`reason` 和 `normalized_relative`，并增加 `suggestion`。建议的 `kind` 固定为 `manual`，`action` 为 `choose_path_within_repository_root`，`replacement_path` 必须为 `null`；消息要求人工选择根内路径，并明确禁止删除父目录段、改写仓库根目录或仅统一分隔符后自动应用。
- 原型没有自动修复执行入口，也不从拒绝输入构造替代候选路径。所有输入均为同一 POSIX 合成根下的混合斜杠字符串，不创建、读取或修改其对应文件或目录。

## 合成实验观察

| 案例 ID | 被拒绝的候选路径 | 拒绝理由与词法结果 | 仅用于对照的危险改写 |
| --- | --- | --- | --- |
| `reject-leading-parent-escape` | `/synthetic/work/repo\../outside.md` | `parent_directory_escape`；`../outside.md` | `/synthetic/work/repo\outside.md` |
| `reject-parent-escape-after-normal-segments` | `/synthetic/work/repo/docs\../../outside.md` | `parent_directory_escape`；`../outside.md` | `/synthetic/work/repo\outside.md` |
| `reject-parent-escape-before-apparent-reentry` | `/synthetic/work/repo\../repo/docs.md` | `parent_directory_escape`；`../repo/docs.md` | `/synthetic/work/repo\docs.md` |
| `reject-similar-prefix-sibling` | `/synthetic/work/repo-other\secret.md` | `outside_repository_root`；`normalized_relative = null` | `/synthetic/work/repo\secret.md` |

第一项新增测试对四个案例的完整结果字典作精确断言，覆盖原候选、拒绝判定、理由、归一化结果以及人工建议的全部字段。第二项新增测试先确认每条原候选和危险改写都同时包含 `/` 与 `\`，再把危险改写的原始混合写法和全 `/` 规范化写法分别交给原边界检查器；两种写法在该纯词法实验中都得到 `allow`，以此建立“看似安全”的可判定对照。随后测试断言：

1. 原候选经建议入口处理后仍为 `reject`，且返回的 `candidate` 与输入逐字相同。
2. `suggestion.kind` 为 `manual`，`suggestion.replacement_path` 为 `null`。
3. 对完整结果进行确定性 JSON 序列化后，既不包含危险改写的混合斜杠写法，也不包含其全 `/` 规范化写法。

因此，本次合成实验中，建议没有把越界输入自动改写为上述会被检查器允许的根内路径。危险改写的 `allow` 只是当前词法原型中的对照结果，不表示真实文件系统上的安全性。

## 实际运行观察

- 修改前，从仓库根目录运行指定 `unittest` 命令，实际为 `Ran 90 tests in 1.088s`、`OK`。
- 新增四项安全案例和两项测试后，同一命令实际为 `Ran 92 tests in 1.085s`、`OK`，列出的 92 项测试全部为 `ok`。耗时只是本次环境观察，不是可重复性门槛。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-safety-suggestions.json > /dev/null` 以退出码 `0` 完成。
- 实验只使用 Python 标准库、本地源码和固定合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 证据只覆盖四条混合斜杠合成拒绝路径及一个 POSIX 词法根，不证明完整输入域、真实项目分布、POSIX/Windows 标准符合性或所有危险重写算法均被阻止。
- 判断和建议生成均为当前 Linux 环境上的纯词法处理，不访问文件系统，不解析符号链接、重解析点、挂载点、权限或真实目录身份；对照路径的 `allow` 不是访问授权或安全证明。
- 真实 POSIX 文件名中的反斜杠可以是普通字符；本实验只在显式把两种字符都视为分隔符的候选模型内成立，不能把该转换直接当作 POSIX 原生语义。
- 测试只验证原型返回的结果不提供自动替换路径，不验证外部调用方、编辑器或未来自动修复器是否会自行计算并应用危险改写。
- 本任务未验证 Windows drive、UNC、percent-encoding、Unicode normalization、NUL、保留设备名、ADS、大小写折叠或重解析点等输入，也未覆盖 JSON/SARIF 端到端输出。
- 中文人工建议仅验证精确、稳定的合成契约，未验证其用户体验、本地化完整性或真实修复流程效果。

## 未验证假设

- 假设 `kind = manual` 与 `replacement_path = null` 足以表达本实验的“不可自动应用”意图；长期消费者是否需要更正式的机器可读能力约束尚未验证。
- 假设“人工选择仓库根目录内路径”是四类拒绝的可理解建议；实际操作者是否需要更多上下文、诊断位置或交互流程仍未验证。
- 对先越界再看似重入的路径继续沿用任务 4.12 的严格拒绝策略；是否允许这种路径仍是产品决策，不因本测试而成为已批准规则。
- 假设同时检查危险改写的混合与规范化写法足以覆盖本主题的最小安全回归；样本代表性和对其他危险重写算法的发现能力尚未验证。
- 独立规范化器与 Pair 层的 `mixed_separator` 拒绝如何组合仍是未决项；本任务没有作出长期分层或集成决定。

## 复现命令

从仓库根目录运行：

```sh
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/topic-04-safety-suggestions.json > /dev/null
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次通过条件为 JSON 命令退出码 `0`，以及测试汇总 `Ran 92 tests`、`OK`；不断言固定耗时。
