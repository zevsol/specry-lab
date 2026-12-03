# YAML projector research

本目录仅记录 `spike-01-yaml-projector` 的可替换实验证据，不构成已批准的 Specry 数据模型或架构。

## 任务 2.1：实测观察

- `fixtures/shared-operation.yaml` 可由 `loader.py` 重复加载，结果相等且无诊断；两个切片的声明顺序保持不变。
- `fixtures/duplicate-id.yaml` 在第二次定义的 `operations[1].id`（第 7 行第 9 列）产生 `duplicate-id`，并在消息中指出首次定义路径 `operations[0].id`。
- `fixtures/missing-id.yaml` 在缺失 ID 所属记录的位置产生 `missing-id`；诊断路径为 `data_nodes[0].id`。
- `fixtures/dangling-reference.yaml` 在 `slices[0].operation_ids[0]`（第 20 行第 9 列）产生 `missing-reference`，消息同时包含 `op.missing-operation` 和 `slice.invalid-checkout`。
- 加载器按固定集合、记录、引用字段及列表下标顺序产生诊断；上述三个无效夹具连续两次运行的诊断及其格式化文本相等。

## 限制

- 证据仅来自本地合成夹具和 PyYAML 6.0.3；没有调用外部模型、付费 API 或公网服务。
- 当前只实现加载、最小结构检查和 ID/引用校验，没有验证操作树、数据流、影响范围或切片规模阈值。
- 单文件小样例不能证明跨文件合并、版本迁移、多人编辑、大型输入性能或生产级错误恢复能力。

## 未验证假设

- 所有实体共用一个全局唯一 ID 空间是否适合真实 Specry 项目，仍未验证。
- 文件、YAML 路径和行列号是否足以支持真实用户的修复流程，仍未验证。
- PyYAML 与当前扁平记录结构都只是本 Spike 的实现选择，其长期适用性仍未验证。

## 本地验证

从仓库根目录运行：

```bash
python -m unittest discover -s spikes/spike-01-yaml-projector/tests -v
```

实际结果：共运行 5 项测试，全部通过，最终状态为 `OK`。
