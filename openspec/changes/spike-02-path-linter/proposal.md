# 提案：语义路径与命名检查器 Spike

## Why

Specry 的能力目录、技能编号和自然语言名称仍在探索。需要检验一个轻量检查器能否发现路径与标识符之间的明显漂移，同时避免把尚未确定的命名规则误当成产品标准。

## What Changes

- 用合成目录样例探索语义目录名与 `SK-XX` 标识的对应关系。
- 在 `spikes/spike-02-path-linter/` 实现可重复运行的本地检查器和单元测试。
- 在 `docs/research/spike-02-path-linter/` 记录诊断效果、误报边界与待决规则。

## Capabilities

### New Capabilities

- `semantic-path-linter-spike`：对实验目录树执行可解释的命名与编号一致性检查。

### Modified Capabilities

无。

## Impact

- 仅新增本 Spike 的研究材料和原型。
- 检查器只处理临时夹具，不重命名仓库现有目录或文件。
- 不把日文命名、编号格式或目录深度假设提升为已批准规范。
