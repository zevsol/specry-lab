# 提案：Specry YAML 项目投影器 Spike

## Why

Specry 仍处于想法验证阶段。项目需要验证一份小型 YAML 能否把业务切片稳定投影成可读的全局操作树、数据流图和影响范围，而不是先决定最终产品格式或架构。

## What Changes

- 为最小 YAML 输入定义可读、可校验的实验契约，并提供合成样例。
- 在 `spikes/spike-01-yaml-projector/` 构建确定性的本地原型和单元测试。
- 在 `docs/research/spike-01-yaml-projector/` 记录投影结果、边界与未决假设。

## Capabilities

### New Capabilities

- `yaml-projector-spike`：用本地 YAML 样例评估业务切片到操作树、数据流和影响范围的投影。

### Modified Capabilities

无。

## Impact

- 仅新增本 Spike 的研究材料和原型。
- 不改变 Specry 的产品承诺、全局数据模型、根目录配置或现有 Spike。
- 使用合成数据，不调用模型、网络或付费 API。
