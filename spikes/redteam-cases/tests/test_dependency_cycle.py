import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES
from probes import detect_dependency_cycle


class DependencyCycleProbeTests(unittest.TestCase):
    def setUp(self):
        self.case = next(case for case in CASES if case["id"] == "dependency_cycle")

    def test_detects_cycle_and_blocked_dependent_with_evidence(self):
        original = copy.deepcopy(self.case["input"])

        finding = detect_dependency_cycle(self.case["input"])

        self.assertEqual(finding["category"], "循环依赖")
        self.assertEqual(finding["status"], "detected")
        self.assertEqual(finding["confidence"], "high")
        self.assertEqual(
            finding["cycles"], [["build", "package", "test", "build"]]
        )
        self.assertEqual(
            finding["blocked_nodes"], ["build", "package", "report", "test"]
        )
        self.assertEqual(
            finding["evidence"],
            [
                "input.dependencies.build",
                "input.dependencies.package",
                "input.dependencies.test",
                "input.dependencies.report",
            ],
        )
        self.assertIn("build -> package -> test -> build", finding["reason"])
        self.assertIn("report", finding["reason"])
        self.assertTrue(finding["human_review_options"])
        self.assertEqual(self.case["input"], original)

    def test_acyclic_control_and_empty_graph_have_no_signal(self):
        original = copy.deepcopy(self.case["control_input"])

        self.assertIsNone(detect_dependency_cycle(self.case["control_input"]))
        self.assertIsNone(detect_dependency_cycle({"dependencies": {}}))
        self.assertEqual(self.case["control_input"], original)

    def test_self_cycle_blocks_direct_and_transitive_dependents(self):
        state = {
            "dependencies": {
                "self": ["self"],
                "direct": ["self"],
                "transitive": ["direct"],
                "independent": [],
            }
        }

        finding = detect_dependency_cycle(state)

        self.assertEqual(finding["cycles"], [["self", "self"]])
        self.assertEqual(
            finding["blocked_nodes"], ["direct", "self", "transitive"]
        )
        self.assertNotIn("independent", finding["blocked_nodes"])

    def test_reports_disconnected_cycles_in_stable_order(self):
        state = {
            "dependencies": {
                "z": ["a"],
                "x": ["x"],
                "b": ["a"],
                "a": ["b"],
            }
        }

        finding = detect_dependency_cycle(state)

        self.assertEqual(finding["cycles"], [["a", "b", "a"], ["x", "x"]])
        self.assertEqual(finding["blocked_nodes"], ["a", "b", "x", "z"])

    def test_unknown_dependency_returns_precise_input_error(self):
        finding = detect_dependency_cycle(
            {"dependencies": {"build": ["missing"]}}
        )

        self.assertEqual(finding["status"], "insufficient_information")
        self.assertEqual(finding["evidence"], ["input.dependencies.build[0]"])

    def test_malformed_inputs_return_insufficient_information(self):
        malformed_states = [
            None,
            {},
            {"dependencies": []},
            {"dependencies": {"build": "package"}},
            {"dependencies": {1: []}},
            {"dependencies": {"": []}},
            {"dependencies": {"build": [""]}},
            {"dependencies": {"build": [1]}},
        ]

        for state in malformed_states:
            with self.subTest(state=state):
                finding = detect_dependency_cycle(state)
                self.assertEqual(finding["category"], "循环依赖")
                self.assertEqual(finding["status"], "insufficient_information")
                self.assertEqual(finding["confidence"], "insufficient")
                self.assertTrue(finding["evidence"])
                self.assertTrue(finding["reason"].startswith("信息不足："))
                self.assertTrue(finding["human_review_options"])


if __name__ == "__main__":
    unittest.main()
