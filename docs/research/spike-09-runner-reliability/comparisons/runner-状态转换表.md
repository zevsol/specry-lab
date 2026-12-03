# runner 状态转换表：两种诊断处理策略比较

本文只记录 Spike-09 任务 1.8 的可替换 Phase-0 合成实验，不是已批准的 Specry 架构、生产 API 或诊断策略决策。比较重点是同一状态转换请求出现多个输入错误时，诊断处理方式的差异；不比较真实 runner 的性能或可靠性。

## 比较设置

两种策略读取**同一份固定夹具** `spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-comparison.json`，夹具标识为 `runner-state-transition-comparison-001`，按固定顺序包含六组输入。没有时钟、随机数、网络、外部模型或付费 API 输入。

| 策略 | 本实验中的处理规则 | 实现位置 |
| --- | --- | --- |
| `collect_all`：全量诊断 | 复用现有 `transition`：检查所有输入字段；有诊断时按 `(path, code, message)` 稳定排序。只有字段检查无诊断时才检查转换是否合法。 | `spikes/spike-09-runner-reliability/src/runner_状态转换表.py`；由 `compare_runner_状态转换表.py` 调用 |
| `fail_fast`：遇错即停 | 按 `run_id` → `from_state` → `event` → 转换合法性的固定优先级检查，在第一个错误处返回一条诊断，不继续后续检查。 | `spikes/spike-09-runner-reliability/src/compare_runner_状态转换表.py` |

两策略使用相同的候选状态、事件、转换表和诊断文本。接受时返回相同的成功对象；拒绝时都保留输入的 `from_state` 作为 `to_state`。因此，本实验隔离出的主要变量是多错误输入下的诊断数量与选择顺序，而不是状态转换规则。

## 观察结果

下表是实际执行本地比较命令得到的摘要；完整对象、诊断消息和字段值可通过文末命令重放。

| 案例与固定输入 | `collect_all` 观察 | `fail_fast` 观察 | 本例取舍 | 本例结论限制 |
| --- | --- | --- | --- | --- |
| `valid-success`：`{"run_id":"SYNTH-CMP-001","from_state":"running","event":"succeed"}` | 接受；`to_state: "succeeded"`，`is_terminal: true`。 | 与 `collect_all` 完整结果相同。 | 无诊断时两种策略没有输出差异；本例不能为诊断策略选择提供区分证据。 | 只覆盖一个同步成功转换，不覆盖失败、重试、取消、传输或持久化。 |
| `unknown-event`：`{"run_id":"SYNTH-CMP-002","from_state":"running","event":"restart"}` | 拒绝；一条 `RUNNER_UNKNOWN_EVENT`，位于 `input.event`；`to_state: "running"`。 | 与 `collect_all` 完整结果相同。 | 只有一个字段错误时，全量与单诊断输出相同，没有诊断数量取舍。 | 只覆盖未知事件，不覆盖缺失字段、非字符串事件或 malformed JSON。 |
| `terminal-conflict`：`{"run_id":"SYNTH-CMP-003","from_state":"succeeded","event":"cancel"}` | 拒绝；一条 `RUNNER_INVALID_TRANSITION`，位于 `input.event`；保留 `to_state: "succeeded"`。 | 与 `collect_all` 完整结果相同。 | 两策略都在字段有效后进入同一个转换检查；本例没有策略差异。 | 这是单请求顺序反例，不是并发终态竞态；不能据此决定完成、取消和超时的裁决规则。 |
| `empty-run-id`：`{"run_id":"","from_state":"queued","event":"dispatch"}` | 拒绝；一条 `RUNNER_INVALID_RUN_ID`，位于 `input.run_id`；`to_state: "queued"`。 | 与 `collect_all` 完整结果相同。 | 单个边界错误仍只有一个诊断，两种策略无输出差异。 | 只验证空字符串；未验证空白字符串、非字符串、缺失 `run_id` 或长度上限。 |
| `unicode-run-id`：`{"run_id":"合成运行-α","from_state":"queued","event":"dispatch"}` | 接受；Unicode 标识逐字符保留；`to_state: "running"`，`is_terminal: false`。 | 与 `collect_all` 完整结果相同。 | 合法 Unicode 输入不触发诊断，两种策略无输出差异。 | 只证明纯 Python 字典结果保留该值；未验证 Unicode 规范化等价形式、CLI/HTTP、日志或存储层。 |
| `multiple-invalid-fields`：`{"run_id":"","from_state":"paused","event":"restart"}` | 拒绝并返回 **3 条**诊断，顺序为 `RUNNER_UNKNOWN_EVENT`（`input.event`）、`RUNNER_UNKNOWN_STATE`（`input.from_state`）、`RUNNER_INVALID_RUN_ID`（`input.run_id`）；`to_state: "paused"`。 | 拒绝并只返回 **1 条** `RUNNER_INVALID_RUN_ID`（`input.run_id`），因为 `run_id` 优先级最高；`to_state: "paused"`。 | 全量策略一次暴露全部字段问题，但输出和字段检查更多；遇错即停减少本次输出并跳过后续检查，但隐藏其余问题，且首条诊断由人为优先级决定。这里的“更多/更少”是本例计数，不是性能测量。 | 只有一个固定三错误组合；不能外推到其他错误组合、实际修复效率、资源消耗、吞吐量或用户偏好，也不能据此选出生产优胜策略。 |

