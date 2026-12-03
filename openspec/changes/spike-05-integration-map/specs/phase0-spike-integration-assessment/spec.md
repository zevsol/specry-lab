# Spec Delta

## Purpose

Assess candidate integration seams using evidence labels and make unknowns visible before proposing coupling.

## ADDED Requirements

### Requirement: 关系注明证据状态

评估 MUST 将研究领域或 Spike 之间的每项候选关系标记为已有证据、提案假设或待验证事项。

#### Scenario: 原型尚未提供

- **WHEN** 评估引用了一个尚未审查实现的 Spike
- **THEN** MUST 将关系标记为假设或待验证
- **AND** 不得声称端到端集成已经测试

### Requirement: 最小切片便于复核

评估 MUST 描述一个合成的端到端切片，包括输入、候选交接、可观察输出和仍需补充的证据。

#### Scenario: 交接缺口

- **WHEN** 必需值没有明确来源或接收契约
- **THEN** 评估 MUST 记录缺口和需要负责人决定的问题
- **AND** 不得编造值来伪装流程完整

### Requirement: 保留 Spike 独立边界

如果没有证据表明共享接口有用，评估 MUST 允许建议两个 Spike 保持解耦。

#### Scenario: 没有证明耦合价值

- **WHEN** 候选集成增加依赖却没有已证明的用户结果
- **THEN** 评估 MUST 将耦合标记为未证实
- **AND** MUST 列出采纳前需要的证据
