import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_root_object_与_additional_properties import (
    SCALE_LADDER,
    benchmark_scale,
    run_benchmark,
)


class RootObjectAndAdditionalPropertiesBenchmarkTests(unittest.TestCase):
    def test_scale_ladder_reports_counts_for_at_least_three_scales(self):
        rows = run_benchmark()

        self.assertGreaterEqual(len(rows), 3)
        self.assertEqual(list(SCALE_LADDER), [row["additional_property_count"] for row in rows])
        self.assertEqual(sorted(set(SCALE_LADDER)), list(SCALE_LADDER))
        for scale, row in zip(SCALE_LADDER, rows):
            with self.subTest(scale=scale):
                self.assertEqual(scale + 4, row["root_property_count"])
                self.assertEqual(scale, row["diagnostic_count"])
                self.assertEqual(
                    {"unknown_root_property": scale}, row["diagnostic_counts"]
                )
                self.assertEqual("/extra~10000~0雪", row["first_diagnostic_path"])
                self.assertEqual(
                    f"/extra~1{scale - 1:04d}~0雪",
                    row["last_diagnostic_path"],
                )
                self.assertTrue(row["diagnostics_sorted_by_path"])
                self.assertTrue(row["input_unchanged"])

    def test_zero_additional_properties_is_a_deterministic_boundary(self):
        self.assertEqual(
            {
                "additional_property_count": 0,
                "root_property_count": 4,
                "diagnostic_count": 0,
                "diagnostic_counts": {},
                "first_diagnostic_path": None,
                "last_diagnostic_path": None,
                "diagnostics_sorted_by_path": True,
                "input_unchanged": True,
            },
            benchmark_scale(0),
        )

    def test_cli_replays_identical_machine_readable_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(
                SPIKE_DIR
                / "benchmarks"
                / "bench_root_object_与_additional_properties.py"
            ),
        ]

        first = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        second = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual("", first.stderr)
        self.assertEqual("", second.stderr)
        lines = first.stdout.splitlines()
        self.assertGreaterEqual(len(lines), 3)
        self.assertEqual(run_benchmark(), [json.loads(line) for line in lines])


if __name__ == "__main__":
    unittest.main()
