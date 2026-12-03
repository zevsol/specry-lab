import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_runner_状态转换表")


class RunnerStateTransitionBenchmarkTests(unittest.TestCase):
    def test_default_ladder_contains_three_increasing_scales(self):
        self.assertEqual((100, 1000, 10000), benchmark.DEFAULT_SCALES)
        self.assertEqual(3, benchmark.DEFAULT_REPETITIONS)

    def test_counts_and_states_are_deterministic_across_scales_and_repetitions(self):
        report = benchmark.build_report(scales=(6, 12, 18), repetitions=2)

        self.assertEqual("runner-state-transition-scale-ladder-001", report["benchmark_id"])
        self.assertEqual([6, 12, 18], [row["request_count"] for row in report["scales"]])
        for row in report["scales"]:
            scale = row["request_count"]
            cycles = scale // 6
            for iteration in row["iterations"]:
                with self.subTest(scale=scale, iteration=iteration["iteration"]):
                    self.assertEqual(2 * cycles, iteration["accepted"])
                    self.assertEqual(4 * cycles, iteration["rejected"])
                    self.assertEqual(cycles, iteration["accepted_terminal"])
                    self.assertEqual(scale, iteration["diagnostics"])
                    self.assertEqual(
                        {
                            "paused": cycles,
                            "queued": cycles,
                            "running": 2 * cycles,
                            "succeeded": 2 * cycles,
                        },
                        iteration["to_state_counts"],
                    )
                    self.assertIsInstance(iteration["elapsed_ns"], int)

    def test_partial_fixture_cycle_has_exact_counts(self):
        report = benchmark.build_report(scales=(1, 6, 7), repetitions=1)

        observations = [
            row["iterations"][0]
            for row in report["scales"]
        ]
        self.assertEqual([1, 2, 3], [row["accepted"] for row in observations])
        self.assertEqual([0, 4, 4], [row["rejected"] for row in observations])
        self.assertEqual([1, 1, 2], [row["accepted_terminal"] for row in observations])
        self.assertEqual([0, 6, 6], [row["diagnostics"] for row in observations])

    def test_invalid_ladder_and_repetitions_are_rejected(self):
        invalid_scales = ((), (0, 1), (-1, 1), (1, 1, 2), (2, 1, 3))
        for scales in invalid_scales:
            with self.subTest(scales=scales), self.assertRaises(ValueError):
                benchmark.build_report(scales=scales, repetitions=1)

        for repetitions in (0, -1):
            with self.subTest(repetitions=repetitions), self.assertRaises(ValueError):
                benchmark.build_report(scales=(1, 2, 3), repetitions=repetitions)

    def test_local_command_emits_machine_readable_json_for_three_scales(self):
        completed = subprocess.run(
            [
                sys.executable,
                str(SPIKE_DIR / "benchmarks" / "bench_runner_状态转换表.py"),
                "--scales",
                "1",
                "6",
                "7",
                "--repetitions",
                "1",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual("", completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual([1, 6, 7], [row["request_count"] for row in report["scales"]])
        self.assertEqual(1, report["measurement"]["repetitions_per_scale"])
        for row in report["scales"]:
            iteration = row["iterations"][0]
            self.assertEqual(
                row["request_count"], iteration["accepted"] + iteration["rejected"]
            )


if __name__ == "__main__":
    unittest.main()
