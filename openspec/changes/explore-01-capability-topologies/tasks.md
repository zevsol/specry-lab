# 任务

## 1. 共用实验基线

- [x] 1.1 创建 `spikes/topology-lab/README.md`，说明三种拓扑是可替换假设、共用 Mock 基线及本地运行方式，并列出对照维度。验收：`python -c "from pathlib import Path; s=Path('spikes/topology-lab/README.md').read_text(encoding='utf-8'); assert all(x in s for x in ('Pipeline','Blackboard','Composable Skills','假设','不构成'))"`
- [x] 1.2 创建 `spikes/topology-lab/fixtures.py` 与 `spikes/topology-lab/tests/test_fixtures.py`，提供同一合成需求、假设动作表及可复用 Mock 状态，并验证 fixture 稳定且不访问网络。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_fixtures.py" -v`

## 2. Pipeline 对照样例

- [x] 2.1 创建 `spikes/topology-lab/pipeline.py` 与 `spikes/topology-lab/tests/test_pipeline.py`，模拟有序状态传递并输出阶段轨迹；记录 Pipeline 的连接顺序。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_pipeline.py" -v`
- [x] 2.2 扩展 `spikes/topology-lab/pipeline.py` 与 `spikes/topology-lab/tests/test_pipeline_failures.py`，用注入 Mock 覆盖中间动作失败、短路与替换一步的影响，并与 happy path 轨迹对照。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_pipeline_failures.py" -v`

## 3. Blackboard / 事件驱动对照样例

- [x] 3.1 创建 `spikes/topology-lab/blackboard.py` 与 `spikes/topology-lab/tests/test_blackboard.py`，模拟共享状态写入、订阅和事件消费，并记录消费轨迹。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_blackboard.py" -v`
- [x] 3.2 扩展 `spikes/topology-lab/blackboard.py` 与 `spikes/topology-lab/tests/test_blackboard_edges.py`，以 Mock 覆盖重复事件、无人订阅和循环触发，并与 Pipeline 的失败表现作可复核对照。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_blackboard_edges.py" -v`

## 4. Composable Skills 对照样例

- [x] 4.1 创建 `spikes/topology-lab/skills.py` 与 `spikes/topology-lab/tests/test_skills.py`，模拟按需求选择并组合假设动作，验证最终语义状态可与前两种拓扑比较。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_skills.py" -v`
- [x] 4.2 扩展 `spikes/topology-lab/skills.py` 与 `spikes/topology-lab/tests/test_skills_edges.py`，覆盖动作缺失、组合顺序不兼容和可替换动作，并记录其配置/选择成本。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_skills_edges.py" -v`

## 5. 壳子接入与横向比较

- [x] 5.1 创建 `spikes/topology-lab/shell_adapters.py` 与 `spikes/topology-lab/tests/test_shell_adapters.py`，用纯 Mock 适配请求/响应、逐轮输入、节点选择及 IDE 检查事件等调用形状；比较每类适配所需转换点，不把它们固化为产品形态。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_shell_adapters.py" -v`
- [x] 5.2 创建 `spikes/topology-lab/runner.py` 与 `spikes/topology-lab/tests/test_equivalence.py`，使用同一 fixture 运行三种拓扑并汇总最终状态、轨迹差异和失败结果。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_equivalence.py" -v`
- [x] 5.3 创建 `spikes/topology-lab/cli.py` 与 `spikes/topology-lab/tests/test_cli.py`，提供选择某一拓扑或并列运行全部拓扑的本地入口，并验证未知选项返回可读错误。验收：`python -m unittest discover -s spikes/topology-lab/tests -p "test_cli.py" -v`

## 6. 研究结论

- [x] 6.1 创建 `docs/research/topology-comparison.md`，逐项对照灵活性、复杂度、可观察性和壳子接入成本，标明证据/推断/未决项与样例限制；用中文给出非排他的暂定结论。验收：`python -m unittest discover -s spikes/topology-lab/tests -v`；`python -c "from pathlib import Path; s=Path('docs/research/topology-comparison.md').read_text(encoding='utf-8'); assert all(h in s for h in ('假设与输入','Pipeline','Blackboard','Composable Skills','成本对照','未决问题','不构成架构决定'))"`
