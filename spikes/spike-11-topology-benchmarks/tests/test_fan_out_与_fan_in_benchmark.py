import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "benchmarks"))

from bench_fan_out_与_fan_in import (
    SCALE_LADDER,
    build_benchmark_report,
    run_scale,
)


class FanOutFanInBenchmarkTest(unittest.TestCase):
    def test_scale_ladder_report_is_repeatable_and_machine_readable(self):
        first = build_benchmark_report()
        second = build_benchmark_report()

        self.assertEqual(first, second)
        self.assertEqual(list(SCALE_LADDER), first["workload"]["scale_ladder"])
        self.assertEqual(
            [1, 10, 100],
            [result["branch_count"] for result in first["results"]],
        )
        self.assertEqual(first, json.loads(json.dumps(first)))

    def test_counts_describe_each_completed_fan_out_fan_in_graph(self):
        for result in build_benchmark_report()["results"]:
            with self.subTest(branch_count=result["branch_count"]):
                branch_count = result["branch_count"]
                self.assertEqual(
                    {
                        "branch_count": branch_count,
                        "node_count": branch_count + 2,
                        "edge_count": branch_count * 2,
                        "root_fan_out_count": branch_count,
                        "join_fan_in_count": branch_count,
                        "ok": True,
                        "executed_node_count": branch_count + 2,
                        "input_read_count": branch_count * 2,
                        "join_output": branch_count,
                    },
                    result,
                )

    def test_single_branch_boundary_has_one_input_and_output(self):
        result = run_scale(1)

        self.assertTrue(result["ok"])
        self.assertEqual(3, result["node_count"])
        self.assertEqual(2, result["edge_count"])
        self.assertEqual(1, result["root_fan_out_count"])
        self.assertEqual(1, result["join_fan_in_count"])
        self.assertEqual(1, result["join_output"])


if __name__ == "__main__":
    unittest.main()
