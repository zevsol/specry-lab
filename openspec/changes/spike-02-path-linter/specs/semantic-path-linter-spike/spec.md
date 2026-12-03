# Spec Delta

## Purpose

Evaluate read-only, explainable naming checks against synthetic paths without approving a repository-wide naming standard.

## ADDED Requirements

### Requirement: 扫描只读且可解释

Spike MUST 在不修改目录夹具的前提下扫描它，并为每项诊断输出稳定的规则 ID 和相对路径。

#### Scenario: 名称不匹配

- **WHEN** 夹具违反已启用的标识/路径规则
- **THEN** 检查器 MUST 报告路径、规则 ID 和简短说明
- **AND** MUST 保持夹具中的所有路径不变

### Requirement: 规则明确处理边界情况

Spike MUST 为标识格式、指定作用域内重复标识和可配置的路径长度限制提供通过与拒绝的示例。

#### Scenario: 作用域内重复

- **WHEN** 同一标识出现在两个不同的已配置作用域中
- **THEN** 检查器 MUST 遵循已说明的作用域规则，不得假定全局唯一

### Requirement: 研究发现便于人工复核

Spike MUST 区分机械规则的发现和需要人工判断的命名问题。

#### Scenario: 含义不明确的语义名称

- **WHEN** 名称格式有效，但无法从夹具推断其含义
- **THEN** 检查器 MUST 不得宣称名称语义正确
- **AND** 报告 MUST 将该判断标记为待确认
