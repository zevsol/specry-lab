# runner 状态转换表：阶段 findings

本文汇总 Spike-09 任务 1.1—1.9 的可替换 Phase-0 证据，并记录任务 1.10 的实际验收结果。所有状态名、事件名、诊断码和处理策略都只是本地合成原型的实验契约，**不是已批准的 Specry 架构、生产 API 或长期 runner 状态模型**。

## 结论摘要

当前纯 Python 原型定义了五条合法转换，并能对未知状态、未知事件、空 `run_id` 和非法转换返回确定性的结构化诊断。有效、无效、边界、多诊断排序、两种诊断策略及规模阶梯均有本地测试或机器可读产物支持。

该结论只适用于当前进程内纯数据函数和固定合成输入。它没有证明真实 runner 的异步生命周期、并发终态唯一性、取消或超时传播、重试、持久化、子进程清理、崩溃恢复及 CLI/HTTP 端到端一致性。

## 支持证据

### 1. 仓库与契约观察

| 来源 | 观察 | 证据边界 |
| --- | --- | --- |
| `openspec/changes/spike-09-runner-reliability/specs/headless-runner-lifecycle/spec.md:9-52` | 探索契约要求合成证据可复现、失败可诊断、结论边界可见、测试可本地运行且无外部副作用。 | 这是本 Spike 的验收约束，不是既有产品行为。 |
| `docs/research/spike-09-runner-reliability/topics/runner-状态转换表.md:7-32` | 前序 Spike-04 只提供同步、短生命周期的核心结果及 CLI/HTTP 映射旁证；五条状态转换被明确列为候选基线。 | 不能把同步成功/失败结果反推为已经存在的异步状态机。 |
| `spikes/spike-09-runner-reliability/src/runner_状态转换表.py:1-9` | `_TRANSITIONS` 静态列出五条合法转换，`_STATES` 列出 `queued`、`running` 和四个候选终态，`_EVENTS` 列出五个候选事件。 | 静态实现表不等于所有转换均已获得动态测试覆盖。 |
| `spikes/spike-09-runner-reliability/src/runner_状态转换表.py:12-83` | `transition` 接受单请求字典；字段有效但组合不在表中时返回 `RUNNER_INVALID_TRANSITION`，拒绝结果保留 `from_state` 为 `to_state`，诊断按 `(path, code, message)` 排序。 | 这是单函数输出规则，不证明外部状态存储没有被修改。 |

### 2. 候选状态转换表与实际覆盖

下表把静态实现和本次测试证据分开，避免把“代码中存在”写成“所有路径均已验证”。

| 当前状态 | 事件 | 下一状态 | 终态 | 静态证据 | 当前动态证据 |
| --- | --- | --- | --- | --- | --- |
| `queued` | `dispatch` | `running` | 否 | `src/runner_状态转换表.py:2` | `tests/test_runner_状态转换表.py:103-124` 用 Unicode `run_id` 对完整成功对象作精确相等断言。 |
| `running` | `succeed` | `succeeded` | 是 | `src/runner_状态转换表.py:3` | `fixtures/runner-状态转换表-valid.json` 固定完整输入和预期；`tests/test_runner_状态转换表.py:14-20` 精确比较实际结果。 |
| `running` | `fail` | `failed` | 是 | `src/runner_状态转换表.py:4` | **没有该合法转换的独立精确结果单测。** |
| `running` | `cancel` | `cancelled` | 是 | `src/runner_状态转换表.py:5` | **没有该合法转换的独立精确结果单测。** `succeeded + cancel` 只覆盖非法转换。 |
| `running` | `timeout` | `timed_out` | 是 | `src/runner_状态转换表.py:6` | **没有该合法转换的独立精确结果单测。** |

上述 `src/...` 与 `tests/...` 缩写均位于 `spikes/spike-09-runner-reliability/` 下。字段有效但未列在 `_TRANSITIONS` 中的组合会进入 `RUNNER_INVALID_TRANSITION` 分支；目前只有 `succeeded + cancel` 获得完整拒绝对象测试，并未穷举全部状态/事件笛卡尔积。

### 3. 本地合成实验观察

