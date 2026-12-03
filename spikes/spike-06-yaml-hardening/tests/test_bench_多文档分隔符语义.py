import contextlib
import importlib
import io
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_多文档分隔符语义")


class MultiDocumentSeparatorBenchmarkTests(unittest.TestCase):
    def test_fixed_ladder_counts_only_real_additional_documents(self):
        observations = benchmark.run_ladder()

        self.assertGreaterEqual(len(observations), 3)
        self.assertEqual(
            [10, 100, 1000],
            [item["generated_document_count"] for item in observations],
        )
        self.assertEqual(
            [726, 7296, 72996],
            [item["input_bytes"] for item in observations],
        )
        for observation in observations:
            scale = observation["generated_document_count"]
            self.assertEqual(
                scale - 1,
                observation["generated_explicit_separator_count"],
            )
            self.assertEqual(
                2 * scale,
                observation["generated_block_scalar_marker_count"],
            )
            self.assertIs(observation["valid"], False)
            self.assertIs(observation["document_returned"], False)
            self.assertEqual(scale - 1, observation["diagnostic_count"])
            self.assertIsInstance(observation["elapsed_ns"], int)
            self.assertGreaterEqual(observation["elapsed_ns"], 0)
            self.assertEqual(
                {
                    "code": "multiple-documents",
                    "path": "documents[1]",
                    "source": benchmark.SOURCE,
                    "line": 6,
                    "column": 1,
                },
                observation["first_diagnostic"],
            )
            self.assertEqual(
                {
                    "code": "multiple-documents",
                    "path": f"documents[{scale - 1}]",
                    "source": benchmark.SOURCE,
                    "line": 6 * (scale - 1),
                    "column": 1,
                },
                observation["last_diagnostic"],
            )

    def test_repeated_scale_has_identical_counts_and_locations(self):
        first = benchmark.run_scale(3)
        second = benchmark.run_scale(3)

        first.pop("elapsed_ns")
        second.pop("elapsed_ns")

        self.assertEqual(first, second)

    def test_single_document_with_block_scalar_markers_is_accepted(self):
        observation = benchmark.run_scale(1)

        self.assertEqual(1, observation["generated_document_count"])
        self.assertEqual(0, observation["generated_explicit_separator_count"])
        self.assertEqual(2, observation["generated_block_scalar_marker_count"])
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
            [item["generated_document_count"] for item in observations],
        )
        self.assertEqual(
            [9, 99, 999],
            [item["diagnostic_count"] for item in observations],
        )
        self.assertEqual(
            [20, 200, 2000],
            [item["generated_block_scalar_marker_count"] for item in observations],
        )


if __name__ == "__main__":
    unittest.main()
