"""dialogue.py 的边界测试：拒绝、取消与缺失确认回答产生不同反馈。"""

import json
import sys
import unittest
from pathlib import Path

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import dialogue  # noqa: E402


def _turn_by_kind(session, kind):
    return next(turn for turn in session["turns"] if turn["kind"] == kind)


class DialogueEdgeTests(unittest.TestCase):
    def test_rejection_stops_dialogue_without_registering_impact(self):
        session = dialogue.run(decision=dialogue.DECISION_REJECTED)

        self.assertEqual(session["resolution"], dialogue.DECISION_REJECTED)
        self.assertEqual(session["end_state"], dialogue.END_STATE_STOPPED)
        confirm = _turn_by_kind(session, dialogue.TURN_CONFIRM)
        self.assertEqual(confirm["speaker"], dialogue.ROLE_USER)
        self.assertEqual(confirm["decision"], dialogue.DECISION_REJECTED)
        feedback = _turn_by_kind(session, dialogue.TURN_FEEDBACK)
        self.assertEqual(feedback["feedback_kind"], dialogue.FEEDBACK_STOP)
        self.assertIn("停止", feedback["text"])
        end = _turn_by_kind(session, dialogue.TURN_END)
        self.assertEqual(end["end_state"], dialogue.END_STATE_STOPPED)
        self.assertIn("未采纳", end["text"])
        self.assertFalse(
            any(turn["kind"] == dialogue.TURN_SUMMARY for turn in session["turns"])
        )

    def test_cancellation_waits_and_preserves_choice(self):
        session = dialogue.run(decision=dialogue.DECISION_CANCELLED)

        self.assertEqual(session["resolution"], dialogue.DECISION_CANCELLED)
        self.assertEqual(session["end_state"], dialogue.END_STATE_WAITING)
        self.assertEqual(session["chosen_option_id"], dialogue.PRESET_CHOICE_ID)
        confirm = _turn_by_kind(session, dialogue.TURN_CONFIRM)
        self.assertEqual(confirm["decision"], dialogue.DECISION_CANCELLED)
        feedback = _turn_by_kind(session, dialogue.TURN_FEEDBACK)
        self.assertEqual(feedback["feedback_kind"], dialogue.FEEDBACK_WAIT)
        self.assertIn("等待", feedback["text"])
        self.assertIn("保留当前选择", feedback["text"])
        end = _turn_by_kind(session, dialogue.TURN_END)
        self.assertEqual(end["end_state"], dialogue.END_STATE_WAITING)
        self.assertIn("稍后重新确认", end["text"])

    def test_missing_answer_requests_supplementary_information(self):
        session = dialogue.run(decision=dialogue.DECISION_MISSING)

        self.assertEqual(session["resolution"], dialogue.DECISION_MISSING)
        self.assertEqual(session["end_state"], dialogue.END_STATE_NEEDS_INFO)
        self.assertFalse(
            any(turn["kind"] == dialogue.TURN_CONFIRM for turn in session["turns"])
        )
        feedback = _turn_by_kind(session, dialogue.TURN_FEEDBACK)
        self.assertEqual(feedback["speaker"], dialogue.ROLE_SYSTEM)
        self.assertEqual(
            feedback["feedback_kind"], dialogue.FEEDBACK_REQUEST_INFO
        )
        self.assertIn("未收到确认回答", feedback["text"])
        self.assertIn("补充", feedback["text"])
        for answer in ("确认", "拒绝", "取消"):
            self.assertIn(answer, feedback["text"])
        end = _turn_by_kind(session, dialogue.TURN_END)
        self.assertEqual(end["end_state"], dialogue.END_STATE_NEEDS_INFO)
        self.assertIn("未采纳", end["text"])

    def test_edge_feedback_outcomes_are_distinct(self):
        expected = {
            dialogue.DECISION_REJECTED: (
                dialogue.FEEDBACK_STOP,
                dialogue.END_STATE_STOPPED,
            ),
            dialogue.DECISION_CANCELLED: (
                dialogue.FEEDBACK_WAIT,
                dialogue.END_STATE_WAITING,
            ),
            dialogue.DECISION_MISSING: (
                dialogue.FEEDBACK_REQUEST_INFO,
                dialogue.END_STATE_NEEDS_INFO,
            ),
        }

        actual = {}
        for decision in expected:
            session = dialogue.run(decision=decision)
            feedback = _turn_by_kind(session, dialogue.TURN_FEEDBACK)
            actual[decision] = (feedback["feedback_kind"], session["end_state"])

        self.assertEqual(actual, expected)
        self.assertEqual(len({outcome for outcome in actual.values()}), 3)

    def test_all_decisions_share_the_same_information_and_choice_prefix(self):
        confirmed_prefix = dialogue.run()["turns"][:6]
        for decision in (
            dialogue.DECISION_REJECTED,
            dialogue.DECISION_CANCELLED,
            dialogue.DECISION_MISSING,
        ):
            with self.subTest(decision=decision):
                self.assertEqual(
                    dialogue.run(decision=decision)["turns"][:6],
                    confirmed_prefix,
                )

    def test_edge_turn_numbers_remain_ordered(self):
        for decision in (
            dialogue.DECISION_REJECTED,
            dialogue.DECISION_CANCELLED,
            dialogue.DECISION_MISSING,
        ):
            with self.subTest(decision=decision):
                turns = dialogue.build_turns(decision=decision)
                self.assertEqual(
                    [turn["turn"] for turn in turns],
                    list(range(1, len(turns) + 1)),
                )

    def test_no_edge_branch_is_treated_as_confirmation(self):
        for decision in (
            dialogue.DECISION_REJECTED,
            dialogue.DECISION_CANCELLED,
            dialogue.DECISION_MISSING,
        ):
            with self.subTest(decision=decision):
                session = dialogue.run(decision=decision)
                self.assertNotEqual(
                    session["resolution"], dialogue.DECISION_CONFIRMED
                )
                self.assertFalse(
                    any(
                        turn["kind"] == dialogue.TURN_SUMMARY
                        for turn in session["turns"]
                    )
                )

    def test_default_success_path_is_unchanged(self):
        self.assertEqual(
            dialogue.run(),
            dialogue.run(decision=dialogue.DECISION_CONFIRMED),
        )
        self.assertEqual(len(dialogue.run()["turns"]), 9)
        self.assertEqual(dialogue.run()["end_state"], dialogue.END_STATE_CONFIRMED)


class DialogueEdgeDeterminismTests(unittest.TestCase):
    def test_edge_sessions_and_serialization_are_deterministic(self):
        for decision in (
            dialogue.DECISION_REJECTED,
            dialogue.DECISION_CANCELLED,
            dialogue.DECISION_MISSING,
        ):
            with self.subTest(decision=decision):
                self.assertEqual(
                    dialogue.run(decision=decision),
                    dialogue.run(decision=decision),
                )
                self.assertEqual(
                    dialogue.serialize(decision=decision),
                    dialogue.serialize(decision=decision),
                )
                payload = json.loads(dialogue.serialize(decision=decision))
                self.assertEqual(payload["resolution"], decision)

    def test_unknown_decision_is_rejected_explicitly(self):
        for operation in (dialogue.build_turns, dialogue.run, dialogue.serialize):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "未知确认决策"):
                    operation(decision="unknown")


if __name__ == "__main__":
    unittest.main()