| 证据 | 已观察结果 | 限制 |
| --- | --- | --- |
| `fixtures/runner-状态转换表-invalid.json`；`tests/test_runner_状态转换表.py:22-47` | 未知事件 `restart` 被拒绝；精确诊断为 `RUNNER_UNKNOWN_EVENT`，位置为 `input.event`，`to_state` 保持 `running`。 | 只覆盖一个未知字符串事件，不覆盖 malformed JSON 或所有错误类型。 |
| `tests/test_runner_状态转换表.py:49-74` | `succeeded + cancel` 返回 `RUNNER_INVALID_TRANSITION`，保留 `succeeded`。 | 这是顺序非法转换，不是同时完成/取消的并发竞态。 |
| `tests/test_runner_状态转换表.py:76-124` | 空 `run_id` 返回 `RUNNER_INVALID_RUN_ID`；`合成运行-α` 被接受并逐字符保留。 | 未覆盖空白字符串、长度上限、Unicode 规范化等价形式或 adapter/存储层。 |
| `tests/test_runner_状态转换表.py:126-164` | 多字段错误的诊断顺序不随输入字典键顺序改变。 | 只覆盖固定错误组合，不证明所有未来诊断的全序契约。 |
| `fixtures/runner-状态转换表-comparison.json`；`src/compare_runner_状态转换表.py:22-94`；`tests/test_compare_runner_状态转换表.py:27-121` | 两个合法案例和三个单错误案例中，`collect_all` 与 `fail_fast` 输出一致；固定三错误案例中分别返回三条和一条诊断，且比较脚本可由子进程重放为 JSON。 | 只说明该六案例样本的诊断数量和优先级差异，不足以选择生产优胜策略。 |
| `benchmarks/bench_runner_状态转换表.py:16-89`；`tests/test_bench_runner_状态转换表.py:15-91` | 默认配置为 100、1000、10000 次独立调用且各重复三次；测试验证确定性计数、部分夹具周期、非法阶梯和本地 JSON 输出。 | 调用次数不是并发数或真实项目数；计数一致不等于真实 runner 可靠。 |

已有机器可读产物 `spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json:14-155` 记录了默认规模的三轮结果。每轮分类计数如下；这是对该产物的静态读取，不是本次任务重新测量的性能结果。

| 每轮调用数 | 接受 / 拒绝 | 接受且进入终态 | 诊断数 |
| ---: | ---: | ---: | ---: |
| 100 | 33 / 67 | 17 | 99 |
| 1000 | 333 / 667 | 167 | 999 |
| 10000 | 3333 / 6667 | 1667 | 9999 |

这些计数来自六个固定案例的循环复制。已有耗时值受共享环境和测量方法限制，不能据此宣称线性扩展、稳定吞吐量、性能预算或容量目标。

## 本次任务的实际测试观察

从仓库根目录实际执行：

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

结果为 **Ran 17 tests，OK**。其中包括 6 个核心转换测试、6 个诊断策略比较测试和 5 个规模阶梯测试；没有跳过或失败项。测试只读取本地合成文件并调用 Python 标准库，没有访问外部模型、付费 API 或公网服务。全套通过不消除上文明确列出的合法 `fail`、`cancel`、`timeout` 覆盖缺口。

## 未验证假设

以下是仍需实验验证的假设，不是观察结果或既定决策：

- **A01：传输无关假设。** 单一纯数据转换器足以表达 CLI 与 HTTP 共用的逻辑状态；当前没有 adapter parity 测试。
- **A02：事件完备性假设。** 五个事件足以表达首轮顺序成功/失败路径，但是否足以表达瞬时失败、永久失败和重试尚未验证。
- **A03：拒绝语义假设。** 拒绝结果中保留 `from_state` 是否足以代表真实 runner 的原状态未变，需要带状态存储和副作用的实验验证。
- **A04：标识约束假设。** `run_id` 只需是非空字符串、无需长度或字符集限制仍是候选选择；当前 Unicode 结果只证明 Python 字典输出保留该值。
- **A05：跨层确定性假设。** 当前诊断排序和 `fail_fast` 优先级能否跨 CLI、HTTP、序列化及未来存储层保持一致，尚未验证。
- **A06：负载代表性假设。** 六案例混合比例及独立调用次数是否能代表未来真实负载或有效容量维度，尚未验证。

