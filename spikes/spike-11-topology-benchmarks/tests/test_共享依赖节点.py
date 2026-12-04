import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 共享依赖节点 import run_shared_dependency


class SharedDependencyTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "共享依赖节点-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_shared_dependency(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_shared_dependency(graph))

    def test_invalid_fixture_reports_precise_diagnostic(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "共享依赖节点-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_shared_dependency(graph)

        self.assertEqual(fixture["expected"], actual)
        diagnostic = actual["diagnostics"][0]
        self.assertEqual("SHARED_DEPENDENCY_MISSING_NODE", diagnostic["code"])
        self.assertEqual("edges[2].source", diagnostic["path"])
        self.assertEqual(actual["error"], diagnostic["message"])

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "共享依赖节点-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["edges"][1]["source"] = "z_missing"
        fixture["edges"][2]["target"] = "a_missing"
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        first = run_shared_dependency(graph)
        second = run_shared_dependency(graph)

        self.assertEqual(
            [
                {
                    "code": "SHARED_DEPENDENCY_MISSING_NODE",
                    "path": "edges[1].source",
                    "message": "edges[1].source 引用了未声明节点 z_missing；边的 source 和 target 必须引用 nodes 中已声明的节点",
                },
                {
                    "code": "SHARED_DEPENDENCY_MISSING_NODE",
                    "path": "edges[2].target",
                    "message": "edges[2].target 引用了未声明节点 a_missing；边的 source 和 target 必须引用 nodes 中已声明的节点",
                },
            ],
            first["diagnostics"],
        )
        self.assertEqual(first, second)
        self.assertEqual(first["diagnostics"][0]["message"], first["error"])
        self.assertNotIn("trajectory", first)


if __name__ == "__main__":
    unittest.main()
