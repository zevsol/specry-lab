# 提案：Specry 拆解结果契约 Spike

## Why

Specry 的设想包含从想法逐步产出架构、流程和任务，但每一步交接需要哪些信息尚未确定。一个小型、机器可读的契约可以暴露缺字段、歧义和过早固定架构的风险。

## What Changes

- 草拟 Idea → Architecture → Flow → Task 的最小 JSON 契约。
- 在 `spikes/spike-03-decomposer-contract/` 提供样例、标准库验证器和单元测试。
- 在 `docs/research/spike-03-decomposer-contract/` 记录验证发现与未决问题。

## Capabilities

### New Capabilities

- `decomposer-contract-spike`：验证分阶段拆解数据是否携带可追踪的决策、依赖和验收信息。

### Modified Capabilities

无。

## Impact

- 仅新增本 Spike 的研究材料和原型。
- 输出为实验契约，不是已批准 API 或 Specry 的最终数据模型。
- 不调用模型或外部服务；样例全部为合成数据。
