import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import run_fan_out_fan_in
from fan_out_与_fan_in_comparison import (
    FIXTURE_FILENAMES,
    build_comparison,
    run_fan_out_fan_in_at_node,
)


class FanOutFanInComparisonTest(unittest.TestCase):
    def load_fixture(self, filename):
        with (SPIKE_ROOT / "fixtures" / filename).open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_successful_fixtures_have_identical_strategy_results(self):
        for filename in (
            "fan-out-与-fan-in-valid.json",
            "fan-out-与-fan-in-boundary-empty.json",
            "fan-out-与-fan-in-boundary-unicode.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load_fixture(filename)
                graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

                preflight = run_fan_out_fan_in(graph)
                at_node = run_fan_out_fan_in_at_node(graph)

                self.assertEqual(fixture["expected"], preflight)
                self.assertEqual(preflight, at_node)

    def test_invalid_fixture_distinguishes_partial_execution(self):
        fixture = self.load_fixture("fan-out-与-fan-in-invalid.json")
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        preflight = run_fan_out_fan_in(graph)
        at_node = run_fan_out_fan_in_at_node(graph)

        self.assertEqual(fixture["expected"], preflight)
        self.assertNotIn("trajectory", preflight)
        self.assertNotIn("final_values", preflight)
        self.assertFalse(at_node["ok"])
        self.assertEqual(preflight["diagnostics"], at_node["diagnostics"])
        self.assertEqual(
            ["root", "left", "right"], at_node["completion_sequence"]
        )
        self.assertEqual(
            {"root": 1, "left": 1, "right": 1}, at_node["final_values"]
        )
        self.assertNotIn("join", at_node["final_values"])

    def test_at_node_checks_missing_outgoing_target_after_source(self):
        graph = {
            "nodes": [{"name": "root", "value": 3}],
            "edges": [{"source": "root", "target": "missing"}],
        }

        result = run_fan_out_fan_in_at_node(graph)

        self.assertFalse(result["ok"])
        self.assertEqual(["root"], result["completion_sequence"])
        self.assertEqual({"root": 3}, result["final_values"])
        self.assertEqual("edges[0].target", result["diagnostics"][0]["path"])

    def test_at_node_checks_disconnected_invalid_edge_before_success(self):
        graph = {
            "nodes": [{"name": "root", "value": 3}],
            "edges": [{"source": "missing", "target": "also_missing"}],
        }

        result = run_fan_out_fan_in_at_node(graph)

        self.assertFalse(result["ok"])
        self.assertEqual(["root"], result["completion_sequence"])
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
        self.assertEqual(
            ["root", "left", "right"],
            invalid["validate_at_node"]["executed_nodes"],
        )
        self.assertIsNone(invalid["preflight_all"]["final_values"])
        self.assertEqual(
            {"root": 1, "left": 1, "right": 1},
            invalid["validate_at_node"]["final_values"],
        )
        json.dumps(first, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
