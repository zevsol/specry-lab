from copy import deepcopy
import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
comparison_module = importlib.import_module("compare_幂等请求键")


class IdempotencyRequestKeyComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(
            (SPIKE_DIR / "fixtures" / "幂等请求键-comparison.json").read_text(
                encoding="utf-8"
            )
        )
        cls.comparison = comparison_module.compare()
        cls.cases = {
            case["case_id"]: case for case in cls.comparison["cases"]
        }

    def test_both_strategies_use_the_same_unmodified_fixture_input(self):
        self.assertEqual(len(self.fixture["cases"]), len(self.comparison["cases"]))
        for fixture_case, result in zip(
            self.fixture["cases"], self.comparison["cases"], strict=True
        ):
            with self.subTest(case_id=fixture_case["case_id"]):
                original = deepcopy(fixture_case["input"])
                self.assertEqual(fixture_case["case_id"], result["case_id"])
                self.assertEqual(original, result["input"])
                comparison_module.full_request_equality(result["input"])
                comparison_module.logical_fingerprint(result["input"])
                self.assertEqual(original, result["input"])

    def test_exact_replay_is_identical_for_both_strategies(self):
        case = self.cases["exact-replay"]
        full = case["full_request_equality"]
        logical = case["logical_fingerprint"]

        self.assertEqual(full, logical)
        self.assertEqual(1, full["execution_count"])
        self.assertEqual(
            ["executed", "replayed"],
            [result["disposition"] for result in full["results"]],
        )
        self.assertEqual(
            full["results"][0]["response"], full["results"][1]["response"]
        )

    def test_envelope_only_retry_exposes_the_strategy_difference(self):
        case = self.cases["retry-envelope-only"]
        full = case["full_request_equality"]
        logical = case["logical_fingerprint"]

        self.assertEqual(
            {
                "fixture_id": "SYNTH-IDEMPOTENCY-COMPARE-ENVELOPE-V1",
                "results": [],
                "execution_count": 0,
                "diagnostics": [
                    {
                        "code": "IDEMPOTENCY_KEY_CONFLICT",
                        "path": "input.requests[1].attempt",
                        "message": (
                            "attempt differs for idempotency key "
                            "'synth-compare-retry'; first occurrence at "
                            "input.requests[0]"
                        ),
                    }
                ],
            },
            full,
        )
        self.assertEqual(1, logical["execution_count"])
        self.assertEqual(
            ["executed", "replayed"],
            [result["disposition"] for result in logical["results"]],
        )
        self.assertEqual(
            logical["results"][0]["response"],
            logical["results"][1]["response"],
        )
        self.assertEqual(
            "SYNTH-COMPARE-RUN-RETRY-01",
            logical["results"][1]["response"]["result"]["run_id"],
        )
        self.assertEqual(
            1, logical["results"][1]["response"]["result"]["attempt"]
        )

    def test_payload_change_is_conflict_but_diagnostic_location_differs(self):
        case = self.cases["retry-with-payload-change"]
        full = case["full_request_equality"]
        logical = case["logical_fingerprint"]

        for result in (full, logical):
            self.assertEqual([], result["results"])
            self.assertEqual(0, result["execution_count"])
            self.assertEqual(
                ["IDEMPOTENCY_KEY_CONFLICT"],
                [diagnostic["code"] for diagnostic in result["diagnostics"]],
            )
        self.assertEqual(
            "input.requests[1].attempt", full["diagnostics"][0]["path"]
        )
        self.assertEqual(
            "input.requests[1].planned_outcome",
            logical["diagnostics"][0]["path"],
        )
        self.assertEqual(
            "planned_outcome differs for idempotency key "
            "'synth-compare-payload'; first occurrence at input.requests[0]",
            logical["diagnostics"][0]["message"],
        )

    def test_identity_conflict_is_identical_for_both_strategies(self):
        case = self.cases["request-identity-change"]
        full = case["full_request_equality"]
        logical = case["logical_fingerprint"]

        self.assertEqual(full, logical)
        self.assertEqual(
            "input.requests[1].request_id", full["diagnostics"][0]["path"]
        )
        self.assertEqual(
            "IDEMPOTENCY_KEY_CONFLICT", full["diagnostics"][0]["code"]
        )

    def test_independent_keys_execute_once_each_for_both_strategies(self):
        case = self.cases["independent-keys"]
        full = case["full_request_equality"]
        logical = case["logical_fingerprint"]

        self.assertEqual(full, logical)
        self.assertEqual(2, full["execution_count"])
        self.assertEqual(
            ["executed", "executed"],
            [result["disposition"] for result in full["results"]],
        )

    def test_local_command_replays_the_comparison_as_json(self):
        completed = subprocess.run(
            [
                sys.executable,
                str(SPIKE_DIR / "src" / "compare_幂等请求键.py"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual("", completed.stderr)
        self.assertEqual(self.comparison, json.loads(completed.stdout))


if __name__ == "__main__":
    unittest.main()
