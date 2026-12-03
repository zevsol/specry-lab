import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("topic-03-scale")


class Topic03ScaleBenchmarkTests(unittest.TestCase):
    def test_default_ladder_contains_required_scales(self):
        self.assertEqual((10, 100, 1000), benchmark.DEFAULT_SCALES)

    def test_default_counts_queue_and_failure_results_are_exact(self):
        report = benchmark.build_report()

        self.assertEqual("topic-03-local-request-scale-001", report["benchmark_id"])
        self.assertEqual(
            [10, 100, 1000],
            [row["request_count"] for row in report["scales"]],
        )
        for row in report["scales"]:
            scale = row["request_count"]
            cycles = scale // 5
            with self.subTest(scale=scale):
                self.assertEqual(
                    {
                        "cancelled": cycles,
                        "failed": 0,
                        "rejected": 0,
                        "succeeded": 2 * cycles,
                        "terminal": scale,
                        "timed_out": 2 * cycles,
                    },
                    row["counts"],
                )
                self.assertEqual(
                    {
                        "enqueued": scale,
                        "dequeued": scale,
                        "max_depth": scale,
                        "remaining": 0,
                    },
                    row["queue"],
                )
                expected_failure_sequences = [
                    sequence
                    for cycle in range(cycles)
                    for sequence in (5 * cycle + 3, 5 * cycle + 5)
                ]
                failures = row["failures"]
                self.assertEqual(2 * cycles, failures["count"])
                self.assertEqual(
                    {"timed_out": 2 * cycles}, failures["by_outcome"]
                )
                self.assertEqual(
                    expected_failure_sequences,
                    [result["sequence"] for result in failures["results"]],
                )
                for result in failures["results"]:
                    self.assertEqual("timed_out", result["outcome"])
                    self.assertIsNone(result["error_code"])

    def test_partial_fixture_cycle_preserves_failure_identity(self):
        report = benchmark.build_report(scales=(1, 2, 7))
        first, second, seventh = report["scales"]

        self.assertEqual(1, first["counts"]["succeeded"])
        self.assertEqual(0, first["failures"]["count"])
        self.assertEqual(1, second["counts"]["succeeded"])
        self.assertEqual(1, second["counts"]["cancelled"])
        self.assertEqual(0, second["failures"]["count"])
        self.assertEqual(
            {
                "cancelled": 2,
                "failed": 0,
                "rejected": 0,
                "succeeded": 3,
                "terminal": 7,
                "timed_out": 2,
            },
            seventh["counts"],
        )
        self.assertEqual(
            [3, 5],
            [result["sequence"] for result in seventh["failures"]["results"]],
        )
        self.assertEqual(
            {
                "sequence": 3,
                "request_id": "SYNTH-T03-REQUEST-04",
                "run_id": "SYNTH-T03-RUN-04-01",
                "attempt": 1,
                "outcome": "timed_out",
                "error_code": None,
            },
            seventh["failures"]["results"][0],
        )
        self.assertNotIn(
            7,
            [result["sequence"] for result in seventh["failures"]["results"]],
        )

    def test_repeated_reports_are_deterministic(self):
        self.assertEqual(
            benchmark.build_report(scales=(5, 10)),
            benchmark.build_report(scales=(5, 10)),
        )

    def test_invalid_ladders_are_rejected(self):
        invalid_scales = (
            (),
            (0,),
            (-1, 1),
            (1, 1, 2),
            (2, 1, 3),
            (True,),
            (1.0,),
        )
        for scales in invalid_scales:
            with self.subTest(scales=scales), self.assertRaises(ValueError):
                benchmark.build_report(scales=scales)

    def test_local_command_emits_machine_readable_json_for_required_scales(self):
        completed = subprocess.run(
            [sys.executable, str(SPIKE_DIR / "benchmarks" / "topic-03-scale.py")],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual("", completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(
            [10, 100, 1000],
            [row["request_count"] for row in report["scales"]],
        )
        for row in report["scales"]:
            with self.subTest(scale=row["request_count"]):
                self.assertEqual(
                    row["request_count"],
                    row["queue"]["enqueued"],
                )
                self.assertEqual(
                    row["request_count"],
                    row["queue"]["dequeued"],
                )
                self.assertEqual(0, row["queue"]["remaining"])
                self.assertEqual(
                    row["failures"]["count"],
                    sum(row["failures"]["by_outcome"].values()),
                )
                self.assertEqual(
                    row["failures"]["count"],
                    len(row["failures"]["results"]),
                )


if __name__ == "__main__":
    unittest.main()
