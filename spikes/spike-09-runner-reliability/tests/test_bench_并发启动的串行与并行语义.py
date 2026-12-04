import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_并发启动的串行与并行语义")


class ConcurrentStartBenchmarkTests(unittest.TestCase):
    def test_default_ladder_contains_three_increasing_scales(self):
        self.assertEqual((10, 100, 1000), benchmark.DEFAULT_SCALES)
        self.assertEqual(3, benchmark.DEFAULT_REPETITIONS)

    def test_paired_modes_have_exact_logical_counts_for_partial_cycles(self):
        report = benchmark.build_report(scales=(1, 2, 5), repetitions=2)

        self.assertEqual(
            "concurrent-start-serial-parallel-scale-ladder-001",
            report["benchmark_id"],
        )
        self.assertEqual(
            [1, 2, 5], [row["request_count"] for row in report["scales"]]
        )
        for row in report["scales"]:
            scale = row["request_count"]
            total_duration_ticks = 3 * (scale // 2) + 2 * (scale % 2)
            for iteration in row["iterations"]:
                serial = dict(iteration["modes"]["serial"])
                parallel = dict(iteration["modes"]["parallel"])
                for observation in (serial, parallel):
                    elapsed_ns = observation.pop("elapsed_ns")
                    self.assertIsInstance(elapsed_ns, int)
                    self.assertGreaterEqual(elapsed_ns, 0)

                self.assertEqual(
                    {
                        "succeeded": scale,
                        "diagnostics": 0,
                        "max_in_flight": 1,
                        "distinct_start_ticks": scale,
                        "total_duration_ticks": total_duration_ticks,
                        "logical_makespan_ticks": total_duration_ticks,
                        "input_order_preserved": True,
                    },
                    serial,
                )
                self.assertEqual(
                    {
                        "succeeded": scale,
                        "diagnostics": 0,
                        "max_in_flight": scale,
                        "distinct_start_ticks": 1,
                        "total_duration_ticks": total_duration_ticks,
                        "logical_makespan_ticks": 2,
                        "input_order_preserved": True,
                    },
                    parallel,
                )

    def test_logical_observations_are_stable_across_repetitions(self):
        report = benchmark.build_report(scales=(3, 6, 9), repetitions=2)

        for row in report["scales"]:
            first, second = row["iterations"]
            for mode in ("serial", "parallel"):
                with self.subTest(scale=row["request_count"], mode=mode):
                    self.assertEqual(
                        {
                            key: value
                            for key, value in first["modes"][mode].items()
                            if key != "elapsed_ns"
                        },
                        {
                            key: value
                            for key, value in second["modes"][mode].items()
                            if key != "elapsed_ns"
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
                str(SPIKE_DIR / "benchmarks" / "bench_并发启动的串行与并行语义.py"),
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
            self.assertEqual(1, len(row["iterations"]))
            modes = row["iterations"][0]["modes"]
            self.assertEqual({"serial", "parallel"}, set(modes))
            for mode in ("serial", "parallel"):
                self.assertEqual(row["request_count"], modes[mode]["succeeded"])
                self.assertEqual(0, modes[mode]["diagnostics"])


if __name__ == "__main__":
    unittest.main()
