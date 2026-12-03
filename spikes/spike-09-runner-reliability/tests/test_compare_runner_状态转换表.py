import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
comparison_module = importlib.import_module("compare_runner_状态转换表")


class RunnerStateTransitionComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(
            (SPIKE_DIR / "fixtures" / "runner-状态转换表-comparison.json").read_text(
                encoding="utf-8"
            )
        )
        cls.comparison = comparison_module.compare()
        cls.cases = {
            case["case_id"]: case for case in cls.comparison["cases"]
        }

    def test_every_result_uses_the_same_fixture_input(self):
        self.assertEqual(len(self.fixture["cases"]), len(self.comparison["cases"]))
        for fixture_case, result in zip(
            self.fixture["cases"], self.comparison["cases"], strict=True
        ):
            with self.subTest(case_id=fixture_case["case_id"]):
                self.assertEqual(fixture_case["case_id"], result["case_id"])
                self.assertEqual(fixture_case["input"], result["input"])

    def test_valid_cases_have_identical_accepted_results(self):
        for case_id in ("valid-success", "unicode-run-id"):
            with self.subTest(case_id=case_id):
                case = self.cases[case_id]
                self.assertTrue(case["collect_all"]["accepted"])
                self.assertEqual(case["collect_all"], case["fail_fast"])

    def test_single_error_cases_have_identical_diagnostics(self):
        for case_id in ("unknown-event", "terminal-conflict", "empty-run-id"):
            with self.subTest(case_id=case_id):
                case = self.cases[case_id]
                self.assertFalse(case["collect_all"]["accepted"])
                self.assertEqual(case["collect_all"], case["fail_fast"])

    def test_multiple_errors_expose_the_strategy_difference(self):
        case = self.cases["multiple-invalid-fields"]
        collect_all = case["collect_all"]
        fail_fast = case["fail_fast"]

        self.assertEqual(
            [
                "RUNNER_UNKNOWN_EVENT",
                "RUNNER_UNKNOWN_STATE",
                "RUNNER_INVALID_RUN_ID",
            ],
            [diagnostic["code"] for diagnostic in collect_all["diagnostics"]],
        )
        self.assertEqual(
            ["RUNNER_INVALID_RUN_ID"],
            [diagnostic["code"] for diagnostic in fail_fast["diagnostics"]],
        )
        self.assertEqual("paused", collect_all["to_state"])
        self.assertEqual("paused", fail_fast["to_state"])

    def test_fail_fast_uses_the_documented_validation_priority(self):
        requests = (
            (
                {"run_id": "", "from_state": "paused", "event": "restart"},
                "RUNNER_INVALID_RUN_ID",
            ),
            (
                {
                    "run_id": "SYNTH-CMP-PRIORITY-STATE",
                    "from_state": "paused",
                    "event": "restart",
                },
                "RUNNER_UNKNOWN_STATE",
            ),
            (
                {
                    "run_id": "SYNTH-CMP-PRIORITY-EVENT",
                    "from_state": "running",
                    "event": "restart",
                },
                "RUNNER_UNKNOWN_EVENT",
            ),
            (
                {
                    "run_id": "SYNTH-CMP-PRIORITY-TRANSITION",
                    "from_state": "succeeded",
                    "event": "cancel",
                },
                "RUNNER_INVALID_TRANSITION",
            ),
        )
        for request, expected_code in requests:
            with self.subTest(expected_code=expected_code):
                result = comparison_module.fail_fast(request)
                self.assertEqual(
                    [expected_code],
                    [diagnostic["code"] for diagnostic in result["diagnostics"]],
                )

    def test_local_command_replays_the_comparison_as_json(self):
        completed = subprocess.run(
            [
                sys.executable,
                str(SPIKE_DIR / "src" / "compare_runner_状态转换表.py"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual("", completed.stderr)
        self.assertEqual(self.comparison, json.loads(completed.stdout))


if __name__ == "__main__":
    unittest.main()
