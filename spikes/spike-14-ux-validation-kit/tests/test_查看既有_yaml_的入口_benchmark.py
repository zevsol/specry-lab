from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_查看既有_yaml_的入口 import build_report, main, synthetic_document


class ExistingYamlEntryBenchmarkTests(unittest.TestCase):
    def test_fixed_scale_ladder_reports_counts_and_durations(self):
        report = build_report(repetitions=2)

        self.assertEqual([1, 10, 100], report["scale_ladder"])
        self.assertEqual(
            [1, 10, 100],
            [row["operation_count"] for row in report["results"]],
        )
        self.assertEqual("validate_project", report["operation"])
        self.assertIsNone(report["performance_target"])
        for row in report["results"]:
            with self.subTest(operation_count=row["operation_count"]):
                self.assertEqual(
                    2 * row["operation_count"], row["data_node_count"]
                )
                self.assertEqual(row["operation_count"], row["slice_count"])
                self.assertEqual(0, row["diagnostic_count"])
                duration = row["duration_ns"]
                self.assertEqual(2, len(duration["samples"]))
                self.assertTrue(
                    all(
                        isinstance(sample, int) and sample >= 0
                        for sample in duration["samples"]
                    )
                )
                self.assertEqual(min(duration["samples"]), duration["min"])
                self.assertEqual(max(duration["samples"]), duration["max"])
                self.assertLessEqual(duration["min"], duration["median"])
                self.assertLessEqual(duration["median"], duration["max"])

    def test_synthetic_documents_are_deterministic_and_scale_references(self):
        first = synthetic_document(2)
        second = synthetic_document(2)

        self.assertEqual(first, second)
        self.assertEqual(2, len(first["operations"]))
        self.assertEqual(4, len(first["data_nodes"]))
        self.assertEqual(2, len(first["slices"]))
        self.assertEqual(
            "op.synthetic.benchmark.000000", first["operations"][0]["id"]
        )
        self.assertEqual(
            ["data.synthetic.benchmark.input.000001"],
            first["operations"][1]["input_ids"],
        )
        self.assertEqual(
            ["data.synthetic.benchmark.output.000001"],
            first["operations"][1]["output_ids"],
        )
        self.assertEqual(
            ["op.synthetic.benchmark.000001"],
            first["slices"][1]["operation_ids"],
        )

    def test_main_emits_machine_readable_json(self):
        output = io.StringIO()

        with redirect_stdout(output):
            main()

        report = json.loads(output.getvalue())
        self.assertEqual("查看既有 YAML 的入口", report["topic"])
        self.assertEqual(5, report["repetitions"])
        self.assertEqual(3, len(report["results"]))


if __name__ == "__main__":
    unittest.main()
