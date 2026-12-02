"""dialogue.py 的单元测试：逐轮信息、选择项、确认动作、结束状态与共同情境对照。

测试覆盖轮次内容完整性、与 scenario 的跨引用一致性、确定性序列化，以及"不引入
网络依赖"的安全边界。
"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 scenario 与 dialogue 模块。
_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import dialogue  # noqa: E402
import scenario  # noqa: E402


class DialogueTurnTests(unittest.TestCase):
    """验证对话逐轮呈现需求信息、选择项、确认动作与结束状态。"""

    def test_transcript_is_ordered_and_complete(self):
        turns = dialogue.build_turns()
        self.assertEqual(len(turns), 9)
        self.assertEqual([turn["turn"] for turn in turns], list(range(1, 10)))
        kinds = [turn["kind"] for turn in turns]
        self.assertEqual(
            kinds,
            [
                dialogue.TURN_GREETING,
                dialogue.TURN_REQUIREMENT,
                dialogue.TURN_NODES,
                dialogue.TURN_OPTIONS,
                dialogue.TURN_CHOICE,
                dialogue.TURN_CONFIRM_REQUEST,
                dialogue.TURN_CONFIRM,
                dialogue.TURN_SUMMARY,
                dialogue.TURN_END,
            ],
        )

    def test_first_turn_is_system_greeting(self):
        first = dialogue.build_turns()[0]
        self.assertEqual(first["speaker"], dialogue.ROLE_SYSTEM)
        self.assertEqual(first["kind"], dialogue.TURN_GREETING)
        self.assertIn("REQ-UX-001", first["text"])

    def test_requirement_turn_presents_shared_requirement(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_REQUIREMENT)
        requirement = scenario.build_requirement()
        self.assertEqual(turn["requirement_id"], requirement.id)
        self.assertEqual(turn["title"], requirement.title)
        self.assertEqual(turn["text"], requirement.description)
        self.assertEqual(
            turn["acceptance_criteria"], list(requirement.acceptance_criteria)
        )

    def test_nodes_turn_presents_all_related_nodes(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_NODES)
        nodes = scenario.build_related_nodes()
        self.assertEqual({node["id"] for node in turn["nodes"]},
                         {node.id for node in nodes})
        for node in turn["nodes"]:
            self.assertIn("label", node)
            self.assertIn("kind", node)
            self.assertIn("status", node)

    def test_options_turn_presents_exactly_two_distinct_options(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_OPTIONS)
        self.assertEqual(len(turn["options"]), 2)
        self.assertEqual(len({option["id"] for option in turn["options"]}), 2)
        for option in turn["options"]:
            self.assertTrue(option["label"])
            self.assertTrue(option["rationale"])

    def test_user_choice_selects_preset_option(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_CHOICE)
        self.assertEqual(turn["speaker"], dialogue.ROLE_USER)
        self.assertEqual(turn["selected_option_id"], dialogue.PRESET_CHOICE_ID)
        self.assertEqual(turn["selected_option_id"], "OPT-B")

    def test_confirm_request_references_confirmation_branch(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_CONFIRM_REQUEST)
        branch = scenario.build_confirmation_branch()
        self.assertEqual(turn["confirmation_id"], branch.id)
        self.assertEqual(turn["text"], branch.summary)
        self.assertEqual(turn["affected_node_ids"],
                         list(branch.affected_node_ids))

    def test_user_confirm_records_confirmed_decision(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_CONFIRM)
        self.assertEqual(turn["speaker"], dialogue.ROLE_USER)
        self.assertEqual(turn["decision"], dialogue.DECISION_CONFIRMED)

    def test_summary_turn_marks_risk_as_uncertain(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_SUMMARY)
        risk = scenario.build_risk_signal()
        self.assertEqual(turn["risk_signal_id"], risk.id)
        self.assertEqual(turn["text"], risk.summary)
        self.assertEqual(turn["uncertain"], [risk.id])

    def test_end_turn_reports_confirmed_end_state(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_END)
        self.assertEqual(turn["end_state"], dialogue.END_STATE_CONFIRMED)
        self.assertIn("OPT-B", turn["text"])


class DialogueSessionTests(unittest.TestCase):
    """验证 run() 的会话摘要字段与默认确认路径。"""

    def test_run_reports_summary_fields(self):
        session = dialogue.run()
        self.assertEqual(session["version"], scenario.SCENARIO_VERSION)
        self.assertEqual(session["requirement_id"], "REQ-UX-001")
        self.assertEqual(session["chosen_option_id"], dialogue.PRESET_CHOICE_ID)
        self.assertEqual(session["confirmation_id"], "CONFIRM-UX-001")
        self.assertEqual(session["resolution"], dialogue.DECISION_CONFIRMED)
        self.assertEqual(session["end_state"], dialogue.END_STATE_CONFIRMED)
        self.assertEqual(len(session["turns"]), 9)

    def test_default_confirmation_resolves_needs_decision_to_confirmed(self):
        # 场景里的确认分支默认为待决策，对话确认后才落到 confirmed，不替用户默认拍板。
        self.assertEqual(
            scenario.build_confirmation_branch().resolution,
            scenario.CONFIRMATION_NEEDS_DECISION,
        )
        self.assertEqual(dialogue.run()["resolution"], dialogue.DECISION_CONFIRMED)


class DialogueCrossReferenceTests(unittest.TestCase):
    """验证对话轨迹与共同情境逐项对照全部命中。"""

    def test_cross_check_all_true(self):
        checks = dialogue.cross_check()
        self.assertTrue(checks)
        for name, passed in checks.items():
            self.assertTrue(passed, f"cross_check[{name!r}] 未命中")

    def test_presented_options_match_scenario(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_OPTIONS)
        scenario_ids = {option.id
                        for option in scenario.build_interpretation_options()}
        self.assertEqual({option["id"] for option in turn["options"]},
                         scenario_ids)

    def test_chosen_option_is_one_of_scenario_options(self):
        session = dialogue.run()
        scenario_ids = {option.id
                        for option in scenario.build_interpretation_options()}
        self.assertIn(session["chosen_option_id"], scenario_ids)

    def test_presented_nodes_match_scenario(self):
        turn = next(t for t in dialogue.build_turns()
                    if t["kind"] == dialogue.TURN_NODES)
        scenario_ids = {node.id for node in scenario.build_related_nodes()}
        self.assertEqual({node["id"] for node in turn["nodes"]}, scenario_ids)

    def test_confirmation_and_risk_reference_scenario(self):
        session = dialogue.run()
        self.assertEqual(session["confirmation_id"],
                         scenario.build_confirmation_branch().id)
        summary_turn = next(t for t in session["turns"]
                            if t["kind"] == dialogue.TURN_SUMMARY)
        self.assertEqual(summary_turn["risk_signal_id"],
                         scenario.build_risk_signal().id)


class DialogueDeterminismTests(unittest.TestCase):
    """验证对话轨迹与序列化结果可重复。"""

    def test_build_turns_is_deterministic(self):
        self.assertEqual(dialogue.build_turns(), dialogue.build_turns())

    def test_run_is_deterministic(self):
        self.assertEqual(dialogue.run(), dialogue.run())

    def test_serialize_is_stable(self):
        self.assertEqual(dialogue.serialize(), dialogue.serialize())

    def test_serialize_round_trips_to_json(self):
        payload = json.loads(dialogue.serialize())
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload["end_state"], dialogue.END_STATE_CONFIRMED)
        self.assertEqual(len(payload["turns"]), 9)


class DialogueNoNetworkTests(unittest.TestCase):
    """验证 dialogue 源码与运行均不引入网络依赖。"""

    def test_source_has_no_network_imports(self):
        source = Path(dialogue.__file__).read_text(encoding="utf-8")
        forbidden = (
            "import socket",
            "import urllib",
            "import http",
            "import requests",
            "urlopen",
            "socket.socket",
        )
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_playing_dialogue_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：dialogue 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            session = dialogue.run()
            self.assertEqual(len(session["turns"]), 9)
            self.assertIsInstance(dialogue.serialize(), str)
            self.assertTrue(dialogue.cross_check()["version_matches"])


if __name__ == "__main__":
    unittest.main()
