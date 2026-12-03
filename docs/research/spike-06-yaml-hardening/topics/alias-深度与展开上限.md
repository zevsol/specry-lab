# alias 深度与展开上限：证据基线

本文件属于可替换的 Spike 06 Phase-0 研究，不批准 Specry 生产 API、YAML 解析器选型、资源预算或长期架构。除特别说明外，路径均相对仓库根目录，行号指向本次阅读时的文件内容。

## Evidence

### 仓库观察

本任务只进行仓库静态阅读，没有新增或运行 alias 原型、夹具及测试。下表中的历史实测结果均来自既有记录，不表示本任务已经重跑。

| 仓库来源路径 | 可支持的观察 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-06-yaml-hardening/proposal.md:24-26` | 本 change 是探索性契约，影响范围限于研究与原型目录，不批准生产 API。 | 只说明研究性质，不证明 alias 行为。 |
| `openspec/changes/spike-06-yaml-hardening/specs/yaml-ingestion-hardening/spec.md:9-25` | 合成证据应可复现；无效与边界输入应得到稳定、可操作的诊断，并在位置可用时给出位置。 | 是本次 Spike 的目标契约，不代表现有加载器已满足 alias 深度与展开限制。 |
| `spikes/spike-06-yaml-hardening/README.md:11-24` | 本 Spike 已有夹具采用 `source`、`yaml`、`expected` 形状，并以 `expected.valid`、`expected.document`、`expected.diagnostics` 表达期望结果。 | 是可复用的实验夹具参照，不是稳定 Schema。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-boundary-combinations.md:12-14`、`:28-33` | Topic 01 的组合实验曾使用 alias 深度上限 2；历史记录称深度 3 链在别名事件 `7:8` 返回 `alias-depth-exceeded`，另一个深度 2 对照被接受。 | 这是其他主题的窄范围组合实验及历史结果；本任务未重跑，不能据此宣称本主题契约已实现。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-boundary-combinations.md:36-44`、`:46-52` | 既有记录明确限制为一条三级链、一个二级对照和实现中的循环防护，未系统验证分叉 DAG、重复 anchor、未定义 alias 或资源消耗；上限 2 被标为可替换实验参数。 | 不能外推到 alias 宽度、真实项目、其他解析器或生产阈值。 |
| `docs/research/spike-06-yaml-hardening/findings/topic-01-security.md:20-30` | 既有安全记录中的三级 alias 只覆盖深度诊断；限制部分明确未覆盖 alias 宽度炸弹，且输入字节上限与诊断截断不等于 CPU、内存或构造对象数上限。 | 不能把既有 `input-too-large` 或诊断数量上限解释成 alias 展开预算。 |

### 输入输出契约（供后续原型验证）

以下是本主题的可替换实验契约，不是对现有 `load_project()` 或 Topic 01 组合入口行为的描述。

**输入**

- 一个本地、单文档、UTF-8 YAML 字符串 `yaml` 及调用方提供的逻辑 `source`；不得访问外部模型、付费 API 或公网服务。
- 显式正整数参数 `limits.max_alias_depth` 与 `limits.max_alias_expansions`。本基线不指定生产默认值，调用方必须为有界实验提供这两个值。
- 深度按从文档根节点遍历时的 alias 引用链计算：遇到一个 alias 并进入其目标时深度加 1，离开该目标后恢复；普通 mapping 或 sequence 嵌套不增加 alias 深度。文档最大值与 `max_alias_depth` 比较。
- 展开次数按整个文档遍历中实际跟随 alias 引用的次数计算；同一 anchor 的每次引用分别计数。达到上限仍允许处理，下一次跟随 alias 前必须拒绝，因而不需要先物化完整超限展开树。
- 本基线的 Acceptance 只使用无环、已定义且名称唯一的 anchor/alias。其他情况列入 `Unknown` 或后续独立案例。

**输出**

- 沿用本 Spike 的实验结果形状：`valid`、`document`、`diagnostics`。两项预算均未超过时，`valid == true`、诊断集合为空，`document` 保留可检查的构造结果。
- 任一预算将超过时，`valid == false`、`document` 为 `null`，不得返回可供后续投影的部分展开文档。本文 Acceptance 的每个孤立缺陷输入应恰好产生一项诊断。
- 诊断至少可表达 `code/path/message/source/line/column`；`source` 等于输入逻辑名称，坐标为 1 基。深度超限定位到触发该次超限展开的最外层 alias，展开次数超限定位到超出预算的下一次 alias 引用。
- 深度与展开次数超限必须可由诊断区分；精确稳定 `code`、完整消息和多诊断排序留给任务 2.6，本基线不提前宣称它们已经确定。
- 同一输入与限制参数重复处理两次，结果、诊断集合及格式化诊断文本必须完全一致。

## Unknown

**循环与共享 alias 子图的长期计数和诊断语义尚未回答。** 上述“每次引用分别计数”和深度恢复规则只是为了使无环合成例可判定的实验选择；仓库证据尚未决定循环应在哪个引用位置报告、共享子图是否还应按唯一节点补充预算，以及这些计数如何映射到 CPU 或峰值内存。真实项目分布与生产默认阈值同样不能由现有窄案例推出。

## Acceptance

以下是后续实现必须实际执行的可判定验收例，不是本任务已经取得的运行结果。三例均只含本地合成数据。

### 例 1：深度与展开次数恰好在上限时接受

逻辑名称为 `<synthetic-valid>`，参数为 `max_alias_depth = 3`、`max_alias_expansions = 6`：

```yaml
a: &a {value: ok}
b: &b
  inner: *a
