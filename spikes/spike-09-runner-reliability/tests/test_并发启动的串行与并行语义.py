import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
concurrent_start = importlib.import_module("并发启动的串行与并行语义")


class ConcurrentStartSemanticsTests(unittest.TestCase):
    def test_valid_serial_and_parallel_cases_match_fixture(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "并发启动的串行与并行语义-valid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        for case in fixture["cases"]:
            with self.subTest(mode=case["input"]["mode"]):
                actual = concurrent_start.run_batch(case["input"])
                self.assertEqual(case["expected"], actual)

    def test_empty_run_id_is_rejected_in_serial_and_parallel_modes(self):
        for mode in ("serial", "parallel"):
            with self.subTest(mode=mode):
                actual = concurrent_start.run_batch(
                    {
                        "batch_id": "SYNTH-START-EMPTY",
                        "mode": mode,
                        "requests": [
                            {"run_id": "", "duration_ticks": 1},
                            {"run_id": "B", "duration_ticks": 1},
                        ],
                    }
                )

                self.assertEqual(
                    {
                        "batch_id": "SYNTH-START-EMPTY",
                        "mode": mode,
                        "runs": [],
                        "max_in_flight": 0,
                        "diagnostics": [
                            {
                                "code": "CONCURRENT_START_INVALID_RUN_ID",
                                "path": "input.requests[0].run_id",
                                "message": "run_id must be a non-empty string",
                            }
                        ],
                    },
                    actual,
                )

    def test_unicode_identifiers_are_preserved_in_serial_and_parallel_modes(self):
        cases = [
            (
                "serial",
                [
                    {
                        "run_id": "运行-甲",
                        "started_at": 0,
                        "finished_at": 2,
                        "outcome": "succeeded",
                    },
                    {
                        "run_id": "运行-β",
                        "started_at": 2,
                        "finished_at": 3,
                        "outcome": "succeeded",
                    },
                ],
                1,
            ),
            (
                "parallel",
                [
                    {
                        "run_id": "运行-甲",
                        "started_at": 0,
                        "finished_at": 2,
                        "outcome": "succeeded",
                    },
                    {
                        "run_id": "运行-β",
                        "started_at": 0,
                        "finished_at": 1,
                        "outcome": "succeeded",
                    },
                ],
                2,
            ),
        ]

        for mode, expected_runs, expected_max_in_flight in cases:
            with self.subTest(mode=mode):
                actual = concurrent_start.run_batch(
                    {
                        "batch_id": "合成批次-α",
                        "mode": mode,
                        "requests": [
                            {"run_id": "运行-甲", "duration_ticks": 2},
                            {"run_id": "运行-β", "duration_ticks": 1},
                        ],
                    }
                )

                self.assertEqual(
                    {
                        "batch_id": "合成批次-α",
                        "mode": mode,
                        "runs": expected_runs,
                        "max_in_flight": expected_max_in_flight,
                    },
                    actual,
                )

    def test_unknown_mode_returns_exact_diagnostic(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "并发启动的串行与并行语义-invalid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = concurrent_start.run_batch(fixture["input"])

        self.assertEqual(
            {
                "batch_id": "SYNTH-START-002",
                "mode": "concurrent",
                "runs": [],
                "max_in_flight": 0,
                "diagnostics": [
                    {
                        "code": "CONCURRENT_START_UNKNOWN_MODE",
                        "path": "input.mode",
                        "message": (
                            "unknown mode 'concurrent'; expected one of: "
                            "parallel, serial"
                        ),
                    }
                ],
            },
            actual,
        )

    def test_multiple_diagnostics_have_exact_stable_order(self):
        request = {
            "batch_id": "SYNTH-START-003",
            "mode": "concurrent",
            "requests": [
                {"run_id": "A", "duration_ticks": 2},
                {"run_id": "A", "duration_ticks": 1},
            ],
        }
        expected = {
            "batch_id": "SYNTH-START-003",
            "mode": "concurrent",
            "runs": [],
            "max_in_flight": 0,
            "diagnostics": [
                {
                    "code": "CONCURRENT_START_UNKNOWN_MODE",
                    "path": "input.mode",
                    "message": (
                        "unknown mode 'concurrent'; expected one of: "
                        "parallel, serial"
                    ),
                },
                {
                    "code": "CONCURRENT_START_DUPLICATE_RUN_ID",
                    "path": "input.requests[1].run_id",
                    "message": (
                        "duplicate run_id 'A'; "
                        "first occurrence at input.requests[0].run_id"
                    ),
                },
            ],
        }

        first = concurrent_start.run_batch(request)
        replay = concurrent_start.run_batch(
            {
                "requests": [
                    {"duration_ticks": 2, "run_id": "A"},
                    {"duration_ticks": 1, "run_id": "A"},
                ],
                "mode": "concurrent",
                "batch_id": "SYNTH-START-003",
            }
        )

        self.assertEqual(expected, first)
        self.assertEqual(first, replay)


if __name__ == "__main__":
    unittest.main()
