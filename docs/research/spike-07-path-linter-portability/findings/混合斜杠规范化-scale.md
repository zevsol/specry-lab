# 混合斜杠规范化：三档规模实验

本文只记录 Spike-07 任务 4.9 的可替换 Phase-0 本地合成实验。基准入口、计数和结果摘要不是已批准的 Specry 架构、生产 API、性能目标、仓库边界策略或混合输入长期处理策略。

## 实验契约

- 基准 `spikes/spike-07-path-linter-portability/benchmarks/bench_混合斜杠规范化.py` 复用 `normalize_mixed_separators`，不修改既有规范化、诊断或成对比较实现。
- 每个规模按索引循环六类本地合成模板：相对混合路径、统一正斜杠、统一反斜杠、Windows drive 混合形态、UNC 混合形态，以及保留 Unicode 与重复正斜杠的混合路径。索引写入文件名以保证同档候选唯一；所有字符串均由模板生成，不读取真实文件系统。
- 每类模板同时固定候选输入和独立预期输出。生成结果时，任一精确输出不符、结果不幂等或输入输出 code point 数不同都会立即使脚本失败。
- 阶梯固定为 10、100、1000 条路径。每档记录规范化总数、六类模板计数、输出发生变化和保持不变的路径数、反斜杠替换数、唯一候选数，以及完整规范化结果规范 JSON 的 SHA-256。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。本任务选择确定性计数，不设置或暗示性能门槛。
- 本次结果保存于 `spikes/spike-07-path-linter-portability/benchmarks/混合斜杠规范化-results.json`，并已用 `python -m json.tool` 验证可解析；重新运行基准的标准输出与该文件逐字节一致。

## 实际观察

从仓库根目录运行本文末尾的基准命令，退出码为 `0`，实际得到：

| 路径数 | 规范化数 | 输出变化 | 输出不变 | 反斜杠替换数 | 唯一路径数 | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 8 | 2 | 13 | 10 | `242b545ae0c3ac20f59e678d97b92e4d70d8d1056f2824995a44138b642b12f0` |
| 100 | 100 | 83 | 17 | 148 | 100 | `10c78e8b12d459d24fa7c66d2186383b1266661f1290294a36908ab33bc9cf31` |
| 1000 | 1000 | 833 | 167 | 1498 | 1000 | `eaf93aa06073bb429826cacedeca7065dd8b7b4b63ef09341f5c1cb232b33c3a` |

按模板声明顺序，六类路径的反斜杠数分别为 1、0、1、2、4、1。10 条规模中前四类各出现 2 次、后两类各出现 1 次；100 条规模中前四类各出现 17 次、后两类各出现 16 次；1000 条规模中前四类各出现 167 次、后两类各出现 166 次。只有统一正斜杠模板保持输出不变，因此三档不变数分别为 2、17、167。每档六类计数之和、变化数与不变数之和、规范化数及唯一候选数均等于该档路径数。

新增 `spikes/spike-07-path-linter-portability/tests/test_bench_混合斜杠规范化.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、唯一路径数、结果摘要字段及两次内存构建报告完全一致。
2. 首轮六类路径的完整规范化结果、各规模连续索引与候选唯一性、输出不含反斜杠及输入输出等长，以及零路径规模返回空计数和空结果列表摘要。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

专项命令实际报告 `Ran 3 tests in 0.061s`、`OK`。完整套件命令实际报告 `Ran 78 tests in 0.861s`、`OK`，78 项测试全部显示 `ok`。这些测试耗时仅是当前环境的一次观察，不是可重复性断言或性能目标。基准与测试只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 本实验只测量确定性计数，没有测量规范化耗时、吞吐量、内存或扩展性；三档规模不构成性能测试，也不能用来设定延迟或吞吐目标。
- 六类循环模板及 10/100/1000 的比例是人工选择的合成分布，不代表真实项目中的路径频率、路径长度、缺陷率或平台分布。
- 所有处理均为纯词法字符串替换，不访问文件系统或网络，不验证 drive/root/UNC anchor、路径存在性、权限、符号链接、重解析点或真实文件身份。真实 POSIX 文件名中的反斜杠可以是普通字符。
- 变化计数、空诊断或 canonical 输出都不是 linter 允许、仓库边界通过或安全授权结论；基准没有组合 percent decoding、Unicode normalization、dot segment 消解或仓库边界检查。
- SHA-256 只用于检测固定生成器与完整规范化结果的变化，不表示路径身份、安全完整性或跨实现等价。
- 独立进程输出一致性只在当前 Linux 工作树和 Python 环境中验证，没有声称已在 Windows 实机、其他 Python 版本、硬件或 locales 下重放。

## 未验证假设

- 假设六类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力以及是否需要更多混合斜杠形态仍未验证。
- 假设固定 10、100、1000 条路径足以为本任务提供可审阅证据；更大规模或不同路径长度是否有必要尚未验证。
- 假设确定性计数、唯一性与完整结果摘要足以支持重放；未来消费者对结果 schema、完整明细输出或摘要算法的需求尚未验证。
- 假设本任务只输出计数而不测量耗时足以避免未经验证的性能结论；是否另行设计具有环境说明和统计方法的性能实验不在本任务范围内。
- 独立归一化与既有成对比较器的 `mixed_separator` 拒绝如何组合仍是证据基线中的 U01；本实验不作长期策略选择。

## 复现命令

从仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_混合斜杠规范化.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_混合斜杠规范化.py > spikes/spike-07-path-linter-portability/benchmarks/混合斜杠规范化-results.json
python -m json.tool spikes/spike-07-path-linter-portability/benchmarks/混合斜杠规范化-results.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_bench_混合斜杠规范化.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

通过条件是 JSON 可解析、至少三档结果中的规范化数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及测试报告 `OK`；不要求固定耗时，也没有性能阈值。
