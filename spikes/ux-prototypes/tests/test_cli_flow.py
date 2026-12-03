"""验证 CLI 文本会话复用共同情境并呈现摘要、命令、预览与人工确认。"""

import json
import socket
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import cli_flow  # noqa: E402
import scenario  # noqa: E402


def _step(session, kind):
    return next(step for step in session["steps"] if step["kind"] == kind)


class CliFlowTests(unittest.TestCase):
    def test_steps_are_ordered_and_complete(self):
        steps = cli_flow.build_steps()
        self.assertEqual([step["step"] for step in steps], list(range(1, 12)))
        self.assertEqual(
            [step["kind"] for step in steps],
            [
                cli_flow.STEP_COMMAND,
                cli_flow.STEP_SUMMARY,
                cli_flow.STEP_COMMAND,
                cli_flow.STEP_RELATIONSHIPS,
                cli_flow.STEP_COMMAND,
                cli_flow.STEP_SELECTION,
                cli_flow.STEP_COMMAND,
                cli_flow.STEP_CHANGE_PREVIEW,
                cli_flow.STEP_CONFIRMATION_PROMPT,
                cli_flow.STEP_CONFIRMATION,
                cli_flow.STEP_END,
            ],
        )

    def test_summary_uses_shared_requirement_and_options(self):
        summary = _step(cli_flow.run(), cli_flow.STEP_SUMMARY)
        requirement = scenario.build_requirement()
        options = scenario.build_interpretation_options()
        self.assertEqual(summary["requirement_id"], requirement.id)
        self.assertEqual(summary["title"], requirement.title)
        self.assertEqual(summary["description"], requirement.description)
        self.assertEqual(
            summary["acceptance_criteria"], list(requirement.acceptance_criteria)
        )
        self.assertEqual(summary["option_ids"], [option.id for option in options])

    def test_commands_are_plain_text_and_reference_shared_entities(self):
        session = cli_flow.run()
        commands = [
            step["command"]
            for step in session["steps"]
            if step["kind"] == cli_flow.STEP_COMMAND
        ]
        self.assertEqual(
            commands,
            [
                "specry summary REQ-UX-001",
                "specry relationships REQ-UX-001",
                "specry select REQ-UX-001 OPT-B",
                "specry preview CONFIRM-UX-001",
            ],
        )
        self.assertTrue(all(isinstance(command, str) for command in commands))

    def test_relationships_reuse_all_shared_nodes(self):
        relationships = _step(cli_flow.run(), cli_flow.STEP_RELATIONSHIPS)
        shared_nodes = scenario.build_related_nodes()
        self.assertEqual(
            [node["id"] for node in relationships["nodes"]],
            [node.id for node in shared_nodes],
        )
        for presented, shared in zip(relationships["nodes"], shared_nodes):
            self.assertEqual(presented["label"], shared.label)
            self.assertEqual(presented["kind"], shared.kind)
            self.assertEqual(presented["relationship"], shared.relationship)
            self.assertEqual(presented["status"], shared.status)

    def test_selection_uses_preset_shared_option(self):
        selection = _step(cli_flow.run(), cli_flow.STEP_SELECTION)
        chosen = next(
            option
            for option in scenario.build_interpretation_options()
            if option.id == cli_flow.PRESET_OPTION_ID
        )
        self.assertEqual(selection["selected_option_id"], chosen.id)
        self.assertEqual(selection["rationale"], chosen.rationale)
        self.assertEqual(
            selection["affected_node_ids"], list(chosen.affected_node_ids)
        )

    def test_change_preview_uses_shared_confirmation_and_relationships(self):
        preview = _step(cli_flow.run(), cli_flow.STEP_CHANGE_PREVIEW)
        branch = scenario.build_confirmation_branch()
        nodes_by_id = {node.id: node for node in scenario.build_related_nodes()}
        self.assertEqual(preview["confirmation_id"], branch.id)
        self.assertEqual(preview["summary"], branch.summary)
        self.assertEqual(preview["affected_node_ids"], list(branch.affected_node_ids))
        self.assertEqual(
            [change["node_id"] for change in preview["changes"]],
            list(branch.affected_node_ids),
        )
        for change in preview["changes"]:
            shared = nodes_by_id[change["node_id"]]
            self.assertEqual(change["label"], shared.label)
            self.assertEqual(change["status"], shared.status)
            self.assertEqual(change["simulated_change"], "pending_confirmation")

    def test_preview_keeps_shared_risk_uncertain(self):
        preview = _step(cli_flow.run(), cli_flow.STEP_CHANGE_PREVIEW)
        risk = scenario.build_risk_signal()
        self.assertEqual(preview["risk_signal_id"], risk.id)
        self.assertEqual(preview["uncertain"], [risk.id])
        self.assertIn(risk.summary, preview["text"])

    def test_human_confirmation_follows_preview(self):
        session = cli_flow.run()
        steps = session["steps"]
        prompt = _step(session, cli_flow.STEP_CONFIRMATION_PROMPT)
        confirmation = _step(session, cli_flow.STEP_CONFIRMATION)
        self.assertLess(prompt["step"], confirmation["step"])
        self.assertEqual(confirmation["actor"], cli_flow.ACTOR_USER)
        self.assertEqual(confirmation["decision"], cli_flow.DECISION_CONFIRMED)
        self.assertEqual(
            confirmation["command"], "specry confirm CONFIRM-UX-001 --yes"
        )
        self.assertEqual(session["resolution"], cli_flow.DECISION_CONFIRMED)
        self.assertEqual(session["end_state"], cli_flow.END_STATE_CONFIRMED)

    def test_rendered_transcript_contains_all_cli_experience_elements(self):
        transcript = cli_flow.render_text()
        self.assertIsInstance(transcript, str)
        for expected in (
            "$ specry summary REQ-UX-001",
            "[摘要] REQ-UX-001",
            "[关系] REQ-UX-001",
            "[变更预览]",
            "~ NODE-CANVAS",
            "~ NODE-CLI",
            "[人工确认]",
            "$ specry confirm CONFIRM-UX-001 --yes",
            "[结束]",
        ):
            self.assertIn(expected, transcript)
        self.assertLess(transcript.index("[变更预览]"), transcript.index("[人工确认]"))

    def test_replaceable_scenario_flows_into_text(self):
        bundle = scenario.build_scenario_bundle()
        bundle["requirement"] = replace(
            bundle["requirement"], title="可替换的 Mock 标题"
        )
        transcript = cli_flow.render_text(bundle)
        self.assertIn("可替换的 Mock 标题", transcript)
        self.assertIn(bundle["requirement"].id, transcript)

    def test_cross_check_all_true(self):
        checks = cli_flow.cross_check()
        self.assertTrue(checks)
        for name, passed in checks.items():
            self.assertTrue(passed, f"cross_check[{name!r}] 未命中")


class CliFlowDeterminismTests(unittest.TestCase):
    def test_session_and_text_are_deterministic(self):
        self.assertEqual(cli_flow.run(), cli_flow.run())
        self.assertEqual(cli_flow.render_text(), cli_flow.render_text())
        self.assertEqual(cli_flow.serialize(), cli_flow.serialize())

    def test_serialization_round_trips_to_json(self):
        payload = json.loads(cli_flow.serialize())
        self.assertEqual(payload["form"], "cli")
        self.assertEqual(payload["end_state"], cli_flow.END_STATE_CONFIRMED)
        self.assertEqual(len(payload["steps"]), 11)

    def test_running_flow_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("CLI 文本模拟不应访问网络")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            self.assertEqual(len(cli_flow.build_steps()), 11)
            self.assertIsInstance(cli_flow.render_text(), str)
            self.assertTrue(cli_flow.cross_check()["relationships_match"])


if __name__ == "__main__":
    unittest.main()
