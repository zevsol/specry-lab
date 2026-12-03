import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import (
    generate_random_fan_out_fan_in_graph,
    run_fan_out_fan_in,
)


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

    def test_empty_graph_boundary_returns_empty_results(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_fan_out_fan_in(graph)

        self.assertEqual([], graph["nodes"])
        self.assertEqual([], graph["edges"])
        self.assertEqual(fixture["expected"], actual)
        self.assertEqual([], actual["completion_sequence"])
        self.assertEqual([], actual["trajectory"])
        self.assertEqual({}, actual["final_values"])
        self.assertEqual(actual, run_fan_out_fan_in(graph))

    def test_unicode_names_are_preserved_through_fan_out_and_fan_in(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_fan_out_fan_in(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(
            ["根🙂", "左→枝", "右→枝", "汇合∑"],
            actual["completion_sequence"],
        )
        self.assertEqual(
            {"左→枝": 2, "右→枝": 2},
            actual["trajectory"][3]["inputs"],
        )
        self.assertEqual(4, actual["final_values"]["汇合∑"])
        self.assertEqual(actual, run_fan_out_fan_in(graph))

    def assert_generated_graph_invariants(self, graph, result, branch_count):
        nodes = graph["nodes"]
        edges = graph["edges"]
        names = [node["name"] for node in nodes]
        branch_names = {f"branch_{index:03d}" for index in range(branch_count)}
        expected_names = {"root", "join"} | branch_names

        self.assertEqual(branch_count + 2, len(nodes))
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(expected_names, set(names))

        nodes_by_name = {node["name"]: node for node in nodes}
        self.assertIn("value", nodes_by_name["root"])
        root_value = nodes_by_name["root"]["value"]
        self.assertIs(type(root_value), int)
        for name in expected_names - {"root"}:
            self.assertNotIn("value", nodes_by_name[name])

        edge_pairs = [(edge["source"], edge["target"]) for edge in edges]
        expected_edge_pairs = {
            ("root", name) for name in branch_names
        } | {(name, "join") for name in branch_names}
        self.assertEqual(branch_count * 2, len(edges))
        self.assertEqual(len(edge_pairs), len(set(edge_pairs)))
        self.assertEqual(expected_edge_pairs, set(edge_pairs))

        sequence = result["completion_sequence"]
        trajectory = result["trajectory"]
        final_values = result["final_values"]
        self.assertEqual(len(nodes), len(sequence))
        self.assertEqual(len(sequence), len(set(sequence)))
        self.assertEqual(expected_names, set(sequence))
        self.assertEqual(sequence, [step["name"] for step in trajectory])
        self.assertEqual(list(range(len(nodes))), [step["index"] for step in trajectory])
        self.assertEqual("root", sequence[0])
        self.assertEqual("join", sequence[-1])
        self.assertEqual(
            [target for source, target in edge_pairs if source == "root"],
            sequence[1:-1],
        )

        completed_at = {name: index for index, name in enumerate(sequence)}
        for source, target in edge_pairs:
            self.assertLess(completed_at[source], completed_at[target])

        self.assertEqual(expected_names, set(final_values))
        self.assertEqual(root_value, final_values["root"])
        for name in branch_names:
            self.assertEqual(root_value, final_values[name])
        self.assertEqual(root_value * branch_count, final_values["join"])

        for step in trajectory:
            name = step["name"]
            if name == "root":
                expected_inputs = {}
            elif name == "join":
                expected_inputs = {branch: root_value for branch in branch_names}
            else:
                expected_inputs = {"root": root_value}
            self.assertEqual(expected_inputs, step["inputs"])
            expected_output = (
                root_value if name == "root" else sum(expected_inputs.values())
            )
            self.assertEqual(expected_output, step["output"])
            self.assertEqual(final_values[name], step["output"])

    def test_same_seed_repeats_node_edge_and_result_order(self):
        first_graph = generate_random_fan_out_fan_in_graph(
            seed=20261203, branch_count=12
        )
        second_graph = generate_random_fan_out_fan_in_graph(
            seed=20261203, branch_count=12
        )

        self.assertEqual(first_graph["nodes"], second_graph["nodes"])
        self.assertEqual(first_graph["edges"], second_graph["edges"])

        first_result = run_fan_out_fan_in(first_graph)
        second_result = run_fan_out_fan_in(second_graph)

        self.assertEqual(first_result, second_result)
        self.assert_generated_graph_invariants(first_graph, first_result, 12)

    def test_generated_graph_invariants_hold_for_seeds_and_single_branch(self):
        for seed, branch_count in [(0, 1), (1, 2), (42, 8), (2**32, 12)]:
            with self.subTest(seed=seed, branch_count=branch_count):
                graph = generate_random_fan_out_fan_in_graph(seed, branch_count)
                result = run_fan_out_fan_in(graph)
                self.assert_generated_graph_invariants(
                    graph, result, branch_count
                )

    def test_random_graph_requires_at_least_one_branch(self):
        for branch_count in [0, -1]:
            with self.subTest(branch_count=branch_count):
                with self.assertRaisesRegex(ValueError, "branch_count"):
                    generate_random_fan_out_fan_in_graph(
                        seed=7, branch_count=branch_count
                    )


if __name__ == "__main__":
    unittest.main()