c: &c
  inner: *b
root: *c
```

按本文遍历契约，`root` 的 alias 链深度为 3；`b`、`c`、`root` 三处顶层值分别触发 1、2、3 次 alias 跟随，全文档合计 6 次。逐项检查：

1. `valid` 为 `true`，`diagnostics == []`。
2. `document["root"]["inner"]["inner"]["value"] == "ok"`。
3. 同一输入再运行一次，完整结果相等。

### 例 2：同一输入仅降低深度上限时拒绝

沿用例 1 的 YAML，逻辑名称改为 `<synthetic-depth>`，参数改为 `max_alias_depth = 2`、`max_alias_expansions = 6`。逐项检查：

1. `valid` 为 `false`，`document` 为 `null`，诊断集合长度为 1。
2. 该项 `source == "<synthetic-depth>"`，`path == "root"`，`(line, column) == (6, 7)`，即 `root: *c` 中最外层 alias 的 `*`。
3. `message` 同时包含 `depth`、观察值 `3` 和上限 `2`，且不得被误分类为展开次数超限。
4. 本例不要求预设精确诊断码；同一输入再运行一次，诊断及格式化文本必须完全相等。

### 例 3：深度未超限但下一次展开超过总次数上限时拒绝

逻辑名称为 `<synthetic-expansion>`，参数为 `max_alias_depth = 1`、`max_alias_expansions = 2`：

```yaml
base: &base [a, b]
root:
  - *base
  - *base
  - *base
```

每个 alias 的深度均为 1；前两次跟随达到展开上限，第三次必须拒绝。逐项检查：

1. `valid` 为 `false`，`document` 为 `null`，诊断集合长度为 1。
2. 该项 `source == "<synthetic-expansion>"`，`path == "root[2]"`，`(line, column) == (5, 5)`，即第三个 `*base`。
3. `message` 同时包含 `expansion`、本次序号 `3` 和上限 `2`，且不得被误分类为深度超限。
4. 本例不要求预设精确诊断码；同一输入再运行一次，诊断及格式化文本必须完全相等。

## 限制

- 本任务没有新增夹具、原型或测试，也没有执行上述 Acceptance；因此没有本主题“深度或展开超限已被拒绝”的新实测结论。
- Topic 01 的历史测试只支持其记录的三级链与二级对照，不证明本文深度定义、展开次数、全文档预算或诊断位置已经实现。
- 所有例子均为小型、单文档、无环合成 YAML；不覆盖真实项目分布、分叉炸弹、重复或未定义 anchor、跨文档 alias、吞吐量及内存上限。
- 展开次数是工作量代理指标，不是经过验证的 CPU、解析时间或峰值内存阈值。

## 未验证假设

- “最外层 alias 定位深度错误、下一次 alias 定位展开错误”是后续实验要检验的候选诊断策略，不是已批准的 Specry 产品决策。
- `limits.max_alias_depth`、`limits.max_alias_expansions` 及按引用计数的全文档预算只是可替换实验 Schema；长期字段命名、默认值和兼容策略均未验证。
- 在拒绝时不返回部分 `document` 是否适合未来错误恢复与编辑器场景尚未验证；本基线只要求避免把超限结果静默送入投影。
