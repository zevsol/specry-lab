# 任务

## 1. 案例目录与红队说明

- [x] 1.1 创建 `spikes/redteam-cases/README.md`，说明本地 Mock 范围、八类失败输入、探针只读和非穷尽/非产品架构声明。验收：`python -c "from pathlib import Path; s=Path('spikes/redteam-cases/README.md').read_text(encoding='utf-8'); assert all(x in s for x in ('八类','Mock','只读','不穷尽','不代表'))"`
- [x] 1.2 创建 `spikes/redteam-cases/cases.py` 与 `spikes/redteam-cases/tests/test_case_catalog.py`，定义八个具唯一 ID、注入条件、预期信号及盲区的确定性案例。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_case_catalog.py" -v`

## 2. 拆解与上下文失控探针

- [x] 2.1 创建 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_overdecomposition.py`，检测无独立验收价值的碎片化 Mock 叶任务并与正常切分样例对照。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_overdecomposition.py" -v`
- [x] 2.2 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_context_loss.py`，检测交接中缺失的约束/决策字段，返回证据位置且不补造信息。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_context_loss.py" -v`

## 3. 一致性与依赖失控探针

- [x] 3.1 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_spec_drift.py`，比较 Mock 规格状态与实现标记并报告差异字段。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_spec_drift.py" -v`
- [x] 3.2 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_dependency_cycle.py`，定位 Mock 有向依赖环及阻塞节点，同时测试无环对照输入。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_dependency_cycle.py" -v`
- [x] 3.3 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_silent_assumption.py`，识别未确认解释被标作既定决定的情形并列出受影响产物。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_silent_assumption.py" -v`

## 4. 并行与证据失控探针

- [x] 4.1 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_parallel_conflict.py`，检测对同一 Mock 文件/字段的互斥写入并保留双方值、不自动合并。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_parallel_conflict.py" -v`
- [x] 4.2 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_stale_evidence.py`，对比输入版本与结论引用版本，检出过期证据并测试版本相符的对照。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_stale_evidence.py" -v`
- [x] 4.3 扩展 `spikes/redteam-cases/probes.py` 与 `spikes/redteam-cases/tests/test_false_green.py`，区分测试通过、验收覆盖和完成声明证据，检出假绿/虚假完成。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_false_green.py" -v`

## 5. 汇总与缓解研究

- [ ] 5.1 创建 `spikes/redteam-cases/runner.py` 与 `spikes/redteam-cases/tests/test_runner.py`，按稳定案例顺序运行探针，输出类别、证据、置信/不确定状态及可供人评估的缓解选项；验证运行不修改输入。验收：`python -m unittest discover -s spikes/redteam-cases/tests -p "test_runner.py" -v`
- [ ] 5.2 创建 `docs/research/failure-modes-mitigation.md`，逐案记录触发、最小探针、命中/漏检、残余风险、缓解选项和人类决策点，并声明样例非穷尽。验收：`python -m unittest discover -s spikes/redteam-cases/tests -v`；`python -c "from pathlib import Path; s=Path('docs/research/failure-modes-mitigation.md').read_text(encoding='utf-8'); assert all(h in s for h in ('过度拆解','上下文丢失','规格/实现漂移','循环依赖','静默假设','并行修改冲突','证据过期','验证假绿','漏检','残余风险','不穷尽'))"`
