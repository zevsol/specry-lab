import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_yaml_canonicalization import (
    NODE_COUNTS,
    REPETITIONS,
    build_report,
    build_source,
    measure_scale,
)


class YamlCanonicalizationBenchmarkTests(unittest.TestCase):
    def test_default_ladder_has_three_fixed_increasing_scales(self):
        self.assertEqual(NODE_COUNTS, (10, 100, 1000))
        self.assertGreaterEqual(len(NODE_COUNTS), 3)
        self.assertEqual(list(NODE_COUNTS), sorted(set(NODE_COUNTS)))
        self.assertGreater(REPETITIONS, 0)

    def test_report_is_machine_readable_and_records_counts_and_time(self):
        report = build_report((0, 1, 2))
        decoded = json.loads(json.dumps(report, allow_nan=False))

        self.assertEqual(decoded["benchmark"], "yaml-canonicalization")
        self.assertEqual(decoded["scale_unit"], "nodes")
        self.assertEqual(len(decoded["results"]), 3)
        for node_count, result in zip((0, 1, 2), decoded["results"]):
            with self.subTest(node_count=node_count):
                self.assertEqual(result["node_count"], node_count)
                self.assertEqual(result["canonicalization_count"], REPETITIONS)
                self.assertGreaterEqual(result["elapsed_nanoseconds"], 0)
                self.assertGreater(result["input_bytes"], 0)
                self.assertGreater(result["input_lines"], 0)
                self.assertGreater(result["output_bytes"], 0)
                self.assertGreater(result["output_lines"], 0)

    def test_repeat_runs_preserve_all_non_timing_measurements(self):
        first = build_report((1, 2))["results"]
        second = build_report((1, 2))["results"]
        without_timing = [
            {key: value for key, value in result.items() if key != "elapsed_nanoseconds"}
            for result in first
        ]
        repeated_without_timing = [
            {key: value for key, value in result.items() if key != "elapsed_nanoseconds"}
            for result in second
        ]

        self.assertEqual(without_timing, repeated_without_timing)

    def test_empty_scale_is_valid_and_negative_scale_is_rejected(self):
        self.assertEqual(build_source(0), "nodes: []\n")
        empty_result = measure_scale(0)
        self.assertEqual(empty_result["node_count"], 0)
        self.assertEqual(empty_result["input_lines"], 1)
        self.assertEqual(empty_result["output_lines"], 1)

        with self.assertRaisesRegex(ValueError, "node_count must be non-negative"):
            build_source(-1)


if __name__ == "__main__":
    unittest.main()