## 限制

- 当前证据来自静态代码、固定合成夹具、进程内单元测试和已有本地基准产物，不来自真实项目、真实用户或生产 runner。
- 原型是无持久化的单请求纯函数；基准中的重复 `run_id` 也只是独立字典调用，没有验证幂等、事件序列或状态延续。
- 当前实现直接索引 `run_id`、`from_state`、`event`；缺失字段时的结构化诊断契约没有定义或测试。全套测试也没有穷举所有合法/非法状态事件组合。
- 比较实验只隔离诊断收集策略，没有测量修复效率、用户偏好、序列化成本或生产资源收益。
- 默认基准没有预热、CPU 隔离、垃圾回收控制或统计显著性分析；其纳秒耗时不适合跨机器比较。
- 本 findings 没有批准或选定长期状态模型、诊断策略、重试策略、adapter 契约或性能门槛。

## 未决项

| ID | 未决问题 | 当前缺口 |
| --- | --- | --- |
| U01 | 同一运行在完成、取消和超时竞态中如何裁决唯一终态？ | 没有事件排序、并发或原子性实验；不能推断“先到者优先”或“完成优先”。 |
| U02 | 终态是否允许重试，瞬时/永久失败及重复 idempotency key 如何处理？ | 当前表不包含重试事件或幂等状态，重复标识仅在独立基准调用中出现。 |
| U03 | 同一 synthetic request 在 CLI 与 HTTP 中是否产生相同逻辑结果和错误码？ | 当前只测试纯数据函数及本地脚本，没有组合两个 adapter 的 parity 测试。 |
| U04 | 超时、取消和异常后如何保证子进程及 runner 收尾状态可预测？ | 没有 dispatch 到取消/收尾的端到端故障注入，也没有资源回收证据。 |
| U05 | 缺字段、额外字段、全部非法组合及更多标识边界应采用什么完整输入契约？ | 目前只覆盖已列出的固定案例，不能外推到完整 schema。 |
| U06 | 哪些诊断策略、标识规则和性能指标适合长期产品？ | 没有真实调用方、受控性能实验或独立架构决策。 |

## 复现命令

以下命令均从仓库根目录执行，只使用本地文件和 Python 标准库。

### 1. 解析三份合成夹具

```sh
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-valid.json >/dev/null
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-invalid.json >/dev/null
python -m json.tool spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-comparison.json >/dev/null
```

### 2. 重放诊断策略比较

```sh
python spikes/spike-09-runner-reliability/src/compare_runner_状态转换表.py
```

脚本向 stdout 输出六个案例及两种策略的完整 JSON 结果；多错误案例可用于核对三条与一条诊断的差异。

### 3. 重放默认规模阶梯而不覆盖已有结果文件

```sh
python spikes/spike-09-runner-reliability/benchmarks/bench_runner_状态转换表.py \
  --scales 100 1000 10000 --repetitions 3
```

省略 `--output` 时只写 stdout。规模、接受/拒绝计数和诊断计数应与上表一致；`elapsed_ns` 是每次重新测量的值，不要求逐值相同。

### 4. 运行完整测试套件

```sh
python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
```

当前检出的判定结果为 17 个测试全部通过并报告 `OK`。

### 5. 核对本文引用的夹具、代码和结果产物

```sh
python - <<'PY'
from pathlib import Path

paths = [
    "spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-valid.json",
    "spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-invalid.json",
    "spikes/spike-09-runner-reliability/fixtures/runner-状态转换表-comparison.json",
    "spikes/spike-09-runner-reliability/src/runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/src/compare_runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/tests/test_runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/tests/test_compare_runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/tests/test_bench_runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/benchmarks/bench_runner_状态转换表.py",
    "spikes/spike-09-runner-reliability/benchmarks/results/runner-状态转换表.json",
]
missing = [path for path in paths if not Path(path).is_file()]
if missing:
    raise SystemExit("missing: " + ", ".join(missing))
print(f"verified {len(paths)} referenced files")
PY
```

本次任务按同一清单核对，10 个引用文件均存在。
