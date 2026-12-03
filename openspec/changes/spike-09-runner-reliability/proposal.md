# Proposal

## Why

以本地合成 adapter 明确 CLI 与 HTTP runner 的生命周期、一致性、资源限制和失败恢复语义。 现有五个研究 Spike 已完成，本阶段需要沿着证据中暴露的边界继续验证，形成可复现、可审查的下一轮材料。

## What Changes

- 在 docs/research/spike-09-runner-reliability/ 记录每个主题的现有证据、未知项、合成案例和结论边界。
- 在 spikes/spike-09-runner-reliability/ 构建隔离的本地原型、测试夹具、诊断和可重复实验。
- 将每个主题拆成小步任务；任务完成条件包含文件产物、命令或可观察结果。
- 仅使用仓库内容和本地合成数据，不连接付费 API 或外部模型。

## Capabilities

### New Capabilities

- headless-runner-lifecycle: 以本地合成 adapter 明确 CLI 与 HTTP runner 的生命周期、一致性、资源限制和失败恢复语义。

### Modified Capabilities

None. The repository has no published root capability specs yet; this spike introduces a new, exploratory contract.

## Impact

仅影响 docs/research/spike-09-runner-reliability/、spikes/spike-09-runner-reliability/ 和本 change 的 OpenSpec 计划文件。该工作是可替换的 Phase-0 研究，不批准产品架构或生产 API。
