# Proposal

## Why

将现有 Spike 的证据、接口假设、风险和最小端到端验证整理成可审查的集成决策材料。 现有五个研究 Spike 已完成，本阶段需要沿着证据中暴露的边界继续验证，形成可复现、可审查的下一轮材料。

## What Changes

- 在 docs/research/spike-10-integration-evidence/ 记录每个主题的现有证据、未知项、合成案例和结论边界。
- 在 spikes/spike-10-integration-evidence/ 构建隔离的本地原型、测试夹具、诊断和可重复实验。
- 将每个主题拆成小步任务；任务完成条件包含文件产物、命令或可观察结果。
- 仅使用仓库内容和本地合成数据，不连接付费 API 或外部模型。

## Capabilities

### New Capabilities

- evidence-based-integration-contracts: 将现有 Spike 的证据、接口假设、风险和最小端到端验证整理成可审查的集成决策材料。

### Modified Capabilities

None. The repository has no published root capability specs yet; this spike introduces a new, exploratory contract.

## Impact

仅影响 docs/research/spike-10-integration-evidence/、spikes/spike-10-integration-evidence/ 和本 change 的 OpenSpec 计划文件。该工作是可替换的 Phase-0 研究，不批准产品架构或生产 API。
