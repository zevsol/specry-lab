# 任务 2.2：标准库校验器实验

## 范围与接口

`spikes/spike-03-decomposer-contract/validator.py` 提供只读接口 `validate_document(document)`，返回诊断字典列表；每项包含 `code`、RFC 6901 `path` 和 `message`。实现仅使用 Python 标准库，不修改输入，不自动修复引用或状态，也不提供 CLI。

本次实现的契约子集包括：

- 根阶段数组、记录对象、必填 ID/文本及断言字段的结构检查；
- 引用数组、重复引用，以及 Idea → Architecture → Flow → Task 和任务依赖的目标存在性检查；
- 外部技能/平台引用的字符串数组形状检查，不解析其外部定义；
- `decision + confirmed` 与 `assumption/question + pending` 的状态一致性检查；
- 每项任务至少一项验收断言，以及断言的操作描述和可观察结果字段。

诊断按遍历顺序生成。所有对象 ID 先收集，再检查任务依赖，因此合法的前向依赖不会被误报为悬空引用。

## 观察结果

以下均为本地合成数据的实际运行结果，不是产品建议：

- 从仓库根目录运行 `python -I -m unittest discover -s spikes/spike-03-decomposer-contract/tests -v`，结果为 `Ran 7 tests`、`OK`。
- `multi-phase.json` 返回空诊断列表；其中 `assumption.synthetic.review-window` 仍保持 `kind: assumption`、`status: pending`，校验前后完整输入相等。
- 四个无效夹具分别返回与 `fixtures/expected/` 完全一致的诊断列表，没有增加或省略诊断：
  - 缺失任务 ID：`missing_id`，路径 `/tasks/1/id`，消息指出 `/tasks/1`；
  - 悬空任务依赖：`dangling_reference`，路径 `/tasks/1/dependsOn/0`，消息指出任务 ID 和缺失依赖 ID；
  - 假设被标为已确认：`assumption_must_be_pending`，路径 `/architecture/1/status`，消息指出假设 ID；
  - 空验收断言：`missing_acceptance_assertions`，路径 `/tasks/1/assertions`，消息指出任务 ID。
- 对有效夹具删除第二个任务的整个 `assertions` 字段，也得到同一 `missing_acceptance_assertions` 诊断，区分了“字段不存在”的运行分支与现有夹具的“数组为空”分支。
- 将两个有效任务倒序后仍返回空诊断列表，验证了前向依赖检查。
- 每个无效夹具测试都比较校验前后的完整输入，未观察到原地状态提升或其他数据修改。
- 测试没有调用外部模型、付费 API 或公网服务。

## 限制

- 这是针对已说明子集的手写校验器，不是通用 JSON Schema 执行器；未覆盖 `additionalProperties`、根 `ideas` 至少一项、对象 ID 重复等全部 Schema/数据质量约束。
- 未实现任务自依赖或依赖环检测，未验证技能/平台 ID 是否存在于注册表，也未执行验收断言。
- 当前证据只来自一个有效夹具、四个单故障夹具和两个内联合成变体，不能推断对真实项目或任意 malformed JSON 的适用性。
- 本任务没有实现 CLI、退出码或 CLI 输出排序；这些仍属于任务 2.3。
- 精确消息目前用于固定夹具回归测试，不代表诊断协议已经稳定。

## 未验证假设

- `code`/RFC 6901 路径/中文消息是否适合长期机器与人工消费，尚未经过 CLI 或使用者评估。
- `kind` 与 `status` 双字段是否能长期避免未决信息被提升，尚未经过真实拆解流程验证。
- 流程引用未决假设时是否需要额外发布门槛，仍未决定；本校验器只拒绝状态矛盾，不禁止合法的未决引用。
- ID 唯一性作用域、依赖环规则和外部引用注册来源均未确定，不应从本 Spike 推断生产架构。
