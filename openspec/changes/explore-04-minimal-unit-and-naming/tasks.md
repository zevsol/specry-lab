# 任务

## 1. 可配置样本基线

- [ ] 1.1 创建 `spikes/unit-indexing/README.md`，说明候选单元、三种编号策略、可调情境/样本规模和指标局限均为实验设定。验收：`python -c "from pathlib import Path; s=Path('spikes/unit-indexing/README.md').read_text(encoding='utf-8'); assert all(x in s for x in ('功能切片','状态机节点','技能 ID','接口契约','个人','团队','对日','不构成标准'))"`
- [ ] 1.2 创建 `spikes/unit-indexing/fixture.py` 与 `spikes/unit-indexing/tests/test_fixture.py`，生成可配置规模和候选类型的确定性 Mock 对象，覆盖同名、跨范围与跨语种样例。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_fixture.py" -v`

## 2. 层级顺序号策略

- [ ] 2.1 创建 `spikes/unit-indexing/hierarchical.py` 与 `spikes/unit-indexing/tests/test_hierarchical.py`，实现可替换的范围路径加顺序号编号样例。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_hierarchical.py" -v`
- [ ] 2.2 扩展 `spikes/unit-indexing/hierarchical.py` 与 `spikes/unit-indexing/tests/test_hierarchical_edges.py`，用插入、移动和重名输入对比编号碰撞与重排影响。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_hierarchical_edges.py" -v`

## 3. 语义路径标识策略

- [ ] 3.1 创建 `spikes/unit-indexing/semantic_path.py` 与 `spikes/unit-indexing/tests/test_semantic_path.py`，从范围及名称片段生成语义路径标识并暴露其依据。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_semantic_path.py" -v`
- [ ] 3.2 扩展 `spikes/unit-indexing/semantic_path.py` 与 `spikes/unit-indexing/tests/test_semantic_edges.py`，覆盖同名消歧、跨语种归一化和改名传播，并与顺序号结果对照。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_semantic_edges.py" -v`

## 4. 不透明 ID 与别名策略

- [ ] 4.1 创建 `spikes/unit-indexing/opaque_alias.py` 与 `spikes/unit-indexing/tests/test_opaque_alias.py`，生成稳定不透明 ID 并提供可变别名查询入口。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_opaque_alias.py" -v`
- [ ] 4.2 扩展 `spikes/unit-indexing/opaque_alias.py` 与 `spikes/unit-indexing/tests/test_alias_edges.py`，覆盖别名冲突、重命名后旧名解析和未知 ID，并与语义路径改名行为对照。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_alias_edges.py" -v`

## 5. 检索指标与情境运行

- [ ] 5.1 创建 `spikes/unit-indexing/metrics.py` 与 `spikes/unit-indexing/tests/test_metrics.py`，计算唯一性冲突率、精确命中、歧义候选数和候选扫描数，不使用墙钟时间代替指标。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_metrics.py" -v`
- [ ] 5.2 创建 `spikes/unit-indexing/runner.py` 与 `spikes/unit-indexing/tests/test_runner.py`，对同一可调数据按个人、团队、对日规范项目情境分别运行三策略并输出分项结果。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_runner.py" -v`
- [ ] 5.3 创建 `spikes/unit-indexing/cli.py` 与 `spikes/unit-indexing/tests/test_cli.py`，暴露情境、候选类型、规模和种子参数，验证相同参数输出稳定且无网络访问。验收：`python -m unittest discover -s spikes/unit-indexing/tests -p "test_cli.py" -v`

## 6. 研究报告

- [ ] 6.1 创建 `docs/research/minimal-unit-study.md`，公开生成参数、三套规则、分情境冲突/检索数据、失败样例与指标局限，避免输出单一全局工作单元或编号结论。验收：`python -m unittest discover -s spikes/unit-indexing/tests -v`；`python -c "from pathlib import Path; s=Path('docs/research/minimal-unit-study.md').read_text(encoding='utf-8'); assert all(h in s for h in ('样本与参数','候选最小单元','层级顺序号','语义路径','不透明 ID','冲突率','候选扫描','分情境结果','局限','暂定结论'))"`
