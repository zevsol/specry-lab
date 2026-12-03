import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_能力与证据目录")


class CapabilityEvidenceCatalogBenchmarkTests(unittest.TestCase):
    def test_scale_ladder_returns_deterministic_counts(self):
        first = benchmark.run_benchmark()
        second = benchmark.run_benchmark()

        self.assertEqual(first, second)
        self.assertEqual(first["scale_ladder"], [1, 10, 100, 1000])
        self.assertGreaterEqual(len(first["results"]), 3)
        for scale, row in zip(first["scale_ladder"], first["results"]):
            with self.subTest(scale=scale):
                self.assertEqual(row["scale"], scale)
                self.assertEqual(row["input_capability_count"], scale)
                self.assertEqual(row["output_capability_count"], scale)
                self.assertEqual(row["diagnostic_count"], 0)
                self.assertTrue(row["input_is_reverse_sorted"])
                self.assertTrue(row["output_is_sorted"])
                self.assertEqual(
                    row["first_output_capability_id"], "synthetic.catalog.0000"
                )
                self.assertEqual(
                    row["last_output_capability_id"],
                    f"synthetic.catalog.{scale - 1:04d}",
                )

    def test_cli_emits_repeatable_machine_readable_results(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "benchmarks" / "bench_能力与证据目录.py"),
        ]

        first = subprocess.run(command, check=True, capture_output=True, text=True)
        second = subprocess.run(command, check=True, capture_output=True, text=True)
        payload = json.loads(first.stdout)

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(payload["metric"], "counts")
        self.assertTrue(payload["synthetic_data"])
        self.assertEqual(
            [row["scale"] for row in payload["results"]], [1, 10, 100, 1000]
        )


if __name__ == "__main__":
    unittest.main()
