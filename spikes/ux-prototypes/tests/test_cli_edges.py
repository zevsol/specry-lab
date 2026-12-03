"""cli_flow.py 的边界测试：未知命令、空参数、确认拒绝与上下文遗漏。"""

import json
import sys
import unittest
from pathlib import Path

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import cli_flow  # noqa: E402


def _step(session, kind):
    return next(step for step in session["steps"] if step["kind"] == kind)


class CliEdgeTests(unittest.TestCase):
    def test_unknown_command_stops_without_fabricating_flow_output(self):
        session = cli_flow.run(command="specry teleport REQ-UX-001")

        self.assertEqual(session["resolution"], cli_flow.RESOLUTION_UNKNOWN_COMMAND)
        self.assertEqual(session["end_state"], cli_flow.END_STATE_STOPPED)
        self.assertIsNone(session["selected_option_id"])
        self.assertIsNone(session["confirmation_id"])
        feedback = _step(session, cli_flow.STEP_FEEDBACK)
        self.assertEqual(feedback["feedback_kind"], cli_flow.FEEDBACK_UNKNOWN_COMMAND)
        self.assertIn("未知命令", feedback["text"])
        self.assertIn("summary", feedback["text"])
        self.assertFalse(
            any(
                step["kind"]
                in (
                    cli_flow.STEP_SUMMARY,
                    cli_flow.STEP_RELATIONSHIPS,
                    cli_flow.STEP_CHANGE_PREVIEW,
                    cli_flow.STEP_CONFIRMATION,
                )
                for step in session["steps"]
            )
        )

    def test_empty_arguments_request_the_missing_command_context(self):
        for command in ("specry summary", 'specry summary ""'):
            with self.subTest(command=command):
                session = cli_flow.run(command=command)
                self.assertEqual(
                    session["resolution"], cli_flow.RESOLUTION_MISSING_ARGUMENTS
                )
                self.assertEqual(session["end_state"], cli_flow.END_STATE_NEEDS_INFO)
                feedback = _step(session, cli_flow.STEP_FEEDBACK)
                self.assertEqual(
                    feedback["feedback_kind"], cli_flow.FEEDBACK_MISSING_ARGUMENTS
                )
                self.assertEqual(feedback["usage"], "specry summary <requirement-id>")
                self.assertIn("空参数", feedback["text"])
                self.assertIn("补充必需参数", feedback["text"])
                self.assertIn("未执行任何操作", feedback["text"])

    def test_empty_command_is_also_an_explicit_missing_input_branch(self):
        for command in ("", "   ", "specry"):
            with self.subTest(command=command):
                session = cli_flow.run(command=command)
                self.assertEqual(
                    session["resolution"], cli_flow.RESOLUTION_MISSING_ARGUMENTS
                )
                self.assertEqual(session["end_state"], cli_flow.END_STATE_NEEDS_INFO)
                feedback = _step(session, cli_flow.STEP_FEEDBACK)
                self.assertEqual(feedback["usage"], "specry <command>")
                self.assertIn("缺少命令", feedback["text"])

    def test_rejected_confirmation_stops_without_registering_impact(self):
        session = cli_flow.run(decision=cli_flow.DECISION_REJECTED)

        self.assertEqual(session["resolution"], cli_flow.DECISION_REJECTED)
        self.assertEqual(session["end_state"], cli_flow.END_STATE_STOPPED)
        confirmation = _step(session, cli_flow.STEP_CONFIRMATION)
        self.assertEqual(confirmation["actor"], cli_flow.ACTOR_USER)
        self.assertEqual(confirmation["decision"], cli_flow.DECISION_REJECTED)
        self.assertEqual(
            confirmation["command"], "specry confirm CONFIRM-UX-001 --no"
        )
        feedback = _step(session, cli_flow.STEP_FEEDBACK)
        self.assertEqual(
            feedback["feedback_kind"], cli_flow.FEEDBACK_CONFIRMATION_REJECTED
        )
        self.assertIn("未登记", feedback["text"])
        end = _step(session, cli_flow.STEP_END)
        self.assertEqual(end["end_state"], cli_flow.END_STATE_STOPPED)
        self.assertIn("未登记影响", end["text"])

    def test_rejection_preserves_preview_context_while_command_errors_can_omit_it(self):
        rejected = cli_flow.run(decision=cli_flow.DECISION_REJECTED)
        rejection_feedback = _step(rejected, cli_flow.STEP_FEEDBACK)
        self.assertEqual(
            rejection_feedback["affected_node_ids"], ["NODE-CANVAS", "NODE-CLI"]
        )
        self.assertEqual(rejection_feedback["risk_signal_id"], "RISK-UX-001")

        expected_omissions = [
            "requirement_summary",
            "relationships",
            "change_preview",
            "risk_signal",
        ]
        for command in ("specry unknown", "specry summary"):
            with self.subTest(command=command):
                session = cli_flow.run(command=command)
                feedback = _step(session, cli_flow.STEP_FEEDBACK)
                self.assertEqual(feedback["omitted_context"], expected_omissions)
                self.assertEqual(len(session["steps"]), 3)

    def test_edge_feedback_outcomes_are_distinct(self):
        sessions = {
            "unknown": cli_flow.run(command="specry unknown"),
            "missing": cli_flow.run(command="specry summary"),
            "rejected": cli_flow.run(decision=cli_flow.DECISION_REJECTED),
        }
        actual = {
            name: (
                _step(session, cli_flow.STEP_FEEDBACK)["feedback_kind"],
                session["end_state"],
            )
            for name, session in sessions.items()
        }

        self.assertEqual(
            actual,
            {
                "unknown": (
                    cli_flow.FEEDBACK_UNKNOWN_COMMAND,
                    cli_flow.END_STATE_STOPPED,
                ),
                "missing": (
                    cli_flow.FEEDBACK_MISSING_ARGUMENTS,
                    cli_flow.END_STATE_NEEDS_INFO,
                ),
                "rejected": (
                    cli_flow.FEEDBACK_CONFIRMATION_REJECTED,
                    cli_flow.END_STATE_STOPPED,
                ),
            },
        )
        self.assertEqual(len(set(actual.values())), 3)

    def test_rejection_shares_the_success_prefix_through_confirmation_prompt(self):
        confirmed = cli_flow.run()
        rejected = cli_flow.run(decision=cli_flow.DECISION_REJECTED)

        self.assertEqual(rejected["steps"][:9], confirmed["steps"][:9])
        self.assertEqual(len(rejected["steps"]), 12)

    def test_edge_step_numbers_remain_ordered(self):
        sessions = (
            cli_flow.run(command="specry unknown"),
            cli_flow.run(command="specry summary"),
            cli_flow.run(decision=cli_flow.DECISION_REJECTED),
        )
        for session in sessions:
            with self.subTest(resolution=session["resolution"]):
                self.assertEqual(
                    [step["step"] for step in session["steps"]],
                    list(range(1, len(session["steps"]) + 1)),
                )

    def test_default_success_path_is_unchanged(self):
        self.assertEqual(
            cli_flow.run(), cli_flow.run(decision=cli_flow.DECISION_CONFIRMED)
        )
        self.assertEqual(len(cli_flow.run()["steps"]), 11)
        self.assertEqual(cli_flow.run()["end_state"], cli_flow.END_STATE_CONFIRMED)


class CliEdgeDeterminismTests(unittest.TestCase):
    def test_edge_sessions_and_serialization_are_deterministic(self):
        cases = (
            {"command": "specry unknown"},
            {"command": "specry summary"},
            {"decision": cli_flow.DECISION_REJECTED},
        )
        for kwargs in cases:
            with self.subTest(kwargs=kwargs):
                self.assertEqual(cli_flow.run(**kwargs), cli_flow.run(**kwargs))
                self.assertEqual(
                    cli_flow.serialize(**kwargs), cli_flow.serialize(**kwargs)
                )
                payload = json.loads(cli_flow.serialize(**kwargs))
                self.assertEqual(payload["resolution"], cli_flow.run(**kwargs)["resolution"])
                self.assertEqual(
                    cli_flow.render_text(**kwargs), cli_flow.render_text(**kwargs)
                )

    def test_unknown_decision_is_rejected_explicitly(self):
        for operation in (cli_flow.build_steps, cli_flow.run, cli_flow.serialize):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "未知确认决策"):
                    operation(decision="unknown")


if __name__ == "__main__":
    unittest.main()