## 综合取舍

| 维度 | `collect_all` | `fail_fast` | 本实验能支持的结论 |
| --- | --- | --- | --- |
| 诊断完整性 | 多字段无效时返回全部字段诊断。 | 只返回优先级最高的首个诊断。 | 差异只在 `multiple-invalid-fields` 中得到直接观察。 |
| 顺序确定性 | 按 `(path, code, message)` 排序，与输入字典键顺序无关。 | 按 `run_id`、`from_state`、`event`、转换检查短路与返回。 | 两者在当前实现中均确定，但确定性的来源不同。 |
| 输出规模 | 多错误时诊断列表更长。 | 任何拒绝结果最多一条诊断。 | 本例为 3 条对 1 条；没有测量序列化字节数或传输成本。 |
| 后续检查 | 会检查所有字段，字段有错时不追加转换诊断。 | 首个错误后跳过后续字段和转换检查。 | 只观察控制流与结果；没有进行耗时或资源基准测试。 |
| 修复交互 | 可能减少反复提交以逐个发现字段错误的过程。 | 可能减少单次错误信息，但需要后续输入再次暴露被隐藏的问题。 | 前半句只是由诊断内容推导的候选取舍，未做用户或端到端修复实验。 |

**仅限本实验的结论：** 两种策略在两个合法案例和三个单错误案例中输出一致；只有固定多错误案例显示诊断数量与首条选择差异。当前证据不足以宣布任一策略更适合作为 Specry 的长期契约。

## 本地重放与实际结果

从仓库根目录执行：

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-comparison.json >/dev/null
python spikes/spike-09-runner-reliability/src/compare_runner_状态转换表.py
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

本次实际执行结果：

- 夹具解析命令退出码为 `0`，无标准输出。
- 比较脚本退出码为 `0`，输出 `runner-state-transition-comparison-001` 的六个案例及两种策略的完整 JSON 结果；上表由该输出摘要而来。
- 完整测试发现命令实际运行 **12 个测试**，结果为 **OK**。其中比较测试检查固定输入一致性、合法与单错误结果一致、多错误精确顺序、遇错即停优先级，以及本地命令 JSON 重放。
- 所有命令只读取本地文件并使用 Python 标准库，没有访问外部模型、付费 API 或公网服务。

测试位于 `spikes/spike-09-runner-reliability/tests/test_compare_runner_状态转换表.py`；既有转换行为仍由 `test_runner_状态转换表.py` 覆盖。

## 结论限制

- 样本是六组人工固定合成输入，不代表真实请求分布，也不覆盖所有状态/事件笛卡尔积。
- 实验只比较进程内纯数据函数；未验证 CLI/HTTP parity、并发、持久化、取消传播、子进程回收或崩溃恢复。
- `collect_all` 复用现有原型，`fail_fast` 是本任务的独立实验实现；复用私有候选表保证本次输入规则一致，但不构成稳定模块接口。
- 本任务没有进行性能基准；不得把诊断条数或“跳过后续检查”转换成速度、成本或资源优势结论。
- 本文没有修改现有状态转换规则，也没有解决证据基线中记录的终态竞态未知项。

## 未验证假设

- `run_id` → `from_state` → `event` → 转换检查的遇错即停优先级只是可重复实验选择，是否符合产品诊断需求尚未验证。
- 全量诊断是否更能帮助调用方修复输入、单诊断是否更易理解，均未通过真实调用方或用户研究验证。
- `(path, code, message)` 排序与遇错即停优先级能否跨 CLI、HTTP 和未来存储层保持一致，尚未通过 adapter parity 或端到端实验验证。
- 两策略在更大输入、更复杂 schema 或并发请求下是否仍只有本文观察到的差异，尚未验证。
