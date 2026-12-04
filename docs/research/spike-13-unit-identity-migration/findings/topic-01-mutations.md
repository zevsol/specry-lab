# Topic 01：固定种子 rename/move/import 操作序列

> 范围：仅覆盖任务 1.11 的 Specry Phase-0、可替换 Spike-13 实验。本文不是已批准的 Specry 架构、身份规范、生产 API 或导入迁移决策；所有输入均为本地合成数据。

## 实验契约与产物

- 生成器：`spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py`。
- 固定夹具：`spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json`。
- 单元测试：`spikes/spike-13-unit-identity-migration/tests/test_topic_01_mutations.py`。
- 固定种子为整数 `130111`；输出包含 12 个连续编号的操作，`rename`、`move`、`import` 各 4 个。
- 操作类型按 `rename → move → import` 固定周期排列。种子通过 SHA-256 计数器输入 `topic-01-v1|seed|sequence|stream` 选择显示名、范围和来源项目候选，不调用 `random`、外部服务或系统时间。
- 所有操作固定 `unit_id="search"`；夹具同时记录既有实验的派生标识 `241932906782`。源和目标 ID 相同只是本实验的控制条件。
- `rename` 与 `move` 的来源状态承接前一个有效状态，且过滤掉与当前值相同的目标。`import` 记录当时的合成目标显示名和范围，不推进状态，也不执行导入。
- 输出由 `json.dumps(..., ensure_ascii=False, indent=2, sort_keys=True)` 生成，编码为 UTF-8，并追加一个 LF；没有时间戳、绝对路径或环境相关字段。

## 复现命令

在仓库根目录运行，无需网络、凭据、外部模型或付费 API。

```bash
# 直接生成到标准输出。
PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py

# 仅验证已保存夹具的 JSON 语法。
python -m json.tool spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json > /dev/null

# Bash：两个独立生成结果逐字节比较，再与已保存夹具比较。
cmp \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) &&
cmp \
  <(PYTHONDONTWRITEBYTECODE=1 python spikes/spike-13-unit-identity-migration/src/topic_01_mutations.py) \
  spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json

# 当前 Spike 全套单元测试。
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s spikes/spike-13-unit-identity-migration/tests -v
```

## 观察结果

以下是 2026-12-03 在当前本地环境实际执行的结果，不是对未运行环境的推断：

1. 两次独立命令生成的 stdout 经 `cmp` 比较完全一致，第三次生成结果与 `fixtures/mutations/topic-01.json` 也完全一致；三条比较命令均以退出码 0 完成且没有差异输出。
2. 已保存夹具的 SHA-256 为 `31fd4d57ed601c4d19dbc38ae5c9372fc4f90ce5683cc87a3fc7446050bfbd13`。该散列只用于识别本次字节内容，不是身份算法或内容寻址决策。
3. `python -m json.tool` 成功解析夹具。
4. 4 项新增专项测试全部通过：已保存夹具与生成结果一致、不同 `PYTHONHASHSEED` 下独立进程输出一致、三类操作及受控 ID 符合预期、rename/move 状态连续且没有同值空操作。
5. 指定 unittest discovery 命令实际发现并通过 18 项测试，输出为 `Ran 18 tests`、`OK`，无跳过或预期失败；其中 14 项为既有测试，4 项为本任务新增测试。
6. 全程只使用仓库文件和 Python 标准库，未调用外部模型、付费 API 或公网服务。

## 限制

- 本任务只验证合成操作序列的确定性及其显式结构，没有执行 rename、move 或 import，也没有验证持久化、引用更新、旧别名、冲突诊断、撤销或恢复。
- 序列仅包含一个原始 unit ID 和 12 个操作，不能代表真实项目分布、操作频率、规模、并发或失败模式。
- 固定周期保证三类操作都出现，但不表示真实操作顺序服从该周期；SHA-256 取模只用于局部确定性选值，未评估统计分布或采样质量。
- 测试覆盖两个不同 `PYTHONHASHSEED` 的本地进程，不等于跨操作系统、文件系统、Python 实现或所有版本的兼容性证明。
- 夹具只使用 ASCII 操作数；NFC/NFD、大小写折叠、Unicode 路径及平台碰撞不属于本任务验证范围。
- JSON 语法解析只证明格式有效；字节确定性也不证明操作语义正确。
- `import` 记录同一 ID 从多个合成来源项目出现，没有定义重复导入、来源冲突或目标已存在时应接受、拒绝还是合并。

## 未验证假设

- 假设后续实验可以把 `unit_id="search"` 持续作为同一身份的输入；真实重命名、移动和跨项目导入能否保持该 ID 尚未验证。
- 假设 `source_unit_id == target_unit_id == "search"` 有助于隔离序列生成问题；这不是对真实导入身份保留、重建或映射规则的背书。
- 假设排序 JSON 键、UTF-8 与 LF 足以支持当前审查者的字节比较；尚未验证其他工具链是否维持相同序列化或换行。
- 假设本任务的稳定派生标识可用于后续实验对照；它没有证明引用目标唯一、alias 连续性或碰撞消解，也没有替代任务 1.12–1.18 的独立验收。
