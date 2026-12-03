# Spike 08：Decomposer Validator

本目录是可替换的 Phase-0 研究原型目录，不代表已批准的 Specry 生产 API、存储格式或架构。当前内容包含本地有效与无效合成夹具及对应的最小校验原型。

## root object 与 additional properties

有效夹具：`fixtures/root-object-与-additional-properties-valid.json`。它沿用 `docs/research/spike-08-decomposer-validator/topics/root-object-与-additional-properties.md` 中 Acceptance A1 的合成输入。

### 字段

| 字段 | 类型 | 本夹具中的含义 |
| --- | --- | --- |
| 根值 | object | 只包含 `ideas`、`architecture`、`flows`、`tasks`，没有额外根属性。 |
| `ideas` | array | 必填且至少一项；本夹具包含一个合成 Idea。 |
| `ideas[0].id` | string | 合成 Idea 的标识符，值为 `idea.synthetic.root`。 |
| `ideas[0].statement` | string | 合成 Idea 的陈述，值为 `Synthetic root contract probe.`。 |
| `architecture` | array | 必填；本夹具为空。 |
| `flows` | array | 必填；本夹具为空。 |
| `tasks` | array | 必填；本夹具为空。 |

### 关系

- 四个数组是同一根对象下的并列字段，共同构成这份最小拆解文档。
- 文档只有一个 Idea，没有 architecture、flow 或 task 节点，因此不存在跨数组引用或依赖边。
- 探索性 Schema 草案的根对象使用 `additionalProperties: false`；本夹具通过只列出四个已知根字段满足该约束。

### 无效夹具与预期拒绝

无效夹具：`fixtures/root-object-与-additional-properties-invalid.json`。它在证据基线 Acceptance A2 的共同有效输入上仅新增根字段 `"unexpected": true`。

- **无效字段**：根属性 `unexpected`，JSON Pointer 为 `/unexpected`。
- **预期拒绝原因**：探索性 Schema 草案只允许 `ideas`、`architecture`、`flows`、`tasks` 四个根属性，并设置 `additionalProperties: false`；`unexpected` 是不允许的额外根属性，因此文档应被拒绝。
- 探索性验收预期是返回且仅返回一个未知根属性诊断，`path` 为 `/unexpected`，`message` 明确包含 `unexpected`；稳定诊断码与完整消息由后续任务固定。

### 本地解析

从仓库根目录运行：

```bash
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-valid.json
python -m json.tool spikes/spike-08-decomposer-validator/fixtures/root-object-与-additional-properties-invalid.json
```

### 观察结果

- 两个夹具均使用固定的本地合成数据，不依赖外部模型、付费 API、公网服务或真实项目资料。
- 有效夹具与证据基线的共同有效输入一致；无效夹具只引入一个额外根属性，使预期拒绝可明确归因于 `unexpected`。

### 限制

- `python -m json.tool` 只证明 JSON 文本可解析，不证明符合或违反 Schema，也不执行 Spike 03 或 Spike 08 校验器。
- 这两个最简案例不覆盖非对象根值、多个未知根属性、嵌套字段、跨数组引用或诊断排序。

### 未验证假设

- 严格拒绝额外根属性仍是后续实验沿用的探索性语义；长期扩展字段和版本兼容策略尚未验证。
- 无效夹具只固定预期拒绝字段、位置和原因；稳定诊断码与完整消息尚未验证，也不由本任务定义。
