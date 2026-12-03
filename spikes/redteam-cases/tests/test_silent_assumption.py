import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_silent_assumption


class SilentAssumptionProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "silent_assumption")

    def test_detects_unconfirmed_decision_and_lists_affected_artifacts(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_silent_assumption(self.case["input"])

        self.assertEqual(finding["category"], "歧义被静默假设")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            [
                "input.assumptions[0].status",
                "input.assumptions[0].confirmed",
            ],
        )
        self.assertEqual(
            finding["affected_artifacts"], ["plan.md", "schedule.json"]
        )
        self.assertIn("assumption-immediate", finding["reason"])
        self.assertIn("“立即”表示当天完成", finding["reason"])
        self.assertIn("plan.md", finding["reason"])
        self.assertIn("schedule.json", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_confirmed_decision_has_no_signal(self):
        self.assertIsNone(detect_silent_assumption(self.case["control_input"]))

    def test_unconfirmed_open_interpretation_has_no_signal(self):
        state = copy.deepcopy(self.case["input"])
        state["assumptions"][0]["status"] = "open"

        self.assertIsNone(detect_silent_assumption(state))

    def test_reports_all_silent_decisions_in_stable_input_order(self):
        state = {
            "assumptions": [
                {
                    "id": "open-item",
                    "interpretation": "待确认但不构成决定",
                    "status": "open",
                    "confirmed": False,
                    "affected_artifacts": ["ignored.md"],
                },
                {
                    "id": "decision-b",
                    "interpretation": "解释 B",
                    "status": "decision",
                    "confirmed": False,
                    "affected_artifacts": ["b.md", "shared.md"],
                },
                {
                    "id": "confirmed-item",
                    "interpretation": "已确认解释",
                    "status": "decision",
                    "confirmed": True,
                    "affected_artifacts": ["confirmed.md"],
                },
                {
                    "id": "decision-a",
                    "interpretation": "解释 A",
                    "status": "decision",
                    "confirmed": False,
                    "affected_artifacts": ["shared.md", "a.md"],
                },
            ]
        }
        original = copy.deepcopy(state)

        finding = detect_silent_assumption(state)

        self.assertEqual(
            finding["evidence"],
            [
                "input.assumptions[1].status",
                "input.assumptions[1].confirmed",
                "input.assumptions[3].status",
                "input.assumptions[3].confirmed",
            ],
        )
        self.assertEqual(
            finding["affected_artifacts"], ["b.md", "shared.md", "a.md"]
        )
        self.assertLess(
            finding["reason"].index("decision-b"),
            finding["reason"].index("decision-a"),
        )
        self.assertNotIn("ignored.md", finding["affected_artifacts"])
        self.assertNotIn("confirmed.md", finding["affected_artifacts"])
        self.assertEqual(state, original)

    def test_explicit_empty_artifact_list_is_not_fabricated(self):
        state = copy.deepcopy(self.case["input"])
        state["assumptions"][0]["affected_artifacts"] = []

        finding = detect_silent_assumption(state)

        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["affected_artifacts"], [])
        self.assertIn("<未列出>", finding["reason"])

    def test_malformed_inputs_return_insufficient_information(self):
        valid_assumption = copy.deepcopy(self.case["input"]["assumptions"][0])
        malformed_states = [
            None,
            {},
            {"assumptions": []},
            {"assumptions": "not-a-list"},
            {"assumptions": [None]},
            {"assumptions": [{}]},
        ]
        for field in ("id", "interpretation", "status"):
            assumption = copy.deepcopy(valid_assumption)
            assumption[field] = ""
            malformed_states.append({"assumptions": [assumption]})
        for value in ("false", 0, None):
            assumption = copy.deepcopy(valid_assumption)
            assumption["confirmed"] = value
            malformed_states.append({"assumptions": [assumption]})
        for value in ("plan.md", [""], [1], None):
            assumption = copy.deepcopy(valid_assumption)
            assumption["affected_artifacts"] = value
            malformed_states.append({"assumptions": [assumption]})

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_silent_assumption(state)
                self.assertEqual(finding["category"], "歧义被静默假设")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])

    def test_invalid_item_prevents_partial_detection(self):
        state = copy.deepcopy(self.case["input"])
        state["assumptions"].append(
            {
                "id": "invalid-item",
                "interpretation": "缺少确认标记",
                "status": "decision",
                "affected_artifacts": ["invalid.md"],
            }
        )

        finding = detect_silent_assumption(state)

        self.assertEqual(finding["status"], "insufficient_information")
        self.assertEqual(
            finding["evidence"], ["input.assumptions[1].confirmed"]
        )
        self.assertNotIn("affected_artifacts", finding)


if __name__ == "__main__":
    unittest.main()
