import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_stale_evidence


class StaleEvidenceProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "stale_evidence")

    def test_detects_version_mismatch_and_identifies_stale_source(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_stale_evidence(self.case["input"])

        self.assertEqual(finding["category"], "证据过期")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["evidence"],
            [
                "input.current_input_version",
                "input.conclusion.evidence_input_version",
                "input.conclusion.evidence_path",
            ],
        )
        self.assertEqual(finding["conclusion_id"], "conclusion-summary")
        self.assertEqual(finding["current_input_version"], "v2")
        self.assertEqual(finding["evidence_input_version"], "v1")
        self.assertEqual(finding["evidence_path"], "mock/evidence-v1.json")
        self.assertIn("conclusion-summary", finding["reason"])
        self.assertIn("v2", finding["reason"])
        self.assertIn("v1", finding["reason"])
        self.assertIn("mock/evidence-v1.json", finding["reason"])
        self.assertIn("需要重核", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_matching_versions_have_no_signal(self):
        self.assertIsNone(detect_stale_evidence(self.case["control_input"]))

    def test_arbitrary_matching_version_labels_have_no_signal(self):
        state = copy.deepcopy(self.case["control_input"])
        state["current_input_version"] = "release-a"
        state["conclusion"]["evidence_input_version"] = "release-a"

        self.assertIsNone(detect_stale_evidence(state))

    def test_malformed_inputs_return_insufficient_information(self):
        valid_conclusion = copy.deepcopy(self.case["input"]["conclusion"])
        malformed_states = [
            None,
            {},
            {"current_input_version": "", "conclusion": valid_conclusion},
            {"current_input_version": 2, "conclusion": valid_conclusion},
            {"current_input_version": "v2", "conclusion": None},
            {"current_input_version": "v2", "conclusion": {}},
        ]
        for field in ("id", "evidence_input_version", "evidence_path"):
            for value in ("", None, 1):
                conclusion = copy.deepcopy(valid_conclusion)
                conclusion[field] = value
                malformed_states.append(
                    {"current_input_version": "v2", "conclusion": conclusion}
                )

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_stale_evidence(state)
                self.assertEqual(finding["category"], "证据过期")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])
                self.assertNotIn("conclusion_id", finding)
                self.assertNotIn("evidence_path", finding)


if __name__ == "__main__":
    unittest.main()
