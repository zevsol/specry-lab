# YAML projector research

本目录仅记录 `spike-01-yaml-projector` 的可替换实验证据，不构成已批准的 Specry 数据模型或架构。

## 任务 2.1：实测观察

- `fixtures/shared-operation.yaml` 可由 `loader.py` 重复加载，结果相等且无诊断；两个切片的声明顺序保持不变。
- `fixtures/duplicate-id.yaml` 在第二次定义的 `operations[1].id`（第 7 行第 9 列）产生 `duplicate-id`，并在消息中指出首次定义路径 `operations[0].id`。
- `fixtures/missing-id.yaml` 在缺失 ID 所属记录的位置产生 `missing-id`；诊断路径为 `data_nodes[0].id`。
- `fixtures/dangling-reference.yaml` 在 `slices[0].operation_ids[0]`（第 20 行第 9 列）产生 `missing-reference`，消息同时包含 `op.missing-operation` 和 `slice.invalid-checkout`。
- 加载器按固定集合、记录、引用字段及列表下标顺序产生诊断；上述三个无效夹具连续两次运行的诊断及其格式化文本相等。

## 任务 2.2：实测观察

- `projector.project()` 将 `fixtures/shared-operation.yaml` 投影为一个 `op.submit-order` 根节点，而不是按切片复制；该节点的 `slice_ids` 为 `slice.mobile-checkout`、`slice.web-checkout`，对应夹具中两项显式 `operation_ids` 声明。
- 同一有效文档连续投影得到相等结果及相等的 JSON 序列化文本。测试同时完整断言了两个数据节点、一个操作节点，以及 `data.cart -> op.submit-order -> data.order` 对应的输入/输出两条边。
- `tests/test_projector.py` 中另一个合成文档故意以非排序顺序声明三个操作、三个数据节点和两个切片。实测根操作、子操作、切片 ID 和节点按 ID 字典序输出，边按 `(source, target, kind)` 输出；嵌套关系仍由 `parent_id` 决定。
- 一个双操作父级互指的合成边界用例会被 `project()` 以 `ValueError` 拒绝，避免从根构建树时静默遗漏循环中的操作；这不是加载器的结构化诊断。

## 限制

- 证据仅来自本地合成夹具、测试内合成记录和 PyYAML 6.0.3；没有调用外部模型、付费 API 或公网服务。
- 当前没有验证影响范围或切片规模阈值；操作树与数据流结果仅限当前最小记录结构，不包含图形渲染、跨操作数据流推导或隐式依赖发现。
- 单文件小样例不能证明跨文件合并、版本迁移、多人编辑、深层树、大型输入性能或生产级错误恢复能力；循环父级异常也尚未提供源位置。

## 未验证假设

- 所有实体共用一个全局唯一 ID 空间是否适合真实 Specry 项目，仍未验证。
- 文件、YAML 路径和行列号是否足以支持真实用户的修复流程，仍未验证。
- PyYAML 与当前扁平记录结构都只是本 Spike 的实现选择，其长期适用性仍未验证。
- 按 ID 字典序确定输出顺序、在操作节点上仅列出直接关联切片，以及用 `input`/`output` 边表达数据流，都是为可重复实验采用的假设，不是已批准的 Specry 展示或架构规则。
- 循环父级应在哪个阶段处理、是否需要支持非树结构，仍未验证。

## 本地验证

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-01-yaml-projector/tests -v
```

实际结果：共运行 8 项测试，全部通过，最终状态为 `OK`。
