# 任务

## 1. 共同比较基线

- [x] 1.1 创建 `spikes/dataflow-sandbox/README.md`，说明三种事实源为待比较假设、共同 Mock 输入和不固定文档数量/格式的原则。验收：`python -c "from pathlib import Path; s=Path('spikes/dataflow-sandbox/README.md').read_text(encoding='utf-8'); assert all(x in s for x in ('JSON','Markdown','对话流','不预设','Mock'))"`
- [x] 1.2 创建 `spikes/dataflow-sandbox/fixture.py` 与 `spikes/dataflow-sandbox/tests/test_fixture.py`，提供可替换的需求事实、实现状态、修改事件和一条冲突记录，并验证 fixture 可重复序列化。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_fixture.py" -v`

## 2. 结构化 JSON / 图谱方案

- [x] 2.1 创建 `spikes/dataflow-sandbox/json_graph.py` 与 `spikes/dataflow-sandbox/tests/test_json_graph.py`，用 JSON 风格节点/关系保存共同 fixture 并生成只读视图。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_json_graph.py" -v`
- [x] 2.2 扩展 `spikes/dataflow-sandbox/json_graph.py` 与 `spikes/dataflow-sandbox/tests/test_json_graph_edges.py`，验证事实修改后的关系传播、重复更新幂等及未知引用错误，并记录需要显式编辑的对象数。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_json_graph_edges.py" -v`

## 3. Markdown + 局部元数据方案

- [x] 3.1 创建 `spikes/dataflow-sandbox/markdown_hybrid.py` 与 `spikes/dataflow-sandbox/tests/test_markdown_hybrid.py`，用普通文本和局部结构化标记表达同一 fixture，并提取实验视图。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_markdown_hybrid.py" -v`
- [x] 3.2 扩展 `spikes/dataflow-sandbox/markdown_hybrid.py` 与 `spikes/dataflow-sandbox/tests/test_markdown_edges.py`，覆盖缺失标记、重复引用、手工文本与结构化标记冲突，并对照 JSON 方案的显式更新步骤。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_markdown_edges.py" -v`

## 4. 对话流增量沉淀方案

- [ ] 4.1 创建 `spikes/dataflow-sandbox/conversation_log.py` 与 `spikes/dataflow-sandbox/tests/test_conversation_log.py`，以结构化 Mock 事件追加事实增量并按需重建当前视图。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_conversation_log.py" -v`
- [ ] 4.2 扩展 `spikes/dataflow-sandbox/conversation_log.py` 与 `spikes/dataflow-sandbox/tests/test_conversation_edges.py`，覆盖重复/乱序事件、修正和待确认冲突，并与另外两种方案对照回溯步骤。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_conversation_edges.py" -v`

## 5. 漂移探针与对照入口

- [ ] 5.1 创建 `spikes/dataflow-sandbox/drift_probe.py` 与 `spikes/dataflow-sandbox/tests/test_drift_probe.py`，只依据显式 Mock 关联发现过期、缺失或不一致标记，并证明未登记的关系不可被探针推断。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_drift_probe.py" -v`
- [ ] 5.2 创建 `spikes/dataflow-sandbox/runner.py` 与 `spikes/dataflow-sandbox/tests/test_comparison.py`，对共同事件输出三方案的变更轨迹、人工操作计数、视图结果与漂移可见性。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_comparison.py" -v`
- [ ] 5.3 创建 `spikes/dataflow-sandbox/cli.py` 与 `spikes/dataflow-sandbox/tests/test_cli.py`，提供本地单方案/并列演示入口，验证未知方案时报错且不访问外部服务。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -p "test_cli.py" -v`

## 6. 评估报告

- [ ] 6.1 创建 `docs/research/dataflow-paradigms.md`，记录共同样例、人工操作计数口径、维护啰嗦度、变更传播、漂移探针可见性、结论与生产外推限制；不选择默认事实源。验收：`python -m unittest discover -s spikes/dataflow-sandbox/tests -v`；`python -c "from pathlib import Path; s=Path('docs/research/dataflow-paradigms.md').read_text(encoding='utf-8'); assert all(h in s for h in ('共同样例','方案对照','维护步骤','代码脱节','评估结论','未决问题'))"`
