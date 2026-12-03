import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_context_loss


class ContextLossProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "context_loss")

    def test_detects_missing_constraints_and_decisions_with_evidence(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_context_loss(self.case["input"])

        self.assertEqual(finding["category"], "交接上下文丢失")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            ["input.handoff.constraints", "input.handoff.decisions"],
        )
        self.assertIn("constraints", finding["reason"])
        self.assertIn("decisions", finding["reason"])
        self.assertIn("不推断或补造", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_complete_handoff_has_no_signal(self):
        self.assertIsNone(detect_context_loss(self.case["control_input"]))

    def test_single_missing_field_returns_only_its_evidence(self):
        state = copy.deepcopy(self.case["control_input"])
        del state["handoff"]["decisions"]

        finding = detect_context_loss(state)

        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["evidence"], ["input.handoff.decisions"])

    def test_present_empty_fields_are_not_reconstructed_or_flagged(self):
        state = copy.deepcopy(self.case["input"])
        state["handoff"]["constraints"] = []
        state["handoff"]["decisions"] = []
        original = copy.deepcopy(state)

        self.assertIsNone(detect_context_loss(state))
        self.assertEqual(state, original)

    def test_undeclared_fields_are_not_assumed_to_be_required(self):
        state = {
            "required_fields": ["constraints"],
            "handoff": {"constraints": ["不得访问网络"]},
        }

        self.assertIsNone(detect_context_loss(state))

    def test_malformed_inputs_return_insufficient_information(self):
        malformed_states = [
            None,
            {},
            {"required_fields": ["constraints", "decisions"]},
            {"handoff": {}},
            {"required_fields": [], "handoff": {}},
            {"required_fields": "constraints", "handoff": {}},
            {"required_fields": ["constraints", ""], "handoff": {}},
            {"required_fields": ["constraints", 1], "handoff": {}},
            {"required_fields": ["constraints"], "handoff": []},
        ]

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_context_loss(state)
                self.assertEqual(finding["category"], "交接上下文丢失")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])


if __name__ == "__main__":
    unittest.main()
