# Topic 01：固定种子路径 mutation corpus

本文只记录 Spike-07 任务 1.11 的可替换 Phase-0 合成实验。生成器、字段和平台模板都不是已批准的 Specry 架构、生产 API、跨平台路径语义或仓库安全策略。

## 仓库观察与实验契约

- 来源夹具 `spikes/spike-07-path-linter-portability/fixtures/posix-dot-segment-归一化-valid.json` 含六个命名的本地合成案例，覆盖 `.`、可抵消及未匹配的 `..`、空相对结果和 Unicode 普通段。本任务只读取这些字符串，不把既有 `expected_normalized` 扩展到 Windows 或 UNC。
- `openspec/changes/spike-07-path-linter-portability/tasks.md:16` 要求把 POSIX、Windows、UNC 变体写入 `fixtures/mutations/topic-01.json`，并保证重复生成字节一致。
- 生成器 `spikes/spike-07-path-linter-portability/src/topic_01_mutations.py` 使用实验常量 `SEED = 70111` 和局部 `random.Random` 实例。每个来源案例依次生成 `posix`、`windows`、`unc` 三条变体，不读取时钟、环境随机数、网络数据或真实文件系统路径。
- Windows 模板添加 JSON 记法 `"C:\\repo\\"` 所示的前缀，UNC 模板添加 `"\\\\server\\share\\repo\\"` 所示的前缀，随后把来源段的连接符替换为反斜杠。mutation 只插入一个 `.` 或 `..` 段；`insert-parent-after-normal` 只在来源含普通段时可选。
- 每条输出保留稳定 ID、平台族、来源案例 ID、操作名、mutation 前的 `base_path` 和 mutation 后的 `path`。JSON 使用固定数组顺序、两个空格缩进、UTF-8 和末尾换行，不包含时间戳。

## 合成实验观察

- 实际生成 `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json`：`posix`、`windows`、`unc` 各 6 条，共 18 条，ID 均唯一。每个平台都保留了来源中的 Unicode 案例以及 `.`、`..` 段。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json > /dev/null` 退出码为 `0`。
- 从仓库根目录连续两次运行默认生成命令后，`sha256sum` 两次均报告 `8bc86c69396fdf34cfaa86d454c8c1b251430eba864cd7920f335acb778c044c`，Shell 相等性检查退出码为 `0`。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 11 tests` 和 `OK`。其中本任务新增 4 项测试，分别检查落盘夹具与固定种子生成结果一致、三平台各六条且可溯源、每条元数据精确描述一次 dot-segment 插入，以及两个独立 CLI 进程输出与落盘夹具逐字节相同。
- 上述命令只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些案例是词法字符串变体，不是 Windows 或 UNC 路径语义模型。生成器没有验证 drive/root 解析、UNC server/share 规则、保留名称、大小写、符号链接或真实操作系统行为。
- `path` 只是后续实验的输入材料；本任务没有给它赋予归一化结果、诊断、允许/拒绝结论或仓库根边界裁决。特别是绝对模板中的 `..` 不表示已验证的越界行为。
- 样本仅来自六个固定来源案例和三类插入操作，不能代表真实项目路径分布，也不构成覆盖率、性能或安全性证明。
- 字节一致性实测环境为当前 Linux 工作区的 Python 3.14.4。测试证明本环境中的重复函数调用和独立 CLI 进程一致，不证明不同 Python 版本、实现或操作系统的输出相同。
- Unicode 案例只验证字符串保留；本任务不处理 Unicode normalization、percent-encoding、mixed separator 或编码等价性。

## 未验证假设

- 假设 `70111`、当前字段名及数组顺序适合作为后续 Spike 的实验输入契约；它们尚未经过消费者验证或长期兼容性决策。
- 假设 Python `random.Random` 的当前调用方式足以支持本任务复现；跨 Python 版本、跨实现的序列稳定性尚未验证，不能仅凭固定种子推断跨环境字节一致。
- 假设所选 Windows/UNC 前缀有助于后续隔离词法实验；这些前缀是否足以代表真实调用方输入、是否需要相对 Windows 路径或其他 UNC 边界仍未验证。
- 假设每个来源案例执行一次 mutation 足以为后续任务提供最小语料；所需样本量、操作分布和故障发现能力均未验证。

## 复现命令

从仓库根目录运行：

```sh
python spikes/spike-07-path-linter-portability/src/topic_01_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json > /dev/null
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json
python spikes/spike-07-path-linter-portability/src/topic_01_mutations.py
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-01.json
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

两次哈希相等是重放要求；完整套件应报告 11 项测试通过。测试还在本 Spike 的 `fixtures/mutations/` 下创建并自动清理临时目录，以独立进程精确比较字节，不断言固定耗时。
