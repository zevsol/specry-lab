import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 嵌套_subflow import run_nested_subflow
from 嵌套_subflow_comparison import (
    FIXTURE_FILENAMES,
    build_comparison,
    run_nested_subflow_at_subflow,
)


class NestedSubflowComparisonTest(unittest.TestCase):
    def load_fixture(self, filename):
        with (SPIKE_ROOT / "fixtures" / filename).open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_successful_fixtures_have_identical_strategy_results(self):
        for filename in (
            "嵌套-subflow-valid.json",
            "嵌套-subflow-boundary-unicode.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load_fixture(filename)
                graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

                preflight = run_nested_subflow(graph)
                at_subflow = run_nested_subflow_at_subflow(graph)

                self.assertEqual(fixture["expected"], preflight)
                self.assertEqual(preflight, at_subflow)

    def test_invalid_fixture_distinguishes_partial_outer_execution(self):
        fixture = self.load_fixture("嵌套-subflow-invalid.json")
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        preflight = run_nested_subflow(graph)
        at_subflow = run_nested_subflow_at_subflow(graph)

        self.assertEqual(fixture["expected"], preflight)
        self.assertNotIn("trajectory", preflight)
        self.assertNotIn("final_values", preflight)
        self.assertFalse(at_subflow["ok"])
        self.assertEqual(preflight["diagnostics"], at_subflow["diagnostics"])
        self.assertEqual(["root"], at_subflow["completion_sequence"])
        self.assertEqual({"root": 1}, at_subflow["final_values"])
        self.assertEqual(
            [{"index": 0, "name": "root", "inputs": {}, "output": 1}],
            at_subflow["trajectory"],
        )
        self.assertNotIn("child", at_subflow["final_values"])
        self.assertNotIn("after", at_subflow["final_values"])

    def test_empty_subflow_returns_diagnostics_without_executing_nodes(self):
        fixture = self.load_fixture("嵌套-subflow-boundary-empty.json")
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        preflight = run_nested_subflow(graph)
        at_subflow = run_nested_subflow_at_subflow(graph)

        self.assertEqual(fixture["expected"], preflight)
        self.assertFalse(at_subflow["ok"])
        self.assertEqual(preflight["diagnostics"], at_subflow["diagnostics"])
        self.assertEqual([], at_subflow["completion_sequence"])
        self.assertEqual([], at_subflow["trajectory"])
        self.assertEqual({}, at_subflow["final_values"])
        self.assertEqual(
            ["nodes[0].subflow.entry", "nodes[0].subflow.output"],
            [item["path"] for item in at_subflow["diagnostics"]],
        )

    def test_nested_defect_is_checked_before_selected_subtree_runs(self):
        fixture = self.load_fixture("嵌套-subflow-boundary-unicode.json")
        fixture["nodes"][1]["subflow"]["nodes"][1]["subflow"]["output"] = "missing"
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        preflight = run_nested_subflow(graph)
        at_subflow = run_nested_subflow_at_subflow(graph)

        self.assertFalse(preflight["ok"])
        self.assertFalse(at_subflow["ok"])
        self.assertEqual(preflight["diagnostics"], at_subflow["diagnostics"])
        self.assertEqual(
            "nodes[1].subflow.nodes[1].subflow.output",
            at_subflow["diagnostics"][0]["path"],
        )
        self.assertEqual(["根🙂"], at_subflow["completion_sequence"])
        self.assertEqual({"根🙂": 2}, at_subflow["final_values"])

    def test_report_uses_one_fixed_fixture_sequence_and_is_repeatable(self):
        first = build_comparison()
        second = build_comparison()

        self.assertEqual(first, second)
        self.assertEqual(
            [f"fixtures/{filename}" for filename in FIXTURE_FILENAMES],
            [case["fixture"] for case in first["cases"]],
        )
        self.assertEqual(
            ["preflight_all", "validate_at_subflow"], first["strategies"]
        )
        invalid = first["cases"][1]
        self.assertEqual([], invalid["preflight_all"]["executed_nodes"])
        self.assertEqual(
            ["root"], invalid["validate_at_subflow"]["executed_nodes"]
        )
        self.assertIsNone(invalid["preflight_all"]["final_values"])
        self.assertEqual(
            {"root": 1}, invalid["validate_at_subflow"]["final_values"]
        )
        unicode_summary = first["cases"][3]["validate_at_subflow"]
        first_subflow = unicode_summary["subflows"]["子流程🧩"]
        self.assertEqual(
            ["入口→一", "内层∑", "出口→一"],
            first_subflow["executed_nodes"],
        )
        self.assertEqual(
            ["入口→二", "出口→二"],
            first_subflow["subflows"]["内层∑"]["executed_nodes"],
        )
        json.dumps(first, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
