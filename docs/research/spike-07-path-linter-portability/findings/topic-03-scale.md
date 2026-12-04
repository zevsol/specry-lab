# Topic 03：10、100、1000 路径规模基准

本文只记录 Spike-07 任务 3.15 的可替换 Phase-0 合成实验。基准入口、结果字段和计数不是已批准的 Specry 架构、生产 API、性能目标、仓库安全策略或网络共享政策。

## 实验契约与仓库来源

- 基准位于 `spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py`，复用 `spikes/spike-07-path-linter-portability/src/topic_03_repository_boundary.py` 中的 `classify_unc_repository_path`；本任务没有修改该实现。
- 既有 UNC 仓库根边界契约及七个命名案例见 `spikes/spike-07-path-linter-portability/fixtures/topic-03-repository-boundary.json`。固定合成根为 `\\server\share\synthetic\work\repo`，不访问对应文件或网络共享。
- 每个规模按索引循环生成四类唯一候选字符串：根内普通路径、根内含可抵消 dot segment 的路径、父目录逃逸路径、相似前缀兄弟目录路径。
- 每条 linter 结果保留索引、类别、候选路径、判定、理由和归一化相对路径。基准聚合 `decision_counts` 与 `reason_counts`，并对排序键后的紧凑 JSON 完整结果计算 `results_sha256`，以发现计数相同但详细结果不同的情况。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。规模固定为 10、100、1000 个路径，不设置性能门槛。

## 实际观察

从仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/topic-03-scale.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -p 'test_topic_03_scale.py' -v
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次直接运行基准以退出码 `0` 完成，得到以下机器可读计数：

| 路径数 | linter 结果数 | `allow` | `reject` | `within_repository_root` | `parent_directory_escape` | `outside_repository_root` | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 6 | 4 | 6 | 2 | 2 | `928fe9c11de534e03754da2e991a2212868de2c8a692dd786c46e6d297bf64ee` |
| 100 | 100 | 50 | 50 | 50 | 25 | 25 | `3d16f35c7a8e446956689990edcd950e079a5b8ebc500e77e5a812dcd5346f05` |
| 1000 | 1000 | 500 | 500 | 500 | 250 | 250 | `6c6b6eac0be82e6416dd36d778947c96ba12261534234a061a95884da6d96f30` |

10 条案例不能整除四类模式，因此得到 6 条允许、4 条拒绝；100 和 1000 均完整循环四类模式。每项判定计数和理由计数分别加总到对应路径数。

新增 `spikes/spike-07-path-linter-portability/tests/test_topic_03_scale.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、结果摘要及两次内存构建的报告完全相同。
2. 首轮四类 UNC 路径的完整 linter 结果、每个规模的结果数量、连续索引和候选路径唯一性，以及零路径规模的空结果与空计数。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

本次专项测试实际报告 `Ran 3 tests in 0.157s`、`OK`；完整套件实际报告 `Ran 67 tests in 0.816s`、`OK`，列出的 67 项测试全部为 `ok`。耗时只是当前环境的一次观察，不属于可重复性断言。实验只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 计数可重复仅表示当前固定生成器和当前候选 linter 在本地重复执行得到相同结果，不证明真实项目分布、性能、扩展性或跨平台文件系统行为。
- 四类循环模板及 10/100/1000 的比例是人工选择的合成分布，不代表真实项目中的 UNC 输入频率、允许/拒绝比例或缺陷率。
- 本基准只覆盖同一 `\\server\share` anchor 下的 UNC 根边界组合入口，不是统一生产 linter；它没有整合独立 UNC 识别诊断，也没有覆盖不同 server/share、device/extended UNC、percent-encoding、Unicode normalization、mixed separator、NUL、符号链接或重解析点。
- 当前运行环境为 Linux，`PureWindowsPath` 实验是纯词法处理，不访问 Windows 实机、文件系统或 SMB 服务，不验证共享资源存在性、权限或真实文件身份；`allow` 不是访问授权或安全证明。
- CLI 输出聚合计数和完整结果摘要，不直接输出最多 1000 条详细结果；详细结果由 `generate_linter_results` 生成并参与计数和摘要。SHA-256 只用于本实验变化检测，不是外部结果格式标准。
- 测试验证了当前工作树中的重复进程输出，没有声称已在其他操作系统、Python 版本或硬件上重放。

## 未验证假设

- 假设四类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力和是否应加入其他 UNC 路径类别仍未验证。
- 假设判定/原因计数与完整结果摘要足以为审阅者提供可重复证据；未来消费者对结果 schema、详细明细输出或摘要算法的需求尚未验证。
- 假设不包含耗时和运行环境元数据更适合作为本任务的确定性输出；是否需要单独的非确定性性能基准不在本任务范围内。
- 假设当前 UNC 根边界函数是本任务合适的复用入口；长期 linter 应如何组合 UNC 识别、诊断、规范化和仓库边界仍待独立决策。

## 复现判定

重复运行上述基准和测试命令。通过条件是 JSON 可解析、三档结果数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及完整套件报告 `OK`；不要求固定耗时。
