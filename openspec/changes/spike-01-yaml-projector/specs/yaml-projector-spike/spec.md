# Spec Delta

## Purpose

Evaluate whether a small synthetic YAML input can be projected deterministically into an operation tree, data-flow representation, and bounded impact list. This is exploratory evidence, not an approved Specry data model.

## ADDED Requirements

### Requirement: 本地投影结果确定

Spike MUST 将有说明的合成 YAML 夹具转换成稳定的操作树表示和稳定的数据流节点/边表示。

#### Scenario: 多个切片共享操作

- **WHEN** 两个有效切片引用同一个操作 ID
- **THEN** 投影 MUST 显示一个共享操作及其关联的两个切片
- **AND** 对同一夹具重复运行 MUST 产生等价输出

### Requirement: 输入诊断可采取行动

Spike MUST 通过源位置或记录标识指出格式错误的记录、重复 ID 和未解析引用。

#### Scenario: 引用未解析

- **WHEN** 切片引用了夹具中不存在的操作或数据节点
- **THEN** 校验 MUST 报告缺失的 ID
- **AND** 不得静默编造缺失实体

### Requirement: 影响范围投影有边界说明

Spike MUST 报告实体变更直接影响的切片和下游节点，并区分推导关系与显式声明的关系。

#### Scenario: 查询变更影响

- **WHEN** 夹具将某个操作标记为已变更
- **THEN** 输出 MUST 列出按已说明规则可达的切片和数据流节点
- **AND** 报告 MUST 说明已知盲区
