# Topic 01：10、100、1000 路径规模基准

本文只记录 Spike-07 任务 1.15 的可替换 Phase-0 合成实验。基准入口、结果字段和计数不是已批准的 Specry 架构、生产 API、性能目标或仓库安全策略。

## 实验契约与仓库来源

- 基准位于 `spikes/spike-07-path-linter-portability/benchmarks/topic-01-scale.py`，调用既有 `spikes/spike-07-path-linter-portability/src/topic_01_repository_boundary.py` 中的 `classify_repository_path`。
- 既有仓库根边界契约及七个命名案例见 `spikes/spike-07-path-linter-portability/fixtures/topic-01-repository-boundary.json`；本任务不修改该实现或夹具。
- 每个规模按索引循环生成四类唯一候选字符串：根内普通路径、根内含可抵消 dot segment 的路径、父目录逃逸路径、相似前缀兄弟目录路径。固定合成根为 `/synthetic/work/repo`，不访问对应文件。
- 每条 linter 结果保留索引、类别、候选路径、判定、理由和归一化相对路径。基准聚合 `decision_counts` 与 `reason_counts`，并对排序键后的紧凑 JSON 完整结果计算 `results_sha256`，以便发现计数相同但详细结果不同的情况。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。规模固定为 10、100、1000 个路径，不设置性能门槛。

## 实际观察

从仓库根目录运行：

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/topic-01-scale.py
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

本次直接运行基准得到以下机器可读计数：

| 路径数 | linter 结果数 | `allow` | `reject` | `within_repository_root` | `parent_directory_escape` | `outside_repository_root` | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 6 | 4 | 6 | 2 | 2 | `63d5c5f7902d6734666486f50017211bb844a48bab213ef8d17dae981dd9dffb` |
| 100 | 100 | 50 | 50 | 50 | 25 | 25 | `52ac8bf6863cc38ff6a0c153bdacf9ed3cb965c845259d5b4e9c4dcf0540616d` |
| 1000 | 1000 | 500 | 500 | 500 | 250 | 250 | `11bc58307f4c7e5f2a5994811df192f1103a830f7d7077b3f5ae5ca7b8e61e02` |

10 条案例不能整除四类模式，因此得到 6 条允许、4 条拒绝；100 和 1000 均完整循环四类模式。每项判定计数和理由计数分别加总到对应路径数。

新增 `spikes/spike-07-path-linter-portability/tests/test_topic_01_scale.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、结果摘要及两次内存构建的报告完全相同。
2. 首轮四类路径的完整 linter 结果，以及每个规模的结果数量、连续索引和候选路径唯一性。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

本次完整套件实际报告 `Ran 18 tests in 0.286s`、`OK`，列出的 18 项测试全部为 `ok`。耗时仅是当前环境的一次观察，不属于可重复性断言。实验只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 计数可重复仅表示当前固定生成器和当前候选 linter 在本地重复执行得到相同结果，不证明真实项目分布、性能、扩展性或跨平台文件系统行为。
- 四类等频模式是为暴露根边界判定而设计的合成分布；10 条的余数分布不代表真实项目中的允许/拒绝比例。
- 本基准复用的是任务 1.12 的绝对 POSIX 根边界组合入口，不是统一生产 linter。它未整合独立输入诊断，也未覆盖 Windows drive、UNC、percent-encoding、Unicode normalization、mixed separator、NUL 或符号链接。
- `allow` 只是该纯词法实验的判定，不是文件访问授权或安全证明；详细结果的 SHA-256 只用于本实验变化检测，不是外部结果格式标准。
- 测试验证了当前工作树中的重复进程输出，没有声称已在其他操作系统、Python 版本或硬件上重放。

## 未验证假设

- 假设四类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力和是否应加入其他路径类别仍未验证。
- 假设判定/原因计数与完整结果摘要足以为审阅者提供可重复证据；未来消费者对结果 schema、完整明细输出或摘要算法的需求尚未验证。
- 假设不包含耗时和运行环境元数据更适合作为本任务的确定性输出；是否需要单独的非确定性性能基准不在本任务范围内。
- 假设当前候选根边界函数是本任务合适的复用入口；长期 linter 应如何组合诊断、归一化和仓库边界仍待独立决策。

## 复现判定

重复运行上述基准和完整 `unittest` 命令。通过条件是 JSON 可解析、三档结果数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及完整套件报告 `OK`；不要求固定耗时。
