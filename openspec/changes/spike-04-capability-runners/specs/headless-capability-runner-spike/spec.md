# Spec Delta

## Purpose

Evaluate whether one local headless capability can be called through multiple shells with equivalent results and observable errors.

## ADDED Requirements

### Requirement: 核心能力不依赖 Shell

Spike MUST 提供一个能力函数，其输入和结果不依赖 CLI 或 HTTP 传输对象。

#### Scenario: 同一有效输入通过两个入口执行

- **WHEN** 同一有效数据分别通过 CLI 和本地 HTTP 适配器提交
- **THEN** 两个适配器 MUST 返回等价的能力结果
- **AND** 两者 MUST 调用同一核心函数

### Requirement: 错误可观察且保持一致

Spike MUST 通过每个适配器将无效能力输入映射为可观察的稳定错误码。

#### Scenario: 请求无效

- **WHEN** 同一无效数据通过两个适配器提交
- **THEN** 两者 MUST 指出相同的底层错误类别
- **AND** 每种传输 MUST 使用合适的失败状态码或退出码

### Requirement: 仅本地运行

Spike MUST 使用本地合成数据运行，不进行外部网络调用或产生持久副作用。

#### Scenario: HTTP 测试清理

- **WHEN** HTTP 适配器测试完成
- **THEN** 本地服务器 MUST 停止
- **AND** 不得在 Spike 目录之外留下进程或文件
