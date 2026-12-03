import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 嵌套_subflow import run_nested_subflow


class NestedSubflowTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "嵌套-subflow-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_nested_subflow(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_nested_subflow(graph))

    def test_invalid_fixture_reports_precise_diagnostic(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "嵌套-subflow-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_nested_subflow(graph)

        self.assertEqual(fixture["expected"], actual)
        diagnostic = actual["diagnostics"][0]
        self.assertEqual("NESTED_SUBFLOW_MISSING_NODE", diagnostic["code"])
        self.assertEqual("nodes[1].subflow.output", diagnostic["path"])
        self.assertEqual(actual["error"], diagnostic["message"])

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "嵌套-subflow-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["nodes"][1]["subflow"]["entry"] = "z_missing"
        fixture["nodes"][1]["subflow"]["output"] = "a_missing"
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        first = run_nested_subflow(graph)
        second = run_nested_subflow(graph)

        self.assertEqual(
            [
                {
                    "code": "NESTED_SUBFLOW_MISSING_NODE",
                    "path": "nodes[1].subflow.entry",
                    "message": "nodes[1].subflow.entry 引用了未声明的内部节点 z_missing；subflow.entry 必须引用 subflow.nodes 中已声明的节点",
                },
                {
                    "code": "NESTED_SUBFLOW_MISSING_NODE",
                    "path": "nodes[1].subflow.output",
                    "message": "nodes[1].subflow.output 引用了未声明的内部节点 a_missing；subflow.output 必须引用 subflow.nodes 中已声明的节点",
                },
            ],
            first["diagnostics"],
        )
        self.assertEqual(first, second)
        self.assertEqual(first["diagnostics"][0]["message"], first["error"])


if __name__ == "__main__":
    unittest.main()
