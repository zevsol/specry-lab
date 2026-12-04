# Topic 02：固定种子路径 mutation corpus

本文只记录 Spike-07 任务 2.11 的可替换 Phase-0 合成实验。生成器、字段、平台模板和 mutation 操作都不是已批准的 Specry 架构、生产 API、跨平台路径语义或仓库安全策略。

## 仓库观察与实验契约

- 来源夹具 `spikes/spike-07-path-linter-portability/fixtures/windows-drive-与根目录语义-valid.json` 含七个本地合成案例，覆盖 drive-absolute、drive-relative、有 root 无 drive、普通相对路径，以及 `C:\`、`C:`、`\` 三种空 remainder 边界。
- `openspec/changes/spike-07-path-linter-portability/tasks.md:37` 要求把 POSIX、Windows、UNC 变体写入 `fixtures/mutations/topic-02.json`，并保证重复生成字节一致。本任务没有修改该任务文件或其勾选状态。
- 生成器 `spikes/spike-07-path-linter-portability/src/topic_02_mutations.py` 使用实验常量 `SEED = 70211` 和局部 `random.Random` 实例。输出按 `posix`、`windows`、`unc` 平台族及来源夹具顺序排列，不读取时钟、环境随机数、网络数据或真实文件系统路径。
- Windows 的 `base_path` 逐字等于来源 `path`，mutation 只在其 anchor 后的 remainder 中插入一个 `.` 或 `..`；空 remainder 时直接在 anchor 后插入。POSIX 模板仅按来源是否有 root 添加 `/`，以来源案例 ID 加 remainder 构造尾部；UNC 模板使用 `\\server\share\repo\` 前缀和同样的可溯源尾部。这些投影只用于构造合成字符串，不声明平台间语义等价。
- 每条输出保留稳定 ID、平台族、来源案例 ID、操作名、mutation 前的 `base_path` 和 mutation 后的 `path`。JSON 使用固定数组顺序、两个空格缩进、UTF-8 和末尾换行，不包含时间戳。

## 合成实验观察

- 实际生成 `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json`：POSIX、Windows、UNC 各 7 条，共 21 条；ID 和最终 `path` 均唯一，每条均可通过 `source_case_id` 溯源。每个平台族都包含 `.` 与 `..` 插入结果。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json > /dev/null` 退出码为 `0`。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_02_mutations.py -v` 实际报告 `Ran 4 tests` 和 `OK`。
- 从仓库根目录连续三次检查默认生成结果，`sha256sum` 均报告 `4249e0f69278a0f5cf5832b8d52a27faa6f6fd2580cbc2b8403d078d8055b7cc`。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 35 tests in 0.471s` 和 `OK`；耗时只是本次观察，不是性能门槛。本任务新增的 4 项测试分别检查落盘夹具与固定种子生成结果一致、三平台各七条且可溯源、每条元数据精确描述一次 dot-segment 插入，以及两个独立 CLI 进程输出与落盘夹具逐字节相同。
- 上述命令只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些案例是纯词法字符串变体，不是 Windows、POSIX 或 UNC 的完整语义模型。生成器没有验证真实文件系统、当前 drive、当前目录、server/share 可达性、保留名称、大小写、符号链接或重解析点行为。
- POSIX/UNC 模板是为了让七条来源案例可区分而设计的合成投影；来源 ID 被嵌入路径尾部，不代表实际调用方格式。不同平台族的同名案例不具备已验证的语义等价关系。
- `path` 只是后续实验输入。本任务没有给它赋予归一化结果、诊断、允许/拒绝结论或仓库根边界裁决；特别是含 `..` 的绝对模板不表示已验证的越界行为。生成结果也不属于任务 2.2 原始有效夹具所声明的无 dot-segment 输入域。
- 样本仅来自七个固定来源案例和三类插入操作，每个平台及来源组合只 mutation 一次，不能代表真实项目路径分布，也不构成覆盖率、性能或安全性证明。
- 字节一致性只在当前 Linux 工作区实测。测试证明本环境中的重复函数调用和独立 CLI 进程一致，不证明不同 Python 版本、实现或操作系统的输出相同。

## 未验证假设

- 假设 `70211`、当前字段名及数组顺序适合作为后续 Spike 的实验输入契约；它们尚未经过消费者验证或长期兼容性决策。
- 假设 Python `random.Random` 的当前调用方式足以支持本任务复现；跨 Python 版本、跨实现的序列稳定性尚未验证，不能仅凭固定种子推断跨环境字节一致。
- 假设保留 Windows 原 anchor、为 POSIX/UNC 添加可溯源模板，有助于后续隔离词法实验；这些模板是否足以代表真实调用方输入仍未验证。
- 假设每个来源案例在每个平台族执行一次 mutation 足以构成最小语料；所需样本量、操作分布和故障发现能力均未验证。

## 复现命令

从仓库根目录运行：

```sh
python spikes/spike-07-path-linter-portability/src/topic_02_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json > /dev/null
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json
python spikes/spike-07-path-linter-portability/src/topic_02_mutations.py
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-02.json
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

两次哈希相等是重放要求；本次完整套件报告 35 项测试通过。测试还在本 Spike 的 `fixtures/mutations/` 下创建并自动清理临时目录，以独立进程精确比较字节，不断言固定耗时。
