# Topic 04：schema、图检查与迁移纵向 fixture

## 范围与结论状态

本文只记录任务 4.17 的可替换 Phase-0 合成实验，不批准 Specry 生产 Schema、引用解析方式、版本号、迁移协议、图模型或架构。夹具中的 `synthetic-reference-targets-v1` 和 `synthetic-reference-targets-v2` 仅是本实验的阶段名称，不代表真实历史版本或已发布格式。

输入全部来自 `spikes/spike-08-decomposer-validator/fixtures/topic-04-vertical-migration.json`。实验只读取本地文件，使用本机已有 `jsonschema` 和 Python 标准库，没有安装依赖，也没有调用外部模型、付费 API 或公网服务。Schema 中的 `$schema` 是 Draft 2020-12 标识符，所有 `$ref` 都指向同一文档内的 `$defs`，实验没有远程 Schema 解析。

## 仓库观察

- `spikes/spike-03-decomposer-contract/decomposer-contract.schema.json` 提供当前探索性文档结构；本任务只把其中的字段形状作为迁移后合成 Schema 的参考。该 Schema 约束引用字段的形状，但不实施跨数组的引用目标存在性检查。
- `spikes/spike-08-decomposer-validator/src/引用目标存在性.py` 检查 Architecture、Flow 和 Task 的三类来源引用；`src/topic_04_cross_field.py` 额外组合 Spike 03 的 Task `dependsOn` 目标检查。本任务只对迁移后的文档调用这个现有组合入口。
- `docs/research/spike-08-decomposer-validator/comparisons/topic-04-schema-parity.md` 已记录 JSON Schema 与手写 validator 在结构和目标检查上的差异；本任务没有修改既有校验器，也没有把这些差异描述为已关闭。
- 本任务没有修改 Spike 03、既有校验器、OpenSpec 产物、任务勾选状态或其他 worker 的研究与原型。

## 合成 fixture 与执行步骤

夹具在同一 JSON 文件中包含：

1. `schema`：共享 `$defs` 的 Draft 2020-12 Schema，分别声明 `beforeDocument` 与 `afterDocument`。两个阶段都要求四类 unit 记录包含非空字符串 `id`，并只允许各自阶段的引用字段名。
2. `graphChecks`：四类声明式检查，覆盖架构到 Idea、Flow 到架构、Task 到 Flow、Task 到前置 Task；每项同时给出迁移前后的引用字段名和目标集合。
3. `migration.steps`：四步 `rename_field`，依次执行 `sourceIdeaIds → ideaRefs`、`architectureIds → architectureRefs`、`flowIds → flowRefs`、`dependencyIds → dependsOn`。
4. `before`、`expectedAfter`、`expectedCriticalIds` 和 `expectedEdges`：完整合成输入、预期迁移结果及验收快照。关键 ID 包括 1 个 Idea、1 个架构决策、1 个 Flow 和 2 个 Task。

`src/topic_04_vertical_migration.py` 深拷贝迁移前文档后按步骤重命名字段，并生成规范化图快照。关键 ID 按 `ideas`、`architecture`、`flows`、`tasks` 分组；每条边使用稳定的 `relation/from/to`，避免字段重命名改变关系名称。图检查对不存在的目标返回 `dangling_reference` 和触发字段的 JSON Pointer。

`tests/test_topic_04_vertical_migration.py` 验证迁移前 Schema、预期迁移后 Schema、实际迁移结果、实际迁移后 Schema、现有 Topic 04 组合校验器、迁移前后关键 ID 与边快照，以及完整夹具未被修改。另有三个负例：删除迁移后的 Architecture `ideaRefs`、制造迁移前悬空 Idea 引用、制造迁移后悬空 Task 依赖，分别确认 Schema、图检查和现有组合校验器不是空操作。

