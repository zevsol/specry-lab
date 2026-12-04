import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "benchmarks"))

from bench_嵌套_subflow import (
    SCALE_LADDER,
    build_benchmark_report,
    build_graph,
    run_scale,
)


class NestedSubflowBenchmarkTest(unittest.TestCase):
    def test_scale_ladder_report_is_repeatable_and_machine_readable(self):
        first = build_benchmark_report()
        second = build_benchmark_report()

        self.assertEqual(first, second)
        self.assertGreaterEqual(len(first["results"]), 3)
        self.assertEqual(list(SCALE_LADDER), first["workload"]["scale_ladder"])
        self.assertEqual(
            [1, 10, 100],
            [result["subflow_depth"] for result in first["results"]],
        )
        self.assertEqual(first, json.loads(json.dumps(first)))

    def test_counts_describe_each_completed_nested_subflow_chain(self):
        for result in build_benchmark_report()["results"]:
            with self.subTest(subflow_depth=result["subflow_depth"]):
                depth = result["subflow_depth"]
                self.assertEqual(
                    {
                        "subflow_depth": depth,
                        "declared_node_count": depth * 2 + 3,
                        "declared_edge_count": depth + 2,
                        "declared_subflow_count": depth,
                        "ok": True,
                        "executed_node_count": depth * 2 + 3,
                        "executed_subflow_count": depth,
                        "input_read_count": depth + 2,
                        "final_output": 1,
                    },
                    result,
                )

    def test_single_subflow_boundary_has_one_internal_value_mapping(self):
        graph = build_graph(1)
        subflow = graph["nodes"][1]["subflow"]
        result = run_scale(1)

        self.assertEqual("entry_0000", subflow["entry"])
        self.assertEqual("output_0000", subflow["output"])
        self.assertEqual(2, len(subflow["nodes"]))
        self.assertEqual(1, len(subflow["edges"]))
        self.assertTrue(result["ok"])
        self.assertEqual(1, result["executed_subflow_count"])
        self.assertEqual(5, result["executed_node_count"])
        self.assertEqual(3, result["input_read_count"])
        self.assertEqual(1, result["final_output"])


if __name__ == "__main__":
    unittest.main()
