import contextlib
import importlib
import io
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("topic-02-scale")


class Topic02ScaleBenchmarkTests(unittest.TestCase):
    def test_fixed_ladder_has_exact_projection_counts(self):
        observations = benchmark.run_ladder()

        self.assertEqual(
            [10, 100, 1000],
            [item["record_count"] for item in observations],
        )
        for observation in observations:
            record_count = observation["record_count"]
            self.assertIs(observation["valid"], True)
            self.assertEqual(0, observation["diagnostic_count"])
            self.assertEqual(
                (record_count + 1) // 2,
                observation["data_node_record_count"],
            )
            self.assertEqual(
                record_count // 2,
                observation["operation_record_count"],
            )
            self.assertEqual(record_count, observation["projection_node_count"])
            self.assertEqual(
                record_count // 2,
                observation["projection_edge_count"],
            )
            self.assertGreater(observation["input_bytes"], 0)

    def test_repeated_scale_has_identical_counts(self):
        self.assertEqual(benchmark.run_scale(10), benchmark.run_scale(10))

    def test_main_emits_one_json_object_per_scale(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            benchmark.main()

        observations = [
            json.loads(line) for line in output.getvalue().splitlines()
        ]

        self.assertEqual(3, len(observations))
        self.assertEqual(
            [10, 100, 1000],
            [item["record_count"] for item in observations],
        )
        self.assertEqual(
            [10, 100, 1000],
            [item["projection_node_count"] for item in observations],
        )
        self.assertEqual(
            [5, 50, 500],
            [item["projection_edge_count"] for item in observations],
        )


if __name__ == "__main__":
    unittest.main()
