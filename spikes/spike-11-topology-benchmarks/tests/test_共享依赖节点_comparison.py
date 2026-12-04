import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 共享依赖节点 import run_shared_dependency
from 共享依赖节点_comparison import (
    FIXTURE_FILENAMES,
    build_comparison,
    run_shared_dependency_at_node,
)


class SharedDependencyComparisonTest(unittest.TestCase):
    def load_fixture(self, filename):
        with (SPIKE_ROOT / "fixtures" / filename).open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_successful_fixtures_have_identical_strategy_results(self):
        for filename in (
            "共享依赖节点-valid.json",
            "共享依赖节点-boundary-empty.json",
            "共享依赖节点-boundary-unicode.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load_fixture(filename)
                graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

                preflight = run_shared_dependency(graph)
                at_node = run_shared_dependency_at_node(graph)

                self.assertEqual(fixture["expected"], preflight)
                self.assertEqual(preflight, at_node)

    def test_invalid_fixture_distinguishes_partial_execution(self):
        fixture = self.load_fixture("共享依赖节点-invalid.json")
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        preflight = run_shared_dependency(graph)
        at_node = run_shared_dependency_at_node(graph)

        self.assertEqual(fixture["expected"], preflight)
        self.assertNotIn("trajectory", preflight)
        self.assertNotIn("execution_counts", preflight)
        self.assertNotIn("final_values", preflight)
        self.assertFalse(at_node["ok"])
        self.assertEqual(preflight["diagnostics"], at_node["diagnostics"])
        self.assertEqual(["root"], at_node["completion_sequence"])
        self.assertEqual(
            {"root": 1, "shared": 0, "left": 0, "right": 0, "join": 0},
            at_node["execution_counts"],
        )
        self.assertEqual({"root": 2}, at_node["final_values"])
        self.assertEqual(
            [{"index": 0, "name": "root", "inputs": {}, "output": 2}],
            at_node["trajectory"],
        )

    def test_at_node_checks_missing_outgoing_target_after_shared(self):
        graph = {
            "nodes": [{"name": "root", "value": 2}, {"name": "shared"}],
            "edges": [
                {"source": "root", "target": "shared"},
                {"source": "shared", "target": "missing"},
            ],
        }

        result = run_shared_dependency_at_node(graph)

        self.assertFalse(result["ok"])
        self.assertEqual(["root", "shared"], result["completion_sequence"])
        self.assertEqual({"root": 1, "shared": 1}, result["execution_counts"])
        self.assertEqual({"root": 2, "shared": 2}, result["final_values"])
        self.assertEqual("edges[1].target", result["diagnostics"][0]["path"])

    def test_at_node_checks_disconnected_invalid_edge_before_success(self):
        graph = {
            "nodes": [{"name": "root", "value": 2}],
            "edges": [{"source": "missing", "target": "also_missing"}],
        }

        result = run_shared_dependency_at_node(graph)

        self.assertFalse(result["ok"])
        self.assertEqual(["root"], result["completion_sequence"])
        self.assertEqual({"root": 1}, result["execution_counts"])
        self.assertEqual(2, len(result["diagnostics"]))
        self.assertEqual(
            ["edges[0].source", "edges[0].target"],
            [item["path"] for item in result["diagnostics"]],
        )

    def test_report_uses_one_fixed_fixture_sequence_and_is_repeatable(self):
        first = build_comparison()
        second = build_comparison()

        self.assertEqual(first, second)
        self.assertEqual(
            [f"fixtures/{filename}" for filename in FIXTURE_FILENAMES],
            [case["fixture"] for case in first["cases"]],
        )
        self.assertEqual(
            ["preflight_all", "validate_at_node"], first["strategies"]
        )
        invalid = first["cases"][1]
        self.assertEqual([], invalid["preflight_all"]["executed_nodes"])
        self.assertEqual(["root"], invalid["validate_at_node"]["executed_nodes"])
        self.assertIsNone(invalid["preflight_all"]["execution_counts"])
        self.assertIsNone(invalid["preflight_all"]["final_values"])
        self.assertEqual(
            {"root": 1, "shared": 0, "left": 0, "right": 0, "join": 0},
            invalid["validate_at_node"]["execution_counts"],
        )
        self.assertEqual(
            {"root": 2}, invalid["validate_at_node"]["final_values"]
        )
        json.dumps(first, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
