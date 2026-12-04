import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "benchmarks"))

from bench_线性_pipeline import (
    SCALE_LADDER,
    build_benchmark_report,
    run_scale,
)


class LinearPipelineBenchmarkTest(unittest.TestCase):
    def test_scale_ladder_report_is_repeatable_and_machine_readable(self):
        first = build_benchmark_report()
        second = build_benchmark_report()

        self.assertEqual(first, second)
        self.assertEqual(list(SCALE_LADDER), first["workload"]["scale_ladder"])
        self.assertEqual(
            [1, 10, 100],
            [result["stage_count"] for result in first["results"]],
        )
        self.assertEqual(first, json.loads(json.dumps(first)))

    def test_counts_describe_each_completed_linear_pipeline(self):
        for result in build_benchmark_report()["results"]:
            with self.subTest(stage_count=result["stage_count"]):
                stage_count = result["stage_count"]
                self.assertEqual(
                    {
                        "stage_count": stage_count,
                        "dependency_count": stage_count - 1,
                        "ok": True,
                        "executed_stage_count": stage_count,
                        "input_read_count": stage_count,
                        "output_write_count": stage_count,
                        "final_output_character_count": stage_count + 1,
                    },
                    result,
                )

    def test_single_stage_boundary_has_no_dependency(self):
        result = run_scale(1)

        self.assertTrue(result["ok"])
        self.assertEqual(0, result["dependency_count"])
        self.assertEqual(1, result["executed_stage_count"])
        self.assertEqual(2, result["final_output_character_count"])


if __name__ == "__main__":
    unittest.main()
