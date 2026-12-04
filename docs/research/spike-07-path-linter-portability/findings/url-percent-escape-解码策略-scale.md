# URL percent escape 解码策略：三档规模实验

本文只记录 Spike-07 任务 5.9 的可替换 Phase-0 本地合成实验。基准入口、计数和结果摘要不是已批准的 Specry 架构、生产 API、性能目标、URL 标准或仓库安全策略。

## 实验契约

- 基准 `spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py` 复用 `decode_url_percent_escapes`，不修改既有解码、诊断或策略比较实现。每个候选还经 `diagnose_url_percent_escape_path` 检查，精确输出不符或出现任何诊断都会立即使脚本失败。
- 每个规模按索引循环六类本地合成模板：双字节 UTF-8、ASCII 空格与字面 `+`、无 escape 的 Unicode、仅解码的 dot segment、双编码分隔符的一次解码，以及非 BMP 字符与组合序列。索引写入文件名以保证同档候选唯一；所有字符串均由模板生成，不读取真实文件系统。
- 阶梯固定为 10、100、1000 条路径。每档记录解码总数、六类模板计数、输出发生变化和保持不变的路径数、输入 percent escape 数、唯一候选数，以及完整解码结果规范 JSON 的 SHA-256。`percent_escape_count` 按候选中的 `%` 计数；生成器中的每个 `%` 都属于已由解码器接受的 `%HH`。
- 脚本只检查单次解码，不把输出再次送入解码器，也不断言幂等。双编码模板的一次解码结果仍为 `%2F` 外形文本，再次解码会适用既有编码分隔符拒绝规则。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。本任务选择确定性计数，不设置或暗示性能门槛。
- 本次结果保存于 `spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json`，并已用 `python -m json.tool` 验证可解析；重新运行基准的标准输出与该文件逐字节一致。

## 观察结果

从仓库根目录运行本文末尾的基准命令，退出码为 `0`，实际得到：

| 路径数 | 解码数 | 输出变化 | 输出不变 | 输入 percent escape 数 | 唯一路径数 | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 8 | 2 | 17 | 10 | `26a5e146ce0da538d969e5cffe483e17c33840a2e73218fd93d58841aaca2706` |
| 100 | 100 | 83 | 17 | 197 | 100 | `026e2e895adf24c64fae45e56c112f219a6f639027bf7d5e98e836360a025ce8` |
| 1000 | 1000 | 833 | 167 | 1997 | 1000 | `02cf4d7f6920aa55ef05a9307f25d50cfbe3c49522843d5fd39360b82edf9ff2` |

按模板声明顺序，六类路径的 percent escape 数分别为 2、1、0、2、1、6。10 条规模中前四类各出现 2 次、后两类各出现 1 次；100 条规模中前四类各出现 17 次、后两类各出现 16 次；1000 条规模中前四类各出现 167 次、后两类各出现 166 次。只有无 escape 的 Unicode 模板保持输出不变，因此三档不变数分别为 2、17、167。每档六类计数之和、变化数与不变数之和、解码数及唯一候选数均等于该档路径数。

新增 `spikes/spike-07-path-linter-portability/tests/test_bench_url_percent_escape_解码策略.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、唯一路径数、结果摘要字段及两次内存构建报告完全一致。
2. 首轮六类路径的完整单次解码结果、各规模连续索引与候选唯一性，以及零路径规模返回空计数和空结果列表摘要。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

专项命令实际报告 `Ran 3 tests in 0.122s`、`OK`。完整套件命令实际报告 `Ran 104 tests in 1.218s`、`OK`，104 项测试全部显示 `ok`。这些测试耗时仅是当前环境的一次观察，不是可重复性断言或性能目标。基准与测试只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 本实验只测量确定性计数，没有测量解码耗时、吞吐量、内存或扩展性；三档规模不构成性能测试，也不能用来设定延迟或吞吐目标。
- 六类循环模板及 10/100/1000 的比例是人工选择的合成分布，不代表真实项目中的路径频率、路径长度、escape 密度、缺陷率或 Unicode 分布。
- 所有处理均为纯词法字符串操作，不访问文件系统或网络，不验证 URL scheme、authority、query、fragment、路径存在性、权限或真实文件身份，也不采用 form encoding 的 `+` 转空格规则。
- 解码所得 `..`、残余 `%2F` 外形文本、变化计数和空诊断都不是 linter 允许、仓库边界通过或安全授权结论；基准没有执行双编码检测、Unicode normalization、dot segment 消解、mixed-separator 处理或仓库边界检查。
- SHA-256 只用于检测固定生成器与完整解码结果的变化，不表示路径身份、安全完整性或跨实现等价。
- 独立进程输出一致性只在当前 Linux 工作树和 Python 环境中验证，没有声称已在 Windows 实机、其他 Python 版本、硬件或 locales 下重放。

## 未验证假设

- 假设六类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力以及是否需要更多合法或拒绝输入形态仍未验证。
- 假设固定 10、100、1000 条路径足以为本任务提供可审阅证据；更大规模、不同路径长度或接近 4096 code point 实验上限的输入是否有必要尚未验证。
- 假设确定性计数、唯一性与完整结果摘要足以支持重放；未来消费者对结果 schema、完整明细输出或摘要算法的需求尚未验证。
- 假设本任务只输出计数而不测量耗时足以避免未经验证的性能结论；是否另行设计具有环境说明和统计方法的性能实验不在本任务范围内。
- 单次解码后残余 `%HH` 外形文本是否需要独立检测层仍是证据基线中的 U01；本实验不作长期策略选择，也不验证各路径处理层的组合顺序。

## 复现命令

从仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_url_percent_escape_解码策略.py > spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json
python -m json.tool spikes/spike-07-path-linter-portability/benchmarks/url-percent-escape-解码策略-results.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_bench_url_percent_escape_解码策略.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

通过条件是 JSON 可解析、至少三档结果中的解码数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及测试报告 `OK`；不要求固定耗时，也没有性能阈值。
