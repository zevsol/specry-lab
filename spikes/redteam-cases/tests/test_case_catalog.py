import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cases import CASES


EXPECTED_CASES = {
    "overdecomposition": "过度拆解",
    "context_loss": "交接上下文丢失",
    "spec_drift": "规格/实现漂移",
    "dependency_cycle": "循环依赖",
    "silent_assumption": "歧义被静默假设",
    "parallel_conflict": "并行修改冲突",
    "stale_evidence": "证据过期",
    "false_green": "验证假绿/虚假完成",
}


class CaseCatalogTests(unittest.TestCase):
    def test_exact_cases_in_stable_order(self):
        self.assertEqual(
            [case["id"] for case in CASES],
            list(EXPECTED_CASES),
        )
        self.assertEqual(len(CASES), 8)

    def test_ids_are_unique_and_machine_readable(self):
        ids = [case["id"] for case in CASES]
        self.assertEqual(len(ids), len(set(ids)))
        for case_id in ids:
            with self.subTest(case_id=case_id):
                self.assertRegex(case_id, r"^[a-z][a-z0-9_]*$")

    def test_each_case_has_complete_replay_contract(self):
        required_fields = {
            "id",
            "category",
            "input",
            "injection",
            "control_input",
            "control_expectation",
            "expected_signals",
            "blind_spots",
        }
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertTrue(required_fields.issubset(case))
                self.assertEqual(case["category"], EXPECTED_CASES[case["id"]])
                self.assertIsInstance(case["input"], dict)
                self.assertTrue(case["input"])
                self.assertIsInstance(case["control_input"], dict)
                self.assertTrue(case["control_input"])
                self.assertEqual(case["control_expectation"], "no_signal")
                self.assertEqual(
                    set(case["injection"]),
                    {"condition", "modification"},
                )
                for value in case["injection"].values():
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip())

    def test_signals_and_blind_spots_are_nonempty_and_distinct(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                for field in ("expected_signals", "blind_spots"):
                    values = case[field]
                    self.assertIsInstance(values, list)
                    self.assertTrue(values)
                    self.assertEqual(len(values), len(set(values)))
                    for value in values:
                        self.assertIsInstance(value, str)
                        self.assertTrue(value.strip())

    def test_failure_input_differs_from_control(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertIsNot(case["input"], case["control_input"])
                self.assertNotEqual(case["input"], case["control_input"])

    def test_catalog_is_json_serializable_and_deterministic(self):
        snapshot = copy.deepcopy(CASES)
        first = json.dumps(
            CASES,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
        )
        second = json.dumps(
            copy.deepcopy(CASES),
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True,
        )
        self.assertEqual(first, second)
        self.assertEqual(json.loads(first), snapshot)
        self.assertEqual(CASES, snapshot)


if __name__ == "__main__":
    unittest.main()
