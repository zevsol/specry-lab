import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_稳定_id_不变量 import DEFAULT_SCALES, benchmark


class StableIdInvariantBenchmarkTest(unittest.TestCase):
    def test_default_ladder_has_three_increasing_scales(self):
        self.assertEqual((10, 100, 1000), DEFAULT_SCALES)
        self.assertGreaterEqual(len(DEFAULT_SCALES), 3)
        self.assertEqual(sorted(set(DEFAULT_SCALES)), list(DEFAULT_SCALES))

    def test_three_small_scales_have_exact_invariant_counts(self):
        results = benchmark((1, 2, 3))["scale_results"]

        self.assertEqual([1, 2, 3], [row["unit_count"] for row in results])
        for row in results:
            with self.subTest(unit_count=row["unit_count"]):
                unit_count = row["unit_count"]
                self.assertEqual(unit_count, row["snapshot_pair_count"])
                self.assertEqual(unit_count, row["stable_identifier_count"])
                self.assertEqual(0, row["unstable_identifier_count"])
                self.assertEqual(unit_count, row["unique_identifier_count"])
                self.assertEqual(0, row["identifier_collision_count"])
                self.assertEqual(
                    unit_count,
                    row["post_alias_removal_stable_identifier_count"],
                )
                self.assertEqual(unit_count, row["exact_expected_result_count"])
                self.assertGreaterEqual(row["elapsed_seconds"], 0)

    def test_non_positive_scale_is_rejected(self):
        for scale in (0, -1):
            with self.subTest(scale=scale):
                with self.assertRaisesRegex(ValueError, "positive integers"):
                    benchmark((scale,))

    def test_local_command_emits_machine_readable_scale_results(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "benchmarks" / "bench_稳定_id_不变量.py"),
            "--sizes",
            "1",
            "2",
            "3",
        ]
        completed = subprocess.run(
            command,
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual("稳定-id-不变量", payload["benchmark_id"])
        self.assertEqual(
            [1, 2, 3],
            [row["unit_count"] for row in payload["scale_results"]],
        )
        self.assertEqual("deterministic_local_synthetic", payload["data_source"])
        self.assertEqual(12, payload["id_length"])
        for row in payload["scale_results"]:
            self.assertEqual(row["unit_count"], row["stable_identifier_count"])
            self.assertEqual(0, row["unstable_identifier_count"])
            self.assertGreaterEqual(row["elapsed_seconds"], 0)


if __name__ == "__main__":
    unittest.main()
