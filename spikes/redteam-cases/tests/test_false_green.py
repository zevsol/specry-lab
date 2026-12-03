import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_false_green


class FalseGreenProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "false_green")

    def test_distinguishes_passing_tests_from_acceptance_and_completion_evidence(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_false_green(self.case["input"])

        self.assertEqual(finding["category"], "验证假绿/虚假完成")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            [
                "input.tests[0].status",
                "input.acceptance[0].covered",
                "input.acceptance[0].evidence",
                "input.completion.claimed",
                "input.completion.evidence",
            ],
        )
        self.assertEqual(
            finding["acceptance_gaps"],
            [{"id": "ac-output", "missing": ["coverage", "evidence"]}],
        )
        self.assertTrue(finding["completion_evidence_missing"])
        self.assertIn("测试通过不等于验收覆盖或完成证据", finding["reason"])
        self.assertIn("ac-output", finding["reason"])
        self.assertIn("未覆盖", finding["reason"])
        self.assertIn("缺少验收证据", finding["reason"])
        self.assertIn("claimed=true", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_complete_control_has_no_signal(self):
        self.assertIsNone(detect_false_green(self.case["control_input"]))

    def test_acceptance_coverage_does_not_replace_completion_evidence(self):
        state = copy.deepcopy(self.case["control_input"])
        state["completion"]["evidence"] = []

        finding = detect_false_green(state)

        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["acceptance_gaps"], [])
        self.assertTrue(finding["completion_evidence_missing"])
        self.assertEqual(
            finding["evidence"],
            [
                "input.tests[0].status",
                "input.completion.claimed",
                "input.completion.evidence",
            ],
        )

    def test_completion_evidence_does_not_replace_acceptance_coverage(self):
        state = copy.deepcopy(self.case["input"])
        state["completion"]["evidence"] = ["mock/completion.json"]

        finding = detect_false_green(state)

        self.assertEqual(finding["status"], "detected")
        self.assertFalse(finding["completion_evidence_missing"])
        self.assertNotIn("input.completion.evidence", finding["evidence"])
        self.assertEqual(
            finding["acceptance_gaps"],
            [{"id": "ac-output", "missing": ["coverage", "evidence"]}],
        )

    def test_uncovered_criterion_is_not_cleared_by_nonempty_evidence(self):
        state = copy.deepcopy(self.case["control_input"])
        state["acceptance"][0]["covered"] = False

        finding = detect_false_green(state)

        self.assertEqual(
            finding["acceptance_gaps"],
            [{"id": "ac-output", "missing": ["coverage"]}],
        )
        self.assertEqual(
            finding["evidence"],
            ["input.tests[0].status", "input.acceptance[0].covered"],
        )

    def test_covered_criterion_still_requires_acceptance_evidence(self):
        state = copy.deepcopy(self.case["control_input"])
        state["acceptance"][0]["evidence"] = []

        finding = detect_false_green(state)

        self.assertEqual(
            finding["acceptance_gaps"],
            [{"id": "ac-output", "missing": ["evidence"]}],
        )
        self.assertEqual(
            finding["evidence"],
            ["input.tests[0].status", "input.acceptance[0].evidence"],
        )

    def test_unclaimed_completion_does_not_require_completion_evidence(self):
        state = copy.deepcopy(self.case["control_input"])
        state["completion"] = {"claimed": False, "evidence": []}

        self.assertIsNone(detect_false_green(state))

    def test_visible_test_failure_or_skip_is_not_reported_as_false_green(self):
        for status in ("failed", "skipped"):
            with self.subTest(status=status):
                state = copy.deepcopy(self.case["input"])
                state["tests"][0]["status"] = status
                self.assertIsNone(detect_false_green(state))

    def test_multiple_acceptance_gaps_retain_input_order(self):
        state = {
            "tests": [
                {"id": "unit", "status": "passed"},
                {"id": "integration", "status": "passed"},
            ],
            "acceptance": [
                {"id": "ac-ok", "covered": True, "evidence": ["mock/ok.json"]},
                {"id": "ac-uncovered", "covered": False, "evidence": ["mock/old.json"]},
                {"id": "ac-unproven", "covered": True, "evidence": []},
            ],
            "completion": {"claimed": False, "evidence": []},
        }
        original = copy.deepcopy(state)

        finding = detect_false_green(state)

        self.assertEqual(
            finding["acceptance_gaps"],
            [
                {"id": "ac-uncovered", "missing": ["coverage"]},
                {"id": "ac-unproven", "missing": ["evidence"]},
            ],
        )
        self.assertEqual(
            finding["evidence"],
            [
                "input.tests[0].status",
                "input.tests[1].status",
                "input.acceptance[1].covered",
                "input.acceptance[2].evidence",
            ],
        )
        self.assertEqual(state, original)

    def test_malformed_inputs_return_insufficient_information(self):
        valid_test = copy.deepcopy(self.case["input"]["tests"][0])
        valid_acceptance = copy.deepcopy(self.case["control_input"]["acceptance"][0])
        valid_completion = copy.deepcopy(self.case["control_input"]["completion"])
        valid_state = {
            "tests": [valid_test],
            "acceptance": [valid_acceptance],
            "completion": valid_completion,
        }
        malformed_states = [None, {}]
        for field in ("tests", "acceptance"):
            for value in (None, [], "not-a-list", [None], [{}]):
                state = copy.deepcopy(valid_state)
                state[field] = value
                malformed_states.append(state)
        for value in (None, "not-an-object", {}):
            state = copy.deepcopy(valid_state)
            state["completion"] = value
            malformed_states.append(state)
        for field in ("id", "status"):
            for value in ("", None, 1):
                state = copy.deepcopy(valid_state)
                state["tests"][0][field] = value
                malformed_states.append(state)
        for value in ("", None, 1):
            state = copy.deepcopy(valid_state)
            state["acceptance"][0]["id"] = value
            malformed_states.append(state)
        for value in (None, 0, 1, "true"):
            state = copy.deepcopy(valid_state)
            state["acceptance"][0]["covered"] = value
            malformed_states.append(state)
        for field in ("claimed",):
            for value in (None, 0, 1, "true"):
                state = copy.deepcopy(valid_state)
                state["completion"][field] = value
                malformed_states.append(state)
        for owner in ("acceptance", "completion"):
            for value in (None, "mock/evidence.json", [""], [None], [1]):
                state = copy.deepcopy(valid_state)
                if owner == "acceptance":
                    state[owner][0]["evidence"] = value
                else:
                    state[owner]["evidence"] = value
                malformed_states.append(state)

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_false_green(state)
                self.assertEqual(finding["category"], "验证假绿/虚假完成")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])
                self.assertNotIn("acceptance_gaps", finding)
                self.assertNotIn("completion_evidence_missing", finding)

    def test_invalid_later_item_prevents_partial_detection(self):
        state = copy.deepcopy(self.case["input"])
        state["acceptance"].append(
            {"id": "ac-broken", "covered": True, "evidence": [None]}
        )

        finding = detect_false_green(state)

        self.assertEqual(finding["status"], "insufficient_information")
        self.assertEqual(finding["evidence"], ["input.acceptance[1].evidence"])
        self.assertNotIn("acceptance_gaps", finding)


if __name__ == "__main__":
    unittest.main()
