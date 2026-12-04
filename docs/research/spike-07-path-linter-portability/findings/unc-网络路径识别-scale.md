# UNC 网络路径识别：三档规模实验

本文只记录 Spike-07 任务 3.9 的可替换 Phase-0 合成实验。基准入口、计数和结果摘要不是已批准的 Specry 架构、生产 API、性能目标、仓库边界策略或网络安全策略。

## 实验契约

- 基准 `spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py` 复用 `recognize_unc_path`，不修改既有识别或诊断实现。每个候选还经 `diagnose_unc_path` 检查，出现任何诊断或无法由 `anchor` 与 `remainder` 精确重建时立即失败。
- 每个规模按索引循环四类本地合成模板：share 根、ASCII remainder、保留大小写与 Unicode 的 remainder、带连字符和点号的 anchor。索引写入路径以保证同档候选唯一；字符串不指向真实主机或共享资源。
- 阶梯固定为 10、100、1000 条路径。每档记录识别总数、四种模板计数、两种 `kind` 计数、`is_absolute=True` 数量、非空 remainder 数量、唯一候选数量，以及完整识别结果规范 JSON 的 SHA-256。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。本任务选择确定性计数，不设置或暗示性能门槛。
- 本次结果保存于 `spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json`，并已用 `python -m json.tool` 验证可解析。

## 实际观察

从仓库根目录运行本文末尾的基准命令，退出码为 `0`，实际得到：

| 路径数 | 识别数 | share 根 | 含 remainder 的 `unc-path` | `is_absolute=True` | 唯一路径数 | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 3 | 7 | 10 | 10 | `aed1950382658a5d578ab397db70f93ab957be969b3ab446e2583f418064283d` |
| 100 | 100 | 25 | 75 | 100 | 100 | `5d9ce289158eca8d8d868bcccc628c88e44c935bc545a954427c687f5b504cd5` |
| 1000 | 1000 | 250 | 750 | 1000 | 1000 | `5c542dc929368a2a0aea881b40e739af35ba415325f729dbd49e4011849e3ef8` |

四种模板在 10 条规模中的计数依次为 3、3、2、2，在 100 条规模中各为 25，在 1000 条规模中各为 250。每档 `family_counts` 与 `kind_counts` 各自的总和均等于该档路径数；非空 remainder 数量与 `unc-path` 数量一致，所有结果在当前候选模型中均为 `is_absolute=True`。

新增 `spikes/spike-07-path-linter-portability/tests/test_bench_unc_网络路径识别.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、唯一路径数、结果摘要字段及两次内存构建报告完全一致。
2. 首轮四类路径的完整六字段识别结果、各规模的连续索引与精确重建，以及零路径规模返回空计数和空结果列表摘要。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

专项命令实际报告 `Ran 3 tests in 0.106s`、`OK`。完整套件命令实际报告 `Ran 55 tests in 0.784s`、`OK`，55 项测试全部显示 `ok`。这些测试耗时仅是当前环境的一次观察，不是可重复性断言或性能目标。基准与测试只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 本实验只测量确定性计数，没有测量识别耗时、吞吐量、内存或扩展性；三档规模不构成性能测试，也不能用来设定延迟或吞吐目标。
- 四类循环模板及 10/100/1000 的比例是人工选择的合成分布，不代表真实项目中的 UNC 输入频率、路径长度、缺陷率或服务器/共享资源分布。
- 所有处理均为纯词法字符串操作，不访问文件系统或网络，不验证 DNS/NetBIOS 名称、SMB 连接、共享资源存在性、权限、符号链接、重解析点或真实文件身份。
- `is_absolute=True`、空诊断列表及识别计数都不是 linter 允许、仓库边界通过或安全授权结论；当前诊断仍有既有研究中列出的输入域覆盖限制。
- SHA-256 只用于检测固定生成器与完整识别结果的变化，不表示路径身份、安全完整性或跨实现等价。
- 独立进程输出一致性只在当前 Linux 工作树和 Python 环境中验证，没有声称已在 Windows 实机、其他 Python 版本、硬件或 locales 下重放。

## 未验证假设

- 假设四类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力以及是否需要更多 UNC 形态仍未验证。
- 假设固定 10、100、1000 条路径足以为本任务提供可审阅证据；更大规模或不同路径长度是否有必要尚未验证。
- 假设分类计数、唯一性与完整结果摘要足以支持重放；未来消费者对结果 schema、完整明细输出或摘要算法的需求尚未验证。
- 假设本任务只输出计数而不测量耗时足以避免未经验证的性能结论；是否另行设计具有环境说明和统计方法的性能实验不在本任务范围内。
- 假设复用当前识别与诊断函数适合隔离本主题；长期 linter 如何组合 UNC 识别、诊断、anchor 等价和仓库边界仍待独立决策。

## 复现命令

从仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_unc_网络路径识别.py > spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json
python -m json.tool spikes/spike-07-path-linter-portability/benchmarks/unc-网络路径识别-results.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_bench_unc_网络路径识别.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

通过条件是 JSON 可解析、至少三档结果中的识别数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及测试报告 `OK`；不要求固定耗时，也没有性能阈值。
