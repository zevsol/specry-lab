# 提案：核心数据流与事实源形态探索

## Why

Specry 的事实源数量、格式及人与 AI 之间的数据流都尚未确定，提前选定文档或数据库形态会把想法锁进未经验证的维护负担。本变更用同一组 Mock 需求和变更事件比较三种事实源路径，观察代码脱节风险与日常维护成本，为后续人类判断提供证据。

## What Changes

- 在 `spikes/dataflow-sandbox/` 建立三种最小数据流转与变更影响传播 toy prototype：结构化 JSON/图谱、Markdown 加局部结构化元数据、对话流增量沉淀。
- 不规定最终文档数量、格式或目录结构；样例数据和契约仅服务于本轮可比实验。
- 在 `docs/research/dataflow-paradigms.md` 对照各方案事实源更新、派生视图、变更影响传播、与代码脱节的暴露能力及维护啰嗦度，明确不能由玩具实验推断的部分。
- 使用纯确定性逻辑和本地 Mock 编写单元测试，不依赖网络、LLM 或付费 API。

## Capabilities

### New Capabilities

- `dataflow-paradigm-exploration`：以等价的本地输入对照不同事实源与数据流假设，记录可复核证据及不确定性。

### Modified Capabilities

无。

## Impact

- 新增数据流方案 toy prototype 及单元测试：`spikes/dataflow-sandbox/`。
- 新增中文评估报告：`docs/research/dataflow-paradigms.md`。
- 不改动根配置、`.github/` 工作流或现有生产代码；三种方案都是实验分支，不形成默认数据模型或文档约定。
