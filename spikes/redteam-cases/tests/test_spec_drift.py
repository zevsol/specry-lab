import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_spec_drift


class SpecDriftProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "spec_drift")

    def test_detects_different_marker_with_both_values_and_evidence(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_spec_drift(self.case["input"])

        self.assertEqual(finding["category"], "规格/实现漂移")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            [
                "input.spec_markers.output_format",
                "input.implementation_markers.output_format",
            ],
        )
        self.assertIn("output_format", finding["reason"])
        self.assertIn("规格='json'", finding["reason"])
        self.assertIn("实现='yaml'", finding["reason"])
        self.assertNotIn("overwrite", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_matching_markers_have_no_signal(self):
        self.assertIsNone(detect_spec_drift(self.case["control_input"]))

    def test_reports_each_difference_in_stable_field_order(self):
        state = {
            "spec_markers": {
                "output_format": "json",
                "overwrite": False,
                "mode": "strict",
            },
            "implementation_markers": {
                "output_format": "yaml",
                "overwrite": True,
                "mode": "strict",
            },
        }

        finding = detect_spec_drift(state)

        self.assertEqual(
            finding["evidence"],
            [
                "input.spec_markers.output_format",
                "input.implementation_markers.output_format",
                "input.spec_markers.overwrite",
                "input.implementation_markers.overwrite",
            ],
        )
        self.assertLess(
            finding["reason"].index("output_format"),
            finding["reason"].index("overwrite"),
        )

    def test_marker_missing_from_one_side_is_reported_without_fabrication(self):
        state = {
            "spec_markers": {"overwrite": False},
            "implementation_markers": {},
        }
        original = copy.deepcopy(state)

        finding = detect_spec_drift(state)

        self.assertEqual(finding["status"], "detected")
        self.assertIn("规格=False", finding["reason"])
        self.assertIn("实现=<缺失>", finding["reason"])
        self.assertEqual(state, original)

    def test_malformed_inputs_return_insufficient_information(self):
        malformed_states = [
            None,
            {},
            {"spec_markers": {}},
            {"implementation_markers": {}},
            {"spec_markers": [], "implementation_markers": {}},
            {"spec_markers": {}, "implementation_markers": "json"},
        ]

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_spec_drift(state)
                self.assertEqual(finding["category"], "规格/实现漂移")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])


if __name__ == "__main__":
    unittest.main()
