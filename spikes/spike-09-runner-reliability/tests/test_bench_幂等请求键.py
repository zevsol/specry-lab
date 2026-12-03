import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_幂等请求键")


class IdempotencyRequestKeyBenchmarkTests(unittest.TestCase):
    def test_default_ladder_contains_three_increasing_scales(self):
        self.assertEqual((10, 100, 1000), benchmark.DEFAULT_SCALES)
        self.assertEqual(3, benchmark.DEFAULT_REPETITIONS)

    def test_exact_replay_pairs_have_deterministic_counts(self):
        report = benchmark.build_report(scales=(1, 2, 5), repetitions=2)

        self.assertEqual(
            "idempotency-request-key-scale-ladder-001",
            report["benchmark_id"],
        )
        self.assertEqual(
            [1, 2, 5], [row["request_count"] for row in report["scales"]]
        )
        for row in report["scales"]:
            scale = row["request_count"]
            expected_executed = (scale + 1) // 2
            for iteration in row["iterations"]:
                observation = dict(iteration)
                self.assertEqual(
                    row["iterations"].index(iteration) + 1,
                    observation.pop("iteration"),
                )
                elapsed_ns = observation.pop("elapsed_ns")
                self.assertIsInstance(elapsed_ns, int)
                self.assertGreaterEqual(elapsed_ns, 0)
                self.assertEqual(
                    {
                        "execution_count": expected_executed,
                        "executed": expected_executed,
                        "replayed": scale // 2,
                        "result_count": scale,
                        "distinct_idempotency_keys": expected_executed,
                        "diagnostics": 0,
                        "replay_responses_match_first": True,
                    },
                    observation,
                )

    def test_logical_observations_are_stable_across_repetitions(self):
        report = benchmark.build_report(scales=(3, 6, 9), repetitions=2)

        for row in report["scales"]:
            first, second = row["iterations"]
            self.assertEqual(
                {
                    key: value
                    for key, value in first.items()
                    if key not in ("elapsed_ns", "iteration")
                },
                {
                    key: value
                    for key, value in second.items()
                    if key not in ("elapsed_ns", "iteration")
                },
            )

    def test_invalid_ladder_and_repetitions_are_rejected(self):
        invalid_scales = (
            (),
            (0, 1),
            (-1, 1),
            (1, 1, 2),
            (2, 1, 3),
            (True,),
            (1.0,),
        )
        for scales in invalid_scales:
            with self.subTest(scales=scales), self.assertRaises(ValueError):
                benchmark.build_report(scales=scales, repetitions=1)

        for repetitions in (0, -1, True, 1.0):
            with self.subTest(repetitions=repetitions), self.assertRaises(ValueError):
                benchmark.build_report(scales=(1, 2, 3), repetitions=repetitions)

    def test_local_command_emits_machine_readable_json_for_three_scales(self):
        completed = subprocess.run(
            [
                sys.executable,
                str(SPIKE_DIR / "benchmarks" / "bench_幂等请求键.py"),
                "--scales",
                "1",
                "2",
                "5",
                "--repetitions",
                "1",
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        self.assertEqual("", completed.stderr)
        report = json.loads(completed.stdout)
        self.assertEqual(
            [1, 2, 5], [row["request_count"] for row in report["scales"]]
        )
        self.assertEqual(1, report["measurement"]["repetitions_per_scale"])
        for row in report["scales"]:
            scale = row["request_count"]
            self.assertEqual(1, len(row["iterations"]))
            observation = row["iterations"][0]
            self.assertEqual((scale + 1) // 2, observation["execution_count"])
            self.assertEqual(scale // 2, observation["replayed"])
            self.assertEqual(scale, observation["result_count"])
            self.assertEqual(0, observation["diagnostics"])


if __name__ == "__main__":
    unittest.main()
