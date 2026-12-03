# 提案：Phase-0 Spike 集成边界评估

## Why

多个 Spike 可分别产出可行的局部方案，但这些方案可能使用不兼容的标识、数据边界或验收语言。需要在实现之前先标出依赖、接口接缝和最小端到端验证路径，避免把并行原型误认为一个已经集成的产品。

## What Changes

- 从现有研究与四个 Spike 提案整理能力/数据流/证据的交接矩阵。
- 在 `docs/research/spike-05-integration-map/` 记录最小端到端切片、依赖假设、未决问题和后续决策顺序。
- 不依赖其他 Spike 分支尚未合并的代码或发现；明确标记待后续核实项。

## Capabilities

### New Capabilities

- `phase0-spike-integration-assessment`：用可追踪证据评估 Phase-0 原型之间潜在的集成关系和风险。

### Modified Capabilities

无。

## Impact

- 仅新增研究文档和合成矩阵，不改动其他 Spike。
- 不宣布集成架构已批准，不创建产品级 API 或实现依赖。
- 结论需区分仓库已有证据、提案假设与待验证问题。
