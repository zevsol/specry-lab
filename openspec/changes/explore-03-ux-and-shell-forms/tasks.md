# 任务

## 1. 共用体验情境

- [x] 1.1 创建 `spikes/ux-prototypes/README.md`，说明四种形态是非穷尽体验假设、共同输入和本地会话脚本运行方式。验收：`python -c "from pathlib import Path; s=Path('spikes/ux-prototypes/README.md').read_text(encoding='utf-8'); assert all(x in s for x in ('对话','CLI','画布','后台护栏','不代表最终产品'))"`
- [x] 1.2 创建 `spikes/ux-prototypes/scenario.py` 与 `spikes/ux-prototypes/tests/test_scenario.py`，提供同一 Mock 需求、分支选项、人工确认、关联节点及风险信号。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_scenario.py" -v`

## 2. 对话分诊体验

- [x] 2.1 创建 `spikes/ux-prototypes/dialogue.py` 与 `spikes/ux-prototypes/tests/test_dialogue.py`，输出逐轮信息、选择项、确认动作和结束状态，并与共同情境对照。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_dialogue.py" -v`
- [x] 2.2 扩展 `spikes/ux-prototypes/dialogue.py` 与 `spikes/ux-prototypes/tests/test_dialogue_edges.py`，模拟拒绝、取消和缺失回答；对照它们分别造成的停止、等待或补充信息反馈。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_dialogue_edges.py" -v`

## 3. CLI 开发者流体验

- [x] 3.1 创建 `spikes/ux-prototypes/cli_flow.py` 与 `spikes/ux-prototypes/tests/test_cli_flow.py`，用纯文本模拟摘要、命令、变更预览及人工确认，并复用共同关系输入。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_cli_flow.py" -v`
- [x] 3.2 扩展 `spikes/ux-prototypes/cli_flow.py` 与 `spikes/ux-prototypes/tests/test_cli_edges.py`，覆盖未知命令、空参数和确认拒绝；对照命令式反馈遗漏上下文的风险。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_cli_edges.py" -v`

## 4. 全局节点画布体验

- [x] 4.1 创建 `spikes/ux-prototypes/canvas_flow.py` 与 `spikes/ux-prototypes/tests/test_canvas_flow.py`，输出节点/边 JSON、选择节点及展开关联的模拟事件。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_canvas_flow.py" -v`
- [ ] 4.2 扩展 `spikes/ux-prototypes/canvas_flow.py` 与 `spikes/ux-prototypes/tests/test_canvas_edges.py`，覆盖孤立节点、错误关联及未确认选择；对照画布总览与局部信息遮蔽的得失。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_canvas_edges.py" -v`

## 5. 隐形后台护栏体验

- [ ] 5.1 创建 `spikes/ux-prototypes/background_guard.py` 与 `spikes/ux-prototypes/tests/test_background_guard.py`，依据显式 Mock 风险事件输出触发依据、提示时机和用户后续动作。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_background_guard.py" -v`
- [ ] 5.2 扩展 `spikes/ux-prototypes/background_guard.py` 与 `spikes/ux-prototypes/tests/test_background_edges.py`，模拟无风险、重复告警和漏掉未登记风险，并对照静默与可见提醒的打扰/漏报代价。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_background_edges.py" -v`

## 6. 并列播放与研究结论

- [ ] 6.1 创建 `spikes/ux-prototypes/runner.py` 与 `spikes/ux-prototypes/tests/test_runner.py`，提供单形态或四形态并列播放入口，检查相同情境下的用户动作、反馈和结束状态可对照。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -p "test_runner.py" -v`
- [ ] 6.2 创建 `docs/research/ux-form-factors.md`，按适用人群假设、信息架构、决策负担、反馈速度、瓶颈和待真人验证问题对比四种形态，不宣布唯一产品形态。验收：`python -m unittest discover -s spikes/ux-prototypes/tests -v`；`python -c "from pathlib import Path; s=Path('docs/research/ux-form-factors.md').read_text(encoding='utf-8'); assert all(h in s for h in ('对话分诊','CLI','节点画布','后台护栏','适用人群','体验瓶颈','真人验证','不构成产品决定'))"`
