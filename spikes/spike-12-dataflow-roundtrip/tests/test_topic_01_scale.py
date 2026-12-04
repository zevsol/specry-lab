import importlib.util
import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

BENCHMARK_SPEC = importlib.util.spec_from_file_location(
    "topic_01_scale", SPIKE_DIR / "benchmarks" / "topic-01-scale.py"
)
BENCHMARK_MODULE = importlib.util.module_from_spec(BENCHMARK_SPEC)
BENCHMARK_SPEC.loader.exec_module(BENCHMARK_MODULE)

NODE_COUNTS = BENCHMARK_MODULE.NODE_COUNTS
build_report = BENCHMARK_MODULE.build_report
build_source = BENCHMARK_MODULE.build_source
measure_scale = BENCHMARK_MODULE.measure_scale

from yaml_multiformat_roundtrip import round_trip


class Topic01ScaleBenchmarkTests(unittest.TestCase):
    def test_default_ladder_has_the_required_scales(self):
        self.assertEqual(NODE_COUNTS, (10, 100, 1000))

    def test_report_records_lines_and_semantic_losses_for_each_scale(self):
        report = build_report((0, 1, 2))
        decoded = json.loads(json.dumps(report, ensure_ascii=False, allow_nan=False))

        self.assertEqual(decoded["benchmark"], "topic-01-scale")
        self.assertEqual(decoded["scale_unit"], "nodes")
        self.assertEqual(
            decoded["round_trip"],
            "YAML -> JSON -> Markdown fenced JSON -> YAML",
        )
        self.assertEqual(len(decoded["results"]), 3)

        for node_count, result in zip((0, 1, 2), decoded["results"]):
            with self.subTest(node_count=node_count):
                source = build_source(node_count)
                expected = round_trip(source)
                self.assertEqual(result["node_count"], node_count)
                self.assertEqual(result["returned_node_count"], node_count)
                self.assertEqual(result["input_lines"], len(source.splitlines()))
                self.assertEqual(result["json_lines"], len(expected.json_text.splitlines()))
                self.assertEqual(
                    result["markdown_lines"], len(expected.markdown_text.splitlines())
                )
                self.assertEqual(result["output_lines"], len(expected.yaml_text.splitlines()))
                self.assertEqual(result["loss_count"], len(expected.differences))
                self.assertEqual(result["loss_count"], 0)
                self.assertEqual(result["loss_counts_by_code"], {})

    def test_known_line_counts_cover_empty_and_non_empty_inputs(self):
        empty = measure_scale(0)
        self.assertEqual(
            (
                empty["input_lines"],
                empty["json_lines"],
                empty["markdown_lines"],
                empty["output_lines"],
            ),
            (1, 3, 7, 1),
        )

        one = measure_scale(1)
        self.assertEqual(
            (
                one["input_lines"],
                one["json_lines"],
                one["markdown_lines"],
                one["output_lines"],
            ),
            (5, 10, 14, 5),
        )

    def test_reports_are_repeatable_and_negative_scale_is_rejected(self):
        self.assertEqual(build_report((1, 2)), build_report((1, 2)))
        with self.assertRaisesRegex(ValueError, "node_count must be non-negative"):
            build_source(-1)


if __name__ == "__main__":
    unittest.main()
