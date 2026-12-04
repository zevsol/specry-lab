# Markdown fenced block 提取：证据基线

本文对应 `openspec/changes/spike-12-dataflow-roundtrip/tasks.md:47` 的任务 3.1。它是可替换的 Phase-0 研究材料，不是已批准的 Specry Markdown 语法、数据模型、生产 API 或架构决定。所有路径均相对仓库根目录；本任务只阅读仓库材料并定义后续合成实验的候选契约。

## Evidence

### 仓库观察

| ID | 来源路径 | 可定位观察 | 对本主题的支持边界 |
| --- | --- | --- | --- |
| E1 | `spikes/spike-12-dataflow-roundtrip/src/yaml_multiformat_roundtrip.py:11-12,37-49` | YAML→JSON→Markdown→YAML 链用固定标题、`json` info string 和固定 suffix 生成 Markdown，再按已知前后缀长度切出 payload，交给 `json.loads()`。 | 证明一个自行生成的单 fenced block 包装可取回 payload；输入不是任意外部 Markdown，切片没有扫描 fence、识别多个 block 或诊断未闭合 fence。 |
| E2 | `spikes/spike-12-dataflow-roundtrip/src/json_multiformat_roundtrip.py:12-13,25-36`；`spikes/spike-12-dataflow-roundtrip/tests/test_json_multiformat_roundtrip.py:26-59`；`spikes/spike-12-dataflow-roundtrip/fixtures/json-multiformat-roundtrip.json:11-30` | JSON→YAML→Markdown→JSON 链同样按固定 `yaml` 前后缀切片；测试精确断言包装，并覆盖字符串值内由三个反引号和 `yaml` 组成的标记经 YAML 发射后带缩进、最终仍属于字符串值的案例。 | 提供“fence 样文本不必然等于外层 fence”的合成观察；该例没有从任意 Markdown 定位 block，也没有证明缩进 fence、不同 fence 长度或散文中的 fence 文本的通用处理。 |
| E3 | `spikes/dataflow-sandbox/markdown_hybrid.py:208-257`；`spikes/dataflow-sandbox/tests/test_markdown_hybrid.py:32-66` | 早期 Markdown 混合原型逐行识别 `<!-- specry:... -->` HTML 注释和相邻散文，并投影为结构化数据；测试覆盖普通文本与这些局部标记。 | 这是另一种窄 Markdown 事实源的解析先例，不是 fenced code block 提取器；不能据此推出 fence 信息、payload 或源位置的保留行为。 |
| E4 | `docs/research/spike-12-dataflow-roundtrip/findings/topic-01-closure.md:40-54` | 已完成的 Topic 01 closure 明确把 Markdown 证据限定为原型自行生成的固定标题加一个 `json` fenced block，并列出任意 Markdown、多个代码块和其他 fence 变体未覆盖。 | 直接确认本主题需要补的是证据缺口；该限制陈述本身不是新提取行为的实现或测试证据。 |
| E5 | `openspec/changes/spike-12-dataflow-roundtrip/specs/dataflow-format-roundtrip/spec.md:9-52`；`openspec/changes/spike-12-dataflow-roundtrip/design.md:21-24` | 当前 Spike 要求命名本地合成夹具、确定性结果、稳定可行动诊断、本地 `unittest` 验证及无外部服务副作用。 | 这是后续实验的约束，不是 Markdown fenced block 提取已经实现或验证的证据。 |

### 候选输入/输出契约（待后续原型验证）

以下定义只用于让后续合成实验可判定，不从上述观察推导出产品契约，也不声称实现完整 CommonMark。

**输入**

- 提取操作记为 `E(source)`；`source` 是一个 Unicode Markdown 字符串，而不是文件路径、字节流或已解析文档。首轮有效子集使用 LF 换行，只识别列 1 开始的三个反引号 fence；不支持 tilde fence、缩进 fence、四个及以上反引号组成的 fence 或反引号出现在 info string 中。
- opening fence 是三个反引号后接可选 info string；info string 去掉首尾空格和 tab 后保留，不解析语言或属性。closing fence 是三个反引号后只含可选空格或 tab 的行，可位于 EOF。block 外的普通散文被忽略。
- opening 与 closing 之间的所有行是 payload；payload 不按 YAML、JSON 或其他语言解析。首轮把未闭合 opening fence 视为候选无效输入，不得静默返回其部分内容。CRLF、孤立代理项、损坏 UTF-8 和其他 fence 语法的处理不在首轮保证内。

**输出**

