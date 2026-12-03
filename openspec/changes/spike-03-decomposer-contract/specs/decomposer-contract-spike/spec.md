# Spec Delta

## Purpose

Evaluate a machine-readable contract for traceable decomposition stages while preserving unresolved assumptions as unresolved.

## ADDED Requirements

### Requirement: 分阶段拆解可追踪

Spike MUST 使用稳定 ID 表示想法、架构决定、流程和任务，并显式记录阶段之间的引用。

#### Scenario: 从任务追溯到想法

- **WHEN** 沿有效夹具中的引用追踪一项任务
- **THEN** MUST 能识别其所属流程和来源想法
- **AND** 缺失链接 MUST 被报告，不得静默推断

### Requirement: 决定与假设保持区分

Spike MUST 将已确认的决定与仍需复核的假设或问题分别表示。

#### Scenario: 未确认假设

- **WHEN** 夹具包含一个没有批准证据的假设
- **THEN** 校验 MUST 保留其未决状态
- **AND** 不得将其视为已确认的架构决定

### Requirement: 任务契约可验证

Spike MUST 允许任务声明依赖、可选技能/平台引用，以及至少一项可观察的验收断言。

#### Scenario: 任务引用无效

- **WHEN** 任务引用了不存在的依赖或没有验收断言
- **THEN** 校验 MUST 报告受影响的任务 ID 和原因
