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

    def test_empty_subflow_boundary_reports_entry_and_output_diagnostics(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "嵌套-subflow-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_nested_subflow(graph)

        self.assertEqual([], fixture["nodes"][0]["subflow"]["nodes"])
        self.assertEqual([], fixture["nodes"][0]["subflow"]["edges"])
        self.assertEqual(fixture["expected"], actual)
        self.assertFalse(actual["ok"])
        self.assertEqual(
            ["NESTED_SUBFLOW_MISSING_NODE", "NESTED_SUBFLOW_MISSING_NODE"],
            [diagnostic["code"] for diagnostic in actual["diagnostics"]],
        )
        self.assertEqual(
            ["nodes[0].subflow.entry", "nodes[0].subflow.output"],
            [diagnostic["path"] for diagnostic in actual["diagnostics"]],
        )
        self.assertEqual(actual["diagnostics"][0]["message"], actual["error"])
        self.assertNotIn("trajectory", actual)
        self.assertEqual(actual, run_nested_subflow(graph))

    def test_unicode_names_are_preserved_through_two_nested_subflows(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "嵌套-subflow-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_nested_subflow(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(["根🙂", "子流程🧩"], actual["completion_sequence"])
        first_subflow = actual["trajectory"][1]["subflow"]
        self.assertEqual(
            ["入口→一", "内层∑", "出口→一"],
            first_subflow["completion_sequence"],
        )
        second_subflow = first_subflow["trajectory"][1]["subflow"]
        self.assertEqual(["入口→二", "出口→二"], second_subflow["completion_sequence"])
        self.assertEqual(
            {"入口→二": 2},
            second_subflow["trajectory"][1]["inputs"],
        )
        self.assertEqual({"内层∑": 2}, first_subflow["trajectory"][2]["inputs"])
        self.assertEqual(2, actual["final_values"]["子流程🧩"])
        self.assertEqual(actual, run_nested_subflow(graph))


if __name__ == "__main__":
    unittest.main()