- 有效输入按源顺序产生 block mapping 的 tuple；没有 block 时产生空 tuple。每项含 `info`、精确 `content`、1 起始的 `start_line`（opening fence 行）和 `end_line`（closing fence 行）。
- `content` 只包含 opening 行之后、closing 行之前的文本，保持 payload 的字符、缩进、空行、顺序和 LF，不包含两条 fence 行；非空且 closing 前有换行的 payload 保留该末尾 LF。`info` 只作为提取元数据返回，不触发过滤或 payload 解析。
- 未闭合 fence 产生稳定、可定位的诊断，至少含诊断码、消息、opening fence 的 1 起始行列，且不返回部分 block 结果；精确结果信封、诊断码及多错误排序由后续测试固定。
- 相同输入的重复调用产生相等结果，且不修改输入。该操作只提取文本和位置，不承诺重建整份 Markdown、保留散文或证明 payload 的数据流语义。

## Unknown

**U1 — 多 block 时的选择语义尚未裁决。** 后续消费者应接收全部 block，还是按 `info` 选择唯一 block；没有匹配项或多个同 info block 时应返回空结果、全部结果还是诊断？E1/E2 都由生产者固定为单个已知语言 block，E3 没有 fenced block，因而无法回答这一问题。后续需用多个不同/相同 info、无匹配和零 block 的合成输入分别记录结果，再由有权决策者确定契约；A1 采用“返回全部 block”只是候选实验口径，不是产品选择。

## Acceptance

### A1：散文中的两个 block、payload 与源位置的确定性正例

这是供后续实现判定的**合成验收预言**，本次未运行。输入为：

```python
source = (
    "# Synthetic dataflow\n"
    "\n"
    "```text\n"
    "ignore\n"
    "```\n"
    "\n"
    "```yaml\n"
    "nodes:\n"
    "  - id: 雪\n"
    "```\n"
)
```

候选契约要求 `E(source)` 精确等于：

```python
expected = (
    {
        "info": "text",
        "content": "ignore\n",
        "start_line": 3,
        "end_line": 5,
    },
    {
        "info": "yaml",
        "content": "nodes:\n  - id: 雪\n",
        "start_line": 7,
        "end_line": 10,
    },
)
```

同一本地单元测试必须同时断言：

1. 结果与 `expected` 整体相等，block 数和顺序正确，标题、空行及 block 外散文没有混入 payload。
2. 第二项的 `content` 保留 YAML 样文本的两空格缩进、末尾 LF 和字符 `雪`；测试直接比较提取文本，不以 `yaml.safe_load()` 成功代替提取正确性。
3. 第一项 `info == "text"` 仍被返回，验证本候选操作不按语言静默丢弃 block；两项行列均使用上述 1 起始值。
4. 连续两次调用结果相等，调用前后 `source` 的保存值相等，且过程中不调用外部模型、付费 API 或公网服务。

任一项不满足即失败；只检查输入包含 fence 标记、只找到一个 block、只比较 info string 或把 payload 解析成等价对象，均不能替代上述精确判定。

## Limitations

- 任务 3.1 是文档级基线；本任务没有新增原型、夹具或测试，也没有重放既有 Spike 的测试，因此不新增测试通过声明。A1 是后续测试预言，不是已观察结果。
- 证据来自固定 Markdown 包装、一个 HTML 注释式 Markdown toy 和当前源码阅读，不覆盖真实 Markdown 项目、完整 CommonMark、其他解析器、版本迁移、性能或生产级恢复。
- A1 只覆盖 LF、列 1 的三个反引号、两个不同 info、短 payload 和一个 Unicode 字符；它不验证空 block、零 block、同 info 多 block、CRLF、缩进/长 fence、tilde fence、info 属性、未闭合 fence 或 fence 样散文。
- 候选行号和 payload 保留规则只服务于首轮合成实验，不构成完整 Markdown 源映射、编辑回写或无损往返承诺。

## Unverified assumptions

- 假设“按源顺序返回全部 block + 精确 payload + opening/closing 行号”足以作为后续提取与 round-trip 比较的起点；U1 表明其选择语义仍未验证。
- 假设先限定 LF 和列 1 的三个反引号能让失败可判定；真实 authoring 是否需要完整 fence 语法、CRLF 或其他换行保留尚未验证。
- 假设提取阶段不解析 payload 有助于分离 Markdown 边界错误与 YAML/JSON 语义错误；后续集成是否需要语言过滤或即时解析仍待独立决策。
- 本文不批准 Specry 架构、生产 API、Markdown 方言、诊断 schema 或任何格式作为最终事实源。
