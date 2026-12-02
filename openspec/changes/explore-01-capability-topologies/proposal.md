# 提案：能力拆分与自由组合拓扑探索

## Why

Specry 仍处于想法孵化期，基础动作是否存在、应如何组合以及外部产品壳子均未确定。通过同一份合成需求对照三种组合拓扑的 toy prototype，可以用低成本暴露灵活性、复杂度和接入成本差异，而不把任何一种路径提前定为架构。

## What Changes

- 在 `spikes/topology-lab/` 创建确定性、无外部服务依赖的模拟实验，分别呈现 Pipeline、Blackboard/事件驱动和 Composable Skills 三种拓扑。
- 使用同一组明确标注为假设的原子动作和 Mock 需求作为比较基线；记录状态传递、顺序/并行、重试与扩展时的差异。
- 在 `docs/research/topology-comparison.md` 对比灵活性、认知/实现复杂度、可观察性和不同外部壳子的接入成本，保留优缺点而不推荐唯一架构。
- 为 toy prototype 提供本地单元测试，覆盖正常流转与失败/边界情形。

## Capabilities

### New Capabilities

- `capability-topology-exploration`：以等价、可重复的微型实验对照能力组合拓扑，并记录证据与限制。

### Modified Capabilities

无。

## Impact

- 新增实验脚本、Mock 输入和单元测试：`spikes/topology-lab/`。
- 新增中文研究报告：`docs/research/topology-comparison.md`。
- 不修改根目录配置、`.github/` 工作流或 Specry 生产架构；实验中的动作名称及组合均为可替换假设。
