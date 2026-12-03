# 任务 2.1：合成夹具与预期诊断

## 范围

本记录只描述可替换 Spike 的固定 JSON 夹具，不定义已批准的 Specry API、架构或诊断协议。所有想法、记录、技能 ID 和平台 ID 均为合成数据，没有调用外部模型、付费 API 或公网服务。

## 夹具与追踪

有效夹具 `fixtures/valid/multi-phase.json` 包含 Idea、Architecture、Flow、Task 四个阶段，以及两个有依赖关系的任务。可从第二个任务沿显式引用追踪到原始想法：

```text
task.synthetic.render-digest
  → flow.synthetic.weekly-digest
  → decision.synthetic.local-only / assumption.synthetic.review-window
  → idea.synthetic.weekly-digest
```

有效夹具同时保留一条 `decision + confirmed` 和一条 `assumption + pending`。`pending` 假设本身不是错误；`fixtures/invalid/unresolved-assumption.json` 注入的错误是把同一假设改标为 `confirmed`。

每个无效夹具只注入一个故障。`fixtures/expected/` 中与无效夹具同名的文件是其诊断预言，包含且只包含一个诊断，明确给出 `code`、RFC 6901 `path` 和 `message`。

| 无效夹具 | 注入故障 | 预期代码 | 预期路径 |
| --- | --- | --- | --- |
| `missing-id.json` | 第二个任务缺少 `id` | `missing_id` | `/tasks/1/id` |
| `dangling-reference.json` | 第二个任务依赖不存在的任务 | `dangling_reference` | `/tasks/1/dependsOn/0` |
| `unresolved-assumption.json` | 未决假设被标为 `confirmed` | `assumption_must_be_pending` | `/architecture/1/status` |
| `missing-assertions.json` | 第二个任务的验收断言为空 | `missing_acceptance_assertions` | `/tasks/1/assertions` |

## 观察结果

- 使用 Python 标准库进行本地只读检查，结果为：`PASS: 1 valid multi-phase fixture; 4 single-fault invalid fixtures; 4 explicit diagnostic oracles; all IDs synthetic.`
- 检查解析了全部九份夹具/诊断 JSON，确认无效文件与诊断文件同名配对、每份诊断包含 `code`/`path`/`message`，并确认各对象 ID 和引用 ID 带有合成标识。
- 检查分别修复四个注入故障后，结果均与有效夹具完全相同，因此这些文件没有引入第二个意外故障。
- 有效夹具中的未决假设仍以 `kind: assumption`、`status: pending` 表示；夹具本身没有提供把假设自动提升为决定的机制。

## 限制

- 上述结果是夹具完整性检查，不是校验器运行结果。任务 2.1 没有实现标准库校验器、单元测试或 CLI；预期诊断是后续测试的预言，不是已观察到的诊断输出。
- 本次没有使用 JSON Schema 实现执行运行时 Schema 校验，也没有验证断言描述是否真能由某个执行器运行。
- 数据只覆盖一个虚构场景和每类一个代表故障，不能证明契约适用于真实项目或所有引用形态。

## 未验证假设

- 诊断代码、路径和消息的精确表示是否适合作为长期稳定协议，仍需任务 2.2/2.3 的校验器与 CLI 实验验证。
- 流程引用未决假设时是否需要额外发布门槛，当前契约没有表达，本任务也未作产品决策。
- 每类一个故障是否足以覆盖后续校验器分支尚未验证；其他阶段引用、重复 ID、依赖自引用和成环不在本任务范围内。
