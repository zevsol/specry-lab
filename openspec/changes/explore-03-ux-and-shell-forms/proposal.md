# 提案：未来产品形态与交互体验原型探索

## Why

Specry 的核心逻辑尚未知，因此无法从既有系统推导唯一用户界面；过早实现真实 UI 会把探索误当承诺。本变更用四种低成本交互脚本模拟不同信息架构和人机决策边界，帮助比较用户需要做什么、何时确认以及体验会在哪里受阻。

## What Changes

- 在 `spikes/ux-prototypes/` 制作极简对话分诊、CLI 开发者流、全局节点画布和隐形后台护栏四种模拟交互脚本与示例会话流。
- 对同一组 Mock 需求采用等价的核心信息，观察每种交互呈现何种信息、要求用户做何选择以及错误如何暴露。
- 在 `docs/research/ux-form-factors.md` 对照适用人群、信息架构、交互负担、反馈速度和体验瓶颈；不实现真实 UI，也不选定最终产品形态。
- 为模拟脚本提供本地确定性单元测试，不调用外部 API 或真实 IDE/UI。

## Capabilities

### New Capabilities

- `ux-form-factor-exploration`：通过可重复的交互模拟比较不同产品形态假设，并记录证据与未决体验问题。

### Modified Capabilities

无。

## Impact

- 新增模拟脚本、Mock 会话与单元测试：`spikes/ux-prototypes/`。
- 新增中文研究报告：`docs/research/ux-form-factors.md`。
- 不修改根配置、`.github/` 工作流或生产代码；四种交互仅为可删改的体验探针，不意味着 Specry 采用其中任何一种界面。
