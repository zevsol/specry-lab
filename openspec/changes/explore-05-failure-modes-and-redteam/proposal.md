# 提案：AI 失控场景与反脆弱边界探索

## Why

在 Specry 的能力、执行模型和产品形态尚未确定时，先测试 AI 协作可能如何失控，比预设一套防护架构更有助于发现危险边界。本变更用八种可复现 Mock 失败样例检视最小检测探针能发现什么、漏掉什么，并整理供后续设计参考的避坑清单。

## What Changes

- 在 `spikes/redteam-cases/` 构造八类可复现失败情境：过度拆解、交接上下文丢失、规格/实现漂移、循环依赖、歧义被静默假设、并行修改冲突、证据过期、验证假绿/虚假完成。
- 为每个样例配套最小确定性检测探针、预期信号和已知漏检，不假设 Specry 使用固定 agent 数、并行引擎或特定工作流。
- 在 `docs/research/failure-modes-mitigation.md` 从反方视角给出失败触发条件、检测盲区、缓解选项和需要人类决策的边界。
- 使用纯本地 Mock 数据提供单元测试，不调用模型、网络或付费 API。

## Capabilities

### New Capabilities

- `failure-mode-redteam-exploration`：以可复现的失败样例和最小探针开展离线红队探索，记录检测能力与残余风险。

### Modified Capabilities

无。

## Impact

- 新增失败样例、探针及测试：`spikes/redteam-cases/`。
- 新增中文避坑研究报告：`docs/research/failure-modes-mitigation.md`。
- 不修改根配置、`.github/` 工作流或生产代码；八个场景是风险样本，不是 Specry 的固定执行架构或全部风险清单。
