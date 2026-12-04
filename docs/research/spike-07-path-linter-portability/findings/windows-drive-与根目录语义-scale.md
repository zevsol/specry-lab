# Windows drive 与根目录语义：三档规模实验

本文只记录 Spike-07 任务 2.9 的可替换 Phase-0 合成实验。基准入口、计数和结果摘要不是已批准的 Specry 架构、生产 API、性能目标或仓库安全策略。

## 实验契约

- 基准 `spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py` 复用 `classify_windows_drive_path`，不修改既有分类或诊断实现。
- 每个规模按索引循环生成四类唯一字符串：drive-absolute、drive-relative、rooted-without-drive 和普通 relative。所有路径都只含本地合成的 `repo\docs\file-<index>.md` remainder，不访问文件系统。
- 阶梯固定为 10、100、1000 条路径。每档记录分类总数、四种 `kind` 计数、含 drive/root 的数量、绝对分类数量，以及完整分类结果规范 JSON 的 SHA-256。
- CLI 只输出一个 `sort_keys=True` 的 JSON 文档，不包含时间戳或耗时。本任务选择确定性计数，不设置或暗示性能门槛。
- 本次结果保存于 `spikes/spike-07-path-linter-portability/benchmarks/windows-drive-与根目录语义-results.json`，并已用 `python -m json.tool` 验证可解析。

## 实际观察

从仓库根目录运行本文末尾的基准命令，实际得到：

| 路径数 | 分类数 | drive-absolute | drive-relative | rooted-without-drive | relative | 含 drive | 含 root | `is_absolute=True` | 完整结果 SHA-256 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 10 | 10 | 3 | 3 | 2 | 2 | 6 | 5 | 3 | `08bdb26dc90c3286edc3d5d4000ef2f9fb7c663e5794c6c8111a4f9b45ba8ad5` |
| 100 | 100 | 25 | 25 | 25 | 25 | 50 | 50 | 25 | `fb46e7c8c44320105b47c7ce47178b7c40e07c2ac409f666f09de98fe66e2f3c` |
| 1000 | 1000 | 250 | 250 | 250 | 250 | 500 | 500 | 250 | `d70b25a1560e1b8ade0b6a5160d8faf9e1a3b3caf1cc8bbcf5c161cbc63c0094` |

10 条输入不能整除四类模式，因此 drive-absolute 与 drive-relative 各多一条；100 和 1000 均完整循环四类模式。每档 `kind_counts` 的总和等于该档路径数。`is_absolute=True` 的数量只等于 drive-absolute 数量，符合本 Spike 的候选词法规则，不表示仓库边界裁决。

新增 `spikes/spike-07-path-linter-portability/tests/test_bench_windows_drive_与根目录语义.py` 的三项测试分别验证：

1. 三档精确计数、计数总和、结果摘要字段及两次内存构建报告完全一致。
2. 首轮四类路径的完整六字段分类，以及各规模的结果数量、连续索引、候选唯一性和 `anchor + remainder == candidate`。
3. 两个独立 CLI 子进程的标准输出字节一致、标准错误为空，且输出可由 `json.loads` 解析并与直接构建的报告相同。

完整套件命令实际报告 `Ran 31 tests in 0.381s`、`OK`，列出的 31 项测试全部为 `ok`。测试耗时仅是当前环境的一次观察，不是可重复性断言或性能目标。实验只使用 Python 标准库、本地源码和合成字符串，没有调用外部模型、付费 API 或公网服务。

## 限制

- 计数可重复只表示当前固定生成器和候选分类函数在本地重复执行得到相同结果，不证明真实项目分布、运行性能、扩展性或跨平台文件系统行为。
- 四类循环模板是为覆盖 drive/root 组合而设计的合成分布；各档比例不代表真实 Windows 输入频率，10 条规模的余数分布也不是策略偏好。
- 分类是纯词法处理，不读取当前 drive、当前目录或环境变量，不验证文件存在性、权限、符号链接、重解析点、UNC/device 前缀或真实 Windows 文件系统语义。
- `is_absolute=True`、其他分类及 SHA-256 都不是 linter 允许、仓库边界通过或安全授权结论；摘要只用于本实验的变化检测。
- 测试验证了当前 Linux 工作树中的重复进程输出，没有声称已在 Windows 实机、其他 Python 版本或硬件上重放。

## 未验证假设

- 假设四类循环模板足以满足本任务的最小规模阶梯；其样本代表性、错误发现能力及是否需要更多路径类别仍未验证。
- 假设分类计数与完整结果摘要足以为审阅者提供可重复证据；未来消费者对结果 schema、完整明细输出或摘要算法的需求尚未验证。
- 假设本任务只输出确定性计数而不测量耗时，足以避免未经证据支持的性能结论；是否需要独立的性能实验不在本任务范围内。
- 假设复用当前候选分类函数适合隔离本主题；长期 linter 如何组合 drive/root 分类、诊断和仓库边界仍待独立决策。

## 复现命令

```sh
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-07-path-linter-portability/benchmarks/bench_windows_drive_与根目录语义.py > spikes/spike-07-path-linter-portability/benchmarks/windows-drive-与根目录语义-results.json
python -m json.tool spikes/spike-07-path-linter-portability/benchmarks/windows-drive-与根目录语义-results.json > /dev/null
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

通过条件是 JSON 可解析、三档分类数分别为 10/100/1000、计数与上表一致、独立 CLI 输出字节一致，以及完整套件报告 `OK`；不要求固定耗时，也没有性能阈值。
