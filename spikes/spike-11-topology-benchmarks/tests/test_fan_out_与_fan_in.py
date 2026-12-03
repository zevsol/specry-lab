import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import run_fan_out_fan_in


class FanOutFanInTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_fan_out_fan_in(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_fan_out_fan_in(graph))

    def test_invalid_fixture_reports_precise_diagnostic(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_fan_out_fan_in(graph)

        self.assertEqual(fixture["expected"], actual)
        diagnostic = actual["diagnostics"][0]
        self.assertEqual("FAN_OUT_FAN_IN_MISSING_NODE", diagnostic["code"])
        self.assertEqual("edges[3].source", diagnostic["path"])
        self.assertEqual(actual["error"], diagnostic["message"])

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["edges"][1]["source"] = "z_missing"
        fixture["edges"][2]["target"] = "a_missing"
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        first = run_fan_out_fan_in(graph)
        second = run_fan_out_fan_in(graph)

        self.assertEqual(
            [
                {
                    "code": "FAN_OUT_FAN_IN_MISSING_NODE",
                    "path": "edges[1].source",
                    "message": "edges[1].source 引用了未声明节点 z_missing；边的 source 和 target 必须引用 nodes 中已声明的节点",
                },
                {
                    "code": "FAN_OUT_FAN_IN_MISSING_NODE",
                    "path": "edges[2].target",
                    "message": "edges[2].target 引用了未声明节点 a_missing；边的 source 和 target 必须引用 nodes 中已声明的节点",
                },
            ],
            first["diagnostics"],
        )
        self.assertEqual(first, second)
        self.assertEqual(first["diagnostics"][0]["message"], first["error"])


if __name__ == "__main__":
    unittest.main()
