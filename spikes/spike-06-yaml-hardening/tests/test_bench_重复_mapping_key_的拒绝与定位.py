import contextlib
import importlib
import io
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_重复_mapping_key_的拒绝与定位")


class DuplicateMappingKeyBenchmarkTests(unittest.TestCase):
    def test_fixed_ladder_rejects_counts_and_locates_every_scale(self):
        observations = benchmark.run_ladder()

        self.assertGreaterEqual(len(observations), 3)
        self.assertEqual(
            [10, 100, 1000],
            [item["duplicate_groups"] for item in observations],
        )
        for observation in observations:
            scale = observation["duplicate_groups"]
            self.assertIs(observation["valid"], False)
            self.assertIs(observation["document_returned"], False)
            self.assertEqual(scale, observation["diagnostic_count"])
            self.assertGreater(observation["input_bytes"], 0)
            self.assertIsInstance(observation["elapsed_ns"], int)
            self.assertGreaterEqual(observation["elapsed_ns"], 0)
            self.assertEqual(
                {
                    "code": "duplicate-mapping-key",
                    "path": "root.item_0000.owner",
                    "source": benchmark.SOURCE,
                    "line": 4,
                    "column": 5,
                },
                observation["first_diagnostic"],
            )
            self.assertEqual(
                {
                    "code": "duplicate-mapping-key",
                    "path": f"root.item_{scale - 1:04d}.owner",
                    "source": benchmark.SOURCE,
                    "line": 3 * scale + 1,
                    "column": 5,
                },
                observation["last_diagnostic"],
            )

    def test_repeated_scale_has_identical_counts_and_locations(self):
        first = benchmark.run_scale(3)
        second = benchmark.run_scale(3)

        first.pop("elapsed_ns")
        second.pop("elapsed_ns")

        self.assertEqual(first, second)

    def test_zero_duplicate_groups_is_an_accepted_control(self):
        observation = benchmark.run_scale(0)

        self.assertIs(observation["valid"], True)
        self.assertIs(observation["document_returned"], True)
        self.assertEqual(0, observation["diagnostic_count"])
        self.assertIsNone(observation["first_diagnostic"])
        self.assertIsNone(observation["last_diagnostic"])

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
            [item["duplicate_groups"] for item in observations],
        )
        self.assertEqual(
            [10, 100, 1000],
            [item["diagnostic_count"] for item in observations],
        )


if __name__ == "__main__":
    unittest.main()
