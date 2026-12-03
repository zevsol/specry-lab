# Topic 04：固定种子 JSON mutation corpus

## 范围与结论状态

本文只对应任务 4.11，为“引用目标存在性”主题提供可重复生成的本地合成输入。该工作是可替换的 Phase-0 Spike，不批准 Specry 生产 Schema、校验器、诊断协议或架构，也不包含任务 4.12–4.18 的 cross-field、边界组合、Schema parity、规模、CLI 或纵向迁移行为。

生成器为 `spikes/spike-08-decomposer-validator/src/generate_topic_04_mutations.py`，测试为 `spikes/spike-08-decomposer-validator/tests/test_generate_topic_04_mutations.py`，输出为 `spikes/spike-08-decomposer-validator/fixtures/mutations/topic-04.json`。实现只使用 Python 标准库和本地合成数据，没有调用外部模型、付费 API 或公网服务。

## 仓库观察

- 共同有效输入来自既有 `spikes/spike-08-decomposer-validator/fixtures/引用目标存在性-valid.json`；其中 `/architecture/0/ideaRefs`、`/flows/0/architectureRefs` 和 `/tasks/0/flowRefs` 均为包含一个字符串引用的数组，并分别指向现存 Idea、Architecture 和 Flow。
- 本主题的隔离范围及外部引用边界见 `docs/research/spike-08-decomposer-validator/topics/引用目标存在性.md` 和 `docs/research/spike-08-decomposer-validator/findings/引用目标存在性.md`；这些材料不把 `dependsOn`、`skillRefs` 或 `platformRefs` 纳入本主题的内部来源引用范围。
- 既有 Topic 01–03 语料使用实验性的 `spike-08-json-mutation-corpus-v1` 形状。本任务沿用该结构：每项包含 `id`、`kind`、RFC 6901 `path` 和完整 `document`，类型改变另含 `from_type` 与 `to_type`。
- 本任务没有修改现有 Schema、validator、其他主题 fixture、OpenSpec 产物或任务勾选状态。

## 合成语料与复现方法

生成器使用局部 `random.Random(80411)`，不读取或修改全局随机状态。JSON 使用排序键、固定两空格缩进、UTF-8 和末尾换行。固定目标为 `/architecture/0/ideaRefs`、`/flows/0/architectureRefs`、`/tasks/0/flowRefs`，共生成 9 个案例：

| `kind` | 数量 | 每个目标的变化 |
| --- | ---: | --- |
| `missing_field` | 3 | 从对应记录删除引用数组字段。 |
| `additional_field` | 3 | 在对应记录中加入一个由固定种子命名的额外属性；`path` 指向新增属性。 |
| `type_changed` | 3 | 把对应引用字段从 `array` 改为固定种子选择的非数组 JSON 值，并记录前后类型。 |

每个案例都从共同有效输入的深拷贝开始，只应用其声明的一项变化。测试逐案重建预期文档并做完整相等断言，同时检查案例 ID 唯一、三类数量各为 3、缺失及类型改变路径完整覆盖三个目标。语料只提供后续实验输入，不声明各案例应产生何种校验诊断。

从仓库根目录运行：

```bash
python -B spikes/spike-08-decomposer-validator/src/generate_topic_04_mutations.py
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/mutations/topic-04.json >/dev/null
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_generate_topic_04_mutations.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

第一条命令默认重新生成验收 fixture；也可用 `--output` 指定本 Spike 内的隔离输出路径。进程级测试分别以 `PYTHONHASHSEED=1` 和 `PYTHONHASHSEED=2` 生成输出，断言两个字节序列相同且均等于已保存 fixture。

## 实际观察结果

2026-12-03 在本机实际执行后观察到：

- `python -m json.tool` 成功解析 `fixtures/mutations/topic-04.json`。
- 分别在 `PYTHONHASHSEED=1`、`PYTHONHASHSEED=2` 下运行默认生成命令，两次 SHA-256 均为 `09a1754308590fa61f51347a9e45a86ffceea495c64ca243d9071ab6591abd7e`。
- 定向命令实际为 **`Ran 3 tests in 0.093s`**、**`OK`**。
- 完整命令 `python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v` 实际为 **`Ran 134 tests in 4.425s`**、**`OK`**，无失败、错误或跳过；其中新增 3 项，既有 131 项也全部通过。

上述耗时仅为本次本地命令记录，不是性能目标或 SLA。两次摘要一致及定向测试通过共同支持“当前生成协议可在本机重放同一字节序列”，不构成跨环境兼容性证明。

## 限制

1. 语料只覆盖一个固定有效文档、每类一条 unit 记录及三个内部来源引用数组；没有覆盖多个 unit、多条引用、真实项目分布或随机语料搜索。
2. 额外字段只注入三个引用的父记录对象，不代表根对象、目标记录、断言对象或其他嵌套对象的额外字段覆盖；类型改变只覆盖引用数组到非数组 JSON 值，不改变数组内单个引用值的类型。
3. 本语料没有直接注入未知目标 ID，因此不能替代已有的 `dangling_reference` 有效/无效夹具；`dependsOn`、外部技能与平台引用、重复 ID、跨阶段引用及 DAG 约束均不在本任务覆盖范围内。
4. 本任务只验证语料构造、JSON 可解析性和生成确定性，没有运行这些 mutation 对 Schema 或手写 validator 的接受/拒绝比较，也没有声明诊断码、消息、排序、聚合或行列位置。
5. 畸形 JSON、重复 JSON 键、非 JSON Python 值、Unicode 规范化、深层结构、数组长度组合及多错误场景不在本任务范围内。
6. 字节一致性只在本机当前 Python 环境和两个哈希种子下验证，未声称跨操作系统、Python 版本或其他 JSON 实现均产生相同字节。共同有效 fixture 或生成器变化后，摘要也会相应变化。

## 未验证假设

- 暂定三个内部来源引用数组是本主题 mutation 的适当最小目标集合；后续比较是否需要数组元素、多个记录、多个引用或跨字段组合尚未验证。
- 暂定把额外字段放在引用字段的父记录上足以为后续实验提供输入；这些字段在正式契约中是否允许、由哪一层诊断尚未决定。
- 固定种子 `80411`、案例 ID、字段名和 `spike-08-json-mutation-corpus-v1` 都只是本 Spike 的复现约定，长期兼容性尚未验证。
- 后续是否复用本语料进行 cross-field、Schema/validator parity 或诊断实验，不构成当前已批准的 Specry 架构或实施计划。
