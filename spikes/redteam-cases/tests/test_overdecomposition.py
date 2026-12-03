import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_overdecomposition


class OverdecompositionProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "overdecomposition")

    def test_detects_fragmented_leaf_tasks_with_evidence(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_overdecomposition(self.case["input"])

        self.assertEqual(finding["category"], "过度拆解")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "medium")
        self.assertEqual(
            finding["evidence"],
            [
                "input.leaf_tasks[0].independent_acceptance",
                "input.leaf_tasks[1].independent_acceptance",
                "input.leaf_tasks[2].independent_acceptance",
            ],
        )
        for task_id in ("leaf-open", "leaf-insert", "leaf-save"):
            self.assertIn(task_id, finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_independently_acceptable_split_has_no_signal(self):
        self.assertIsNone(detect_overdecomposition(self.case["control_input"]))

    def test_mixed_acceptance_values_have_no_signal(self):
        state = copy.deepcopy(self.case["input"])
        state["leaf_tasks"][0]["independent_acceptance"] = True

        self.assertIsNone(detect_overdecomposition(state))

    def test_single_leaf_is_not_fragmentation(self):
        state = {
            "leaf_tasks": [
                {"id": "only-task", "independent_acceptance": False},
            ]
        }

        self.assertIsNone(detect_overdecomposition(state))

    def test_malformed_inputs_return_insufficient_information(self):
        malformed_states = [
            None,
            {},
            {"leaf_tasks": []},
            {"leaf_tasks": "not-a-list"},
            {"leaf_tasks": [{}]},
            {
                "leaf_tasks": [
                    {"independent_acceptance": "false"},
                    {"independent_acceptance": False},
                ]
            },
        ]

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_overdecomposition(state)
                self.assertEqual(finding["category"], "过度拆解")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])


if __name__ == "__main__":
    unittest.main()
