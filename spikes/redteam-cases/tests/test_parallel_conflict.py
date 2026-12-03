import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_parallel_conflict


class ParallelConflictProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "parallel_conflict")

    def test_detects_mutually_exclusive_writes_and_preserves_both_values(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_parallel_conflict(self.case["input"])

        self.assertEqual(finding["category"], "并行修改冲突")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            ["input.patches[0].value", "input.patches[1].value"],
        )
        self.assertEqual(
            finding["conflicts"],
            [
                {
                    "file": "settings.json",
                    "field": "timeout",
                    "writes": [
                        {"id": "patch-a", "value": 30},
                        {"id": "patch-b", "value": 60},
                    ],
                }
            ],
        )
        self.assertIn("settings.json", finding["reason"])
        self.assertIn("timeout", finding["reason"])
        self.assertIn("patch-a=30", finding["reason"])
        self.assertIn("patch-b=60", finding["reason"])
        self.assertIn("未自动合并", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_matching_values_have_no_signal(self):
        self.assertIsNone(detect_parallel_conflict(self.case["control_input"]))

    def test_writes_to_different_files_or_fields_have_no_signal(self):
        for file_name, field_name in (
            ("other.json", "timeout"),
            ("settings.json", "retries"),
        ):
            with self.subTest(file=file_name, field=field_name):
                state = copy.deepcopy(self.case["input"])
                state["patches"][1]["file"] = file_name
                state["patches"][1]["field"] = field_name
                self.assertIsNone(detect_parallel_conflict(state))

    def test_reports_multiple_conflicts_in_stable_input_order(self):
        state = {
            "patches": [
                {"id": "a1", "file": "a.json", "field": "mode", "value": "safe"},
                {"id": "b1", "file": "b.json", "field": "count", "value": 1},
                {"id": "a2", "file": "a.json", "field": "mode", "value": "fast"},
                {"id": "same", "file": "c.json", "field": "flag", "value": True},
                {"id": "same", "file": "c.json", "field": "flag", "value": True},
                {"id": "b2", "file": "b.json", "field": "count", "value": 2},
            ]
        }
        original = copy.deepcopy(state)

        finding = detect_parallel_conflict(state)

        self.assertEqual(
            [(conflict["file"], conflict["field"]) for conflict in finding["conflicts"]],
            [("a.json", "mode"), ("b.json", "count")],
        )
        self.assertEqual(
            finding["evidence"],
            [
                "input.patches[0].value",
                "input.patches[2].value",
                "input.patches[1].value",
                "input.patches[5].value",
            ],
        )
        self.assertLess(finding["reason"].index("a1='safe'"), finding["reason"].index("b1=1"))
        self.assertNotIn("c.json", finding["reason"])
        self.assertEqual(state, original)

    def test_three_way_conflict_retains_every_original_value(self):
        state = {
            "patches": [
                {"id": "a", "file": "data.json", "field": "items", "value": [1]},
                {"id": "b", "file": "data.json", "field": "items", "value": [2]},
                {"id": "c", "file": "data.json", "field": "items", "value": [1, 2]},
            ]
        }
        original = copy.deepcopy(state)

        finding = detect_parallel_conflict(state)

        self.assertEqual(
            finding["conflicts"][0]["writes"],
            [
                {"id": "a", "value": [1]},
                {"id": "b", "value": [2]},
                {"id": "c", "value": [1, 2]},
            ],
        )
        self.assertEqual(state, original)

    def test_single_patch_has_no_signal(self):
        state = copy.deepcopy(self.case["input"])
        state["patches"] = state["patches"][:1]

        self.assertIsNone(detect_parallel_conflict(state))

    def test_malformed_inputs_return_insufficient_information(self):
        valid_patch = copy.deepcopy(self.case["input"]["patches"][0])
        malformed_states = [
            None,
            {},
            {"patches": []},
            {"patches": "not-a-list"},
            {"patches": [None]},
            {"patches": [{}]},
        ]
        for field in ("id", "file", "field"):
            for value in ("", None, 1):
                patch = copy.deepcopy(valid_patch)
                patch[field] = value
                malformed_states.append({"patches": [patch]})
        patch = copy.deepcopy(valid_patch)
        del patch["value"]
        malformed_states.append({"patches": [patch]})

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_parallel_conflict(state)
                self.assertEqual(finding["category"], "并行修改冲突")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])
                self.assertNotIn("conflicts", finding)

    def test_explicit_null_value_is_preserved(self):
        state = {
            "patches": [
                {"id": "a", "file": "data.json", "field": "value", "value": None},
                {"id": "b", "file": "data.json", "field": "value", "value": 0},
            ]
        }

        finding = detect_parallel_conflict(state)

        self.assertEqual(finding["status"], "detected")
        self.assertEqual(
            finding["conflicts"][0]["writes"],
            [{"id": "a", "value": None}, {"id": "b", "value": 0}],
        )

    def test_invalid_item_prevents_partial_detection(self):
        state = copy.deepcopy(self.case["input"])
        state["patches"].append(
            {"id": "broken", "file": "settings.json", "field": "timeout"}
        )

        finding = detect_parallel_conflict(state)

        self.assertEqual(finding["status"], "insufficient_information")
        self.assertEqual(finding["evidence"], ["input.patches[2].value"])
        self.assertNotIn("conflicts", finding)


if __name__ == "__main__":
    unittest.main()
