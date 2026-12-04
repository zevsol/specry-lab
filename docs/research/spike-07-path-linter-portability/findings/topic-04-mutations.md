# Topic 04：固定种子混合斜杠 mutation corpus

本文只记录 Spike-07 任务 4.11 的可替换 Phase-0 合成实验。生成器、平台模板、字段和 mutation 操作都不是已批准的 Specry 架构、生产 API、跨平台路径语义、仓库安全策略或真实文件系统行为。

## 仓库观察与实验契约

- 来源夹具 `spikes/spike-07-path-linter-portability/fixtures/混合斜杠规范化-valid.json` 含六个本地合成案例，覆盖相对混合路径、统一分隔符、Windows drive、UNC、Unicode 和重复分隔符。本任务只读取这些字符串及 `expected_normalized` 字段，不访问真实文件或目录。
- 既有原型 `spikes/spike-07-path-linter-portability/src/混合斜杠规范化.py` 的 `normalize_mixed_separators` 只在候选输入域内把 `\` 替换为 `/`；本任务不重写该实现，也不把语料结果解释为仓库边界或其他平台语义裁决。
- `openspec/changes/spike-07-path-linter-portability/tasks.md:79` 要求将 POSIX、Windows、UNC 变体写入 `fixtures/mutations/topic-04.json` 且重复生成字节一致。本任务没有修改该任务文件或其勾选状态。
- 生成器 `spikes/spike-07-path-linter-portability/src/topic_04_mutations.py` 使用实验常量 `SEED = 70411` 和局部 `random.Random` 实例。输出按 `posix`、`windows`、`unc` 及来源夹具顺序排列，不读取时钟、环境随机数、网络数据或真实文件系统路径。
- 三种词法模板分别使用 `/`、`C:\repo\` 和 `\\server\share\repo\` 前缀。来源 Windows drive 或 UNC anchor 只为构造尾部而移除，并加入来源案例 ID 以保持可溯源和路径唯一；这些投影不声明平台间语义等价或真实路径转换。
- 每条 `base_path` 只使用对应模板的原生分隔符。生成器在受保护前缀之后随机选择一个分隔符，POSIX 将 `/` 改为 `\`，Windows/UNC 将 `\` 改为 `/`，因此每条 `path` 恰好只有这一处字符变化并包含两种分隔符。`mutation_offset` 是 Python 字符串的零基索引。
- 每条输出保留稳定 ID、平台族、来源案例 ID、操作名、偏移、mutation 前的 `base_path`、mutation 后的 `path` 和 `expected_normalized`。JSON 使用固定数组顺序、两个空格缩进、UTF-8 和末尾换行，不包含时间戳。

## 合成实验观察

- 实际生成 `spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json`：POSIX、Windows、UNC 各 6 条，共 18 条；ID 和最终 `path` 均唯一，每条均可通过 `source_case_id` 溯源。每个平台族的每条变体都包含混合分隔符。
- 测试逐例检查 `mutation_offset` 位于受保护前缀之后的合法分隔符位置，且 `path` 与 `base_path` 仅在该位置发生预期的单向分隔符替换。测试还使用现有规范化函数断言 `base_path` 和 `path` 都得到 `expected_normalized`，并验证幂等性、等长以及 Unicode/重复 `//` 保留。
- `python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json > /dev/null` 退出码为 `0`。
- 聚焦命令 `python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_04_mutations.py -v` 实际报告 `Ran 4 tests in 0.077s` 和 `OK`。
- 从仓库根目录连续两次运行默认生成命令，`sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json` 均报告 `508fe891aafb08635ad89f1f8803a038e4807f632458138672ffc89a837eeb83`。
- `python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v` 实际报告 `Ran 82 tests in 0.931s` 和 `OK`。耗时只是本次观察，不是性能门槛。
- 上述命令只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 限制

- 这些案例是纯词法字符串变体，不是 POSIX、Windows 或 UNC 的完整语义模型。生成器没有验证真实文件系统、当前 drive、当前目录、server/share 可达性、SMB、保留名称、大小写、符号链接或重解析点行为。
- POSIX/Windows/UNC 模板及来源 ID 尾部只是为了构造可区分、可溯源的合成输入；不同平台族的同名案例不具备已验证的语义等价关系。真实 POSIX 文件名中的反斜杠可以是普通字符，本实验的混合分隔符模型不据此推断文件身份。
- `path` 只是后续实验输入。本任务没有给它赋予诊断、允许/拒绝结论、仓库根边界裁决、percent decoding、Unicode normalization 或真实路径存在性结论；`expected_normalized` 仅描述本 Spike 的候选逐字符替换。
- 样本仅来自六个固定来源案例，每个平台及来源组合只 mutation 一次，不能代表真实项目路径分布，也不构成覆盖率、性能或安全性证明。固定种子只保证本次定义的重放过程，不扩大样本代表性。
- 字节一致性只在当前 Linux 工作区和 Python 环境实测。测试证明本环境中的重复函数调用和独立 CLI 进程一致，不证明不同 Python 版本、实现、操作系统或 locale 的输出相同。

## 未验证假设

- 假设 `70411`、当前字段名及数组顺序适合作为后续 Spike 的实验输入契约；它们尚未经过消费者验证或长期兼容性决策。
- 假设 Python `random.Random` 的当前调用方式足以支持本任务复现；跨 Python 版本、跨实现的序列稳定性尚未验证，不能仅凭固定种子推断跨环境字节一致。
- 假设保护平台前缀、只 mutation 尾部分隔符有助于隔离混合斜杠词法实验；该边界是否满足真实调用方或后续 linter 的需求仍未验证。
- 假设以来源 ID 构造投影尾部足以为六个来源案例提供最小跨平台字符串材料；这些模板是否代表真实调用方输入尚未验证。
- 假设每个来源案例在每个平台族执行一次单点 mutation 足以构成最小语料；所需样本量、操作分布和故障发现能力均未验证。

## 复现命令

从仓库根目录运行：

```sh
python spikes/spike-07-path-linter-portability/src/topic_04_mutations.py
python -m json.tool spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json > /dev/null
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json
python spikes/spike-07-path-linter-portability/src/topic_04_mutations.py
sha256sum spikes/spike-07-path-linter-portability/fixtures/mutations/topic-04.json
python -m unittest spikes/spike-07-path-linter-portability/tests/test_topic_04_mutations.py -v
python -m unittest discover -s spikes/spike-07-path-linter-portability/tests -v
```

两次哈希相等是重放要求；本次完整套件报告 82 项测试通过。测试还在本 Spike 的 `fixtures/mutations/` 下创建并自动清理临时目录，以独立进程精确比较字节，不断言固定耗时。