复现命令：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/topic-04-vertical-migration.json >/dev/null
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -p 'test_topic_04_vertical_migration.py' -v
python -m unittest discover -s spikes/spike-08-decomposer-validator/tests -v
```

## 合成实验观察

2026-12-03 从仓库根目录实际运行上述命令，观察到：

- 夹具 JSON 解析成功；专项测试实际报告 **`Ran 4 tests in 0.096s`**、**`OK`**。
- 四步迁移后的 Python 值与 `expectedAfter` 完全相等，迁移前夹具保持不变。
- 迁移前文档通过 `beforeDocument`，迁移结果及 `expectedAfter` 均通过 `afterDocument`；迁移结果通过现有 Topic 04 组合校验器，诊断均为空。
- 迁移前后关键 ID 均与夹具预期一致：1 个 Idea、1 个架构决策、1 个 Flow、2 个 Task，共 5 个实体 ID；每个分组的列表逐项一致。
- 迁移前后均得到同一组 5 条规范化边：1 条 `architecture-idea`、1 条 `flow-architecture`、2 条 `task-flow`、1 条 `task-dependency`，并与 `expectedEdges` 逐项一致；两侧图诊断均为空。
- 删除迁移后 `/architecture/0/ideaRefs` 的负例得到 `required @ /architecture/0`；把迁移前 `/architecture/0/sourceIdeaIds/0` 改为不存在目标的负例得到定位到该路径的 `dangling_reference`；把迁移后 `/tasks/1/dependsOn/0` 改为不存在目标的负例由现有组合校验器返回定位到该路径的 `dangling_reference`。
- 完整 unittest 命令实际报告 **`Ran 154 tests in 5.467s`**、**`OK`**，无失败、错误或跳过；新增 4 项测试和完整套件其余测试均通过。上述耗时只是本次运行记录，不是性能目标。

这些观察仅支持“该固定合成夹具在四步字段重命名后保持所声明的五个关键 ID 与五条边，且本例声明的引用目标均存在”，不支持“任意真实迁移都能保持文档或图语义”，也不表示 Schema 与手写 validator 的既有差异已关闭。

## 限制

- 只有一个固定合成文档，覆盖四类节点、五个关键 ID 和四类引用关系；没有真实项目、历史产物、随机语料或不同规模样本。
- 迁移只实现字段重命名，没有测试 ID 重写、节点拆分/合并、边增删、字段移动、多版本链、部分失败、回滚或并发迁移。
- 合成 Schema 检查 ID 与引用字段的形状和必填性，但不实施跨记录引用目标存在性；该检查由独立图快照和迁移后现有手写组合入口承担。迁移前文档没有调用要求迁移后字段名的现有组合入口。
- 图快照只检查声明的引用目标是否存在；没有新增全局 ID 唯一性、自依赖、环路、跨文档引用、外部注册表或重复目标消歧检查。
- 精确列表相等同时要求顺序一致；本任务没有证明真实消费者应把数组顺序视为语义的一部分。
- `expectedAfter` 相等和夹具不变性比较的是已解析 Python 值，不证明序列化字节、键顺序或格式在迁移中保持不变。
- 迁移前 Schema 是为本实验编写的合成定义，不是对任何既有 Specry 版本的仓库事实；迁移后组合校验器仍是现有 Spike 的局部组合。
- 本任务没有测量或声明迁移性能、内存、兼容性窗口或生产可靠性。

## 未验证假设

- 暂定稳定的 `relation/from/to` 足以比较这两个阶段；真实迁移是否需要保留边 ID、方向以外的属性或来源位置尚未验证。
- 暂定四类实体 ID 是本案例的“关键 ID”；真实系统是否还需纳入其他标识、采用特定命名空间或执行 Unicode 规范化尚未决定。
- 暂定字段重命名应保留 ID、引用数组值及其顺序；该规则能否推广到其他版本和迁移操作尚未验证。
- 引用目标存在性应继续作为 Schema 外的图检查还是由其他契约层承担，尚未决定；本任务没有提出或实施生产修复方案。
- 是否应把声明式 `graphChecks`、迁移步骤或本夹具格式变成长期工具接口尚未评估；本原型不构成 Specry 架构选择。
