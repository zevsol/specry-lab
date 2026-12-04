import contextlib
import importlib
import io
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_alias_深度与展开上限")


class AliasDepthAndExpansionBenchmarkTests(unittest.TestCase):
    def test_fixed_ladder_reaches_both_limits_with_exact_counts(self):
        observations = benchmark.run_ladder()

        self.assertGreaterEqual(len(observations), 3)
        self.assertEqual(
            [4, 16, 64],
            [item["alias_chain_length"] for item in observations],
        )
        for observation in observations:
            depth = observation["alias_chain_length"]
            expansions = depth * (depth + 1) // 2
            self.assertEqual(depth, observation["alias_reference_count"])
            self.assertEqual(depth, observation["generated_max_alias_depth"])
            self.assertEqual(
                expansions,
                observation["generated_alias_expansion_count"],
            )
            self.assertEqual(depth, observation["max_alias_depth_limit"])
            self.assertEqual(
                expansions,
                observation["max_alias_expansions_limit"],
            )
            self.assertIs(observation["valid"], True)
            self.assertIs(observation["document_returned"], True)
            self.assertEqual(0, observation["diagnostic_count"])
            self.assertGreater(observation["input_bytes"], 0)
            self.assertIsInstance(observation["elapsed_ns"], int)
            self.assertGreaterEqual(observation["elapsed_ns"], 0)

    def test_repeated_scale_has_identical_counts_and_outcome(self):
        first = benchmark.run_scale(4)
        second = benchmark.run_scale(4)

        first.pop("elapsed_ns")
        second.pop("elapsed_ns")

        self.assertEqual(first, second)

    def test_single_alias_is_the_minimal_scale(self):
        observation = benchmark.run_scale(1)

        self.assertEqual(1, observation["alias_chain_length"])
        self.assertEqual(1, observation["alias_reference_count"])
        self.assertEqual(1, observation["generated_max_alias_depth"])
        self.assertEqual(1, observation["generated_alias_expansion_count"])
        self.assertIs(observation["valid"], True)
        self.assertEqual(0, observation["diagnostic_count"])

    def test_main_emits_one_json_object_per_scale(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            benchmark.main()

        observations = [
            json.loads(line) for line in output.getvalue().splitlines()
        ]

        self.assertEqual(3, len(observations))
        self.assertEqual(
            [4, 16, 64],
            [item["alias_chain_length"] for item in observations],
        )
        self.assertEqual(
            [10, 136, 2080],
            [item["generated_alias_expansion_count"] for item in observations],
        )


if __name__ == "__main__":
    unittest.main()
