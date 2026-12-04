import importlib.util
import json
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
BENCHMARK_PATH = SPIKE_ROOT / "benchmarks" / "topic-02-scale.py"
BENCHMARK_SPEC = importlib.util.spec_from_file_location(
    "topic_02_scale", BENCHMARK_PATH
)
benchmark = importlib.util.module_from_spec(BENCHMARK_SPEC)
BENCHMARK_SPEC.loader.exec_module(benchmark)
SCALE_LADDER = benchmark.SCALE_LADDER
build_benchmark_report = benchmark.build_benchmark_report


class Topic02ScaleBenchmarkTest(unittest.TestCase):
    def test_scale_ladder_report_is_repeatable_and_machine_readable(self):
        first = build_benchmark_report()

        self.assertEqual(first, build_benchmark_report())
        self.assertEqual(first, json.loads(json.dumps(first)))
        self.assertEqual((10, 100, 1000), SCALE_LADDER)
        self.assertEqual(
            list(SCALE_LADDER), first["workload"]["scale_ladder"]
        )
        self.assertEqual(
            list(SCALE_LADDER),
            [result["node_count"] for result in first["results"]],
        )

    def test_each_scale_reports_graph_completion_and_failure_counts(self):
        expected_counts = ((10, 16), (100, 196), (1000, 1996))
        results = build_benchmark_report()["results"]

        for result, (node_count, edge_count) in zip(results, expected_counts):
            with self.subTest(node_count=node_count):
                self.assertEqual(
                    {
                        "node_count": node_count,
                        "edge_count": edge_count,
                        "completed_count": node_count,
                        "failure_count": 0,
                        "termination_reason": "completed",
                    },
                    result,
                )


if __name__ == "__main__":
    unittest.main()
