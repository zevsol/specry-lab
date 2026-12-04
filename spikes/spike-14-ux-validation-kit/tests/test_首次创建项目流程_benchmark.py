from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_首次创建项目流程 import build_report, main, synthetic_document


class FirstProjectBenchmarkTests(unittest.TestCase):
    def test_fixed_scale_ladder_reports_counts_and_durations(self):
        report = build_report(repetitions=2)

        self.assertEqual([1, 10, 100], report["scale_ladder"])
        self.assertEqual([1, 10, 100], [row["idea_count"] for row in report["results"]])
        self.assertEqual("validate_document", report["operation"])
        self.assertIsNone(report["performance_target"])
        for row in report["results"]:
            with self.subTest(idea_count=row["idea_count"]):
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

    def test_synthetic_documents_are_deterministic_and_scale_only_ideas(self):
        first = synthetic_document(3)
        second = synthetic_document(3)

        self.assertEqual(first, second)
        self.assertEqual(3, len(first["ideas"]))
        self.assertEqual("idea.synthetic.benchmark.000000", first["ideas"][0]["id"])
        self.assertEqual("idea.synthetic.benchmark.000002", first["ideas"][2]["id"])
        for name in ("architecture", "flows", "tasks"):
            self.assertEqual([], first[name])

    def test_main_emits_machine_readable_json(self):
        output = io.StringIO()

        with redirect_stdout(output):
            main()

        report = json.loads(output.getvalue())
        self.assertEqual("首次创建项目流程", report["topic"])
        self.assertEqual(5, report["repetitions"])
        self.assertEqual(3, len(report["results"]))


if __name__ == "__main__":
    unittest.main()
