# Design

## Context

See proposal.md for motivation. 当前仓库已有五个完成的 Spike 与若干探索材料；本 change 独立读取这些已合并证据，不依赖尚未合并的 worker 分支。项目约束要求原型位于 spikes/、研究材料位于 docs/research/，并为原型提供可运行的单元测试。

## Goals / Non-Goals

**Goals:**
- 针对 Portable semantic path linter 建立可重复的本地证据和合成案例。
- 让每个失败能映射到明确诊断或待验证假设。
- 保持结果可审阅、隔离且可从命令行复现。

**Non-Goals:**
- 把研究原型包装成 Specry 的生产 API。
- 引入公网服务、付费模型、真实用户资料或未核实的性能结论。
- 替其他 Spike 做集成决策。

## Decisions

1. 按主题将夹具、实现和测试隔离在 spikes/spike-07-path-linter-portability/ 下，避免触碰既有 Spike。
2. 使用标准库和确定性合成数据；不得自行增加服务依赖。
3. 每个主题记录来源路径、运行命令、观测结果、假设和限制；比较结论以合成场景为边界。
4. 先写契约和预期测试，再实现行为；每个测试命令使用 Python unittest discovery。

## Risks / Trade-offs

- 合成案例不能代表真实项目分布 → 明确标注样本范围，并把真实性验证列为后续问题。
- 多主题原型可能产生重复辅助代码 → 共享工具仅限本 spike 目录，避免形成未经批准的全局抽象。
- 大规模案例可能使本地实验变慢 → 使用固定规模阶梯输出结果，不设无法证明的性能门槛。

## Migration Plan

不需要生产迁移。审阅者先检查本 change 的原型、测试和证据；只有通过独立决策后才考虑移入长期产品目录。需要撤回时可整体删除本 spike 的两条输出目录。

## Open Questions

None. Any unknown discovered during execution is recorded as evidence rather than treated as a hidden implementation decision.
