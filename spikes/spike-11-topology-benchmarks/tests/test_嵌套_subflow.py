import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 嵌套_subflow import generate_random_nested_subflow_graph, run_nested_subflow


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

    def assert_generated_graph_invariants(self, graph, result, branch_count):
        outer_nodes = graph["nodes"]
        outer_edges = graph["edges"]
        outer_names = [node["name"] for node in outer_nodes]
        branch_names = {f"branch_{index:03d}" for index in range(branch_count)}

        self.assertEqual(3, len(outer_nodes))
        self.assertEqual(len(outer_names), len(set(outer_names)))
        self.assertEqual({"root", "child", "after"}, set(outer_names))

        nodes_by_name = {node["name"]: node for node in outer_nodes}
        root_value = nodes_by_name["root"]["value"]
        self.assertIs(type(root_value), int)
        self.assertNotIn("value", nodes_by_name["child"])
        self.assertNotIn("value", nodes_by_name["after"])

        subflow = nodes_by_name["child"]["subflow"]
        self.assertEqual("entry", subflow["entry"])
        self.assertEqual("join", subflow["output"])
        inner_nodes = subflow["nodes"]
        inner_edges = subflow["edges"]
        inner_names = [node["name"] for node in inner_nodes]
        expected_inner_names = {"entry", "join"} | branch_names
        self.assertEqual(branch_count + 2, len(inner_nodes))
        self.assertEqual(len(inner_names), len(set(inner_names)))
        self.assertEqual(expected_inner_names, set(inner_names))
        for node in inner_nodes:
            self.assertNotIn("value", node)
            self.assertNotIn("subflow", node)

        outer_edge_pairs = [
            (edge["source"], edge["target"]) for edge in outer_edges
        ]
        self.assertEqual(2, len(outer_edge_pairs))
        self.assertEqual(len(outer_edge_pairs), len(set(outer_edge_pairs)))
        self.assertEqual(
            {("root", "child"), ("child", "after")}, set(outer_edge_pairs)
        )

        inner_edge_pairs = [
            (edge["source"], edge["target"]) for edge in inner_edges
        ]
        expected_inner_edges = {
            ("entry", name) for name in branch_names
        } | {(name, "join") for name in branch_names}
        self.assertEqual(branch_count * 2, len(inner_edge_pairs))
        self.assertEqual(len(inner_edge_pairs), len(set(inner_edge_pairs)))
        self.assertEqual(expected_inner_edges, set(inner_edge_pairs))

        sequence = result["completion_sequence"]
        trajectory = result["trajectory"]
        self.assertEqual(["root", "child", "after"], sequence)
        self.assertEqual(sequence, [step["name"] for step in trajectory])
        self.assertEqual([0, 1, 2], [step["index"] for step in trajectory])

        outer_steps = {step["name"]: step for step in trajectory}
        self.assertEqual({}, outer_steps["root"]["inputs"])
        self.assertEqual(root_value, outer_steps["root"]["output"])
        self.assertEqual({"root": root_value}, outer_steps["child"]["inputs"])
        nested_result = outer_steps["child"]["subflow"]
        expected_join_value = root_value * branch_count
        self.assertEqual(expected_join_value, outer_steps["child"]["output"])
        self.assertEqual(
            {"child": expected_join_value}, outer_steps["after"]["inputs"]
        )
        self.assertEqual(expected_join_value, outer_steps["after"]["output"])
        self.assertEqual(
            {
                "root": root_value,
                "child": expected_join_value,
                "after": expected_join_value,
            },
            result["final_values"],
        )

        inner_sequence = nested_result["completion_sequence"]
        inner_trajectory = nested_result["trajectory"]
        self.assertEqual(branch_count + 2, len(inner_sequence))
        self.assertEqual(len(inner_sequence), len(set(inner_sequence)))
        self.assertEqual(expected_inner_names, set(inner_sequence))
        self.assertEqual(inner_sequence, [step["name"] for step in inner_trajectory])
        self.assertEqual(
            list(range(branch_count + 2)),
            [step["index"] for step in inner_trajectory],
        )
        expected_branch_order = [
            target for source, target in inner_edge_pairs if source == "entry"
        ]
        self.assertEqual(
            ["entry", *expected_branch_order, "join"], inner_sequence
        )

        for edge_pairs, completion_sequence in [
            (outer_edge_pairs, sequence),
            (inner_edge_pairs, inner_sequence),
        ]:
            completed_at = {
                name: index for index, name in enumerate(completion_sequence)
            }
            for source, target in edge_pairs:
                self.assertLess(completed_at[source], completed_at[target])

        expected_inner_values = {name: root_value for name in expected_inner_names}
        expected_inner_values["join"] = expected_join_value
        self.assertEqual(expected_inner_values, nested_result["final_values"])
        self.assertEqual(
            nested_result["final_values"]["join"], outer_steps["child"]["output"]
        )

        for step in inner_trajectory:
            name = step["name"]
            if name == "entry":
                expected_inputs = {}
                expected_output = root_value
            elif name == "join":
                expected_inputs = {branch: root_value for branch in branch_names}
                expected_output = expected_join_value
            else:
                expected_inputs = {"entry": root_value}
                expected_output = root_value
            self.assertEqual(expected_inputs, step["inputs"])
            self.assertEqual(expected_output, step["output"])
            self.assertEqual(nested_result["final_values"][name], step["output"])
            self.assertNotIn("subflow", step)

    def test_same_seed_repeats_node_edge_and_result_order(self):
        first_graph = generate_random_nested_subflow_graph(
            seed=20261203, branch_count=12
        )
        second_graph = generate_random_nested_subflow_graph(
            seed=20261203, branch_count=12
        )

        self.assertEqual(first_graph["nodes"], second_graph["nodes"])
        self.assertEqual(first_graph["edges"], second_graph["edges"])
        first_subflow = next(
            node["subflow"]
            for node in first_graph["nodes"]
            if node["name"] == "child"
        )
        second_subflow = next(
            node["subflow"]
            for node in second_graph["nodes"]
            if node["name"] == "child"
        )
        self.assertEqual(first_subflow["nodes"], second_subflow["nodes"])
        self.assertEqual(first_subflow["edges"], second_subflow["edges"])

        first_result = run_nested_subflow(first_graph)
        second_result = run_nested_subflow(second_graph)

        self.assertEqual(first_result, second_result)
        self.assert_generated_graph_invariants(first_graph, first_result, 12)

    def test_generated_graph_invariants_hold_for_seeds_and_single_branch(self):
        for seed, branch_count in [(0, 1), (1, 2), (42, 8), (2**32, 12)]:
            with self.subTest(seed=seed, branch_count=branch_count):
                graph = generate_random_nested_subflow_graph(seed, branch_count)
                result = run_nested_subflow(graph)
                self.assert_generated_graph_invariants(graph, result, branch_count)

    def test_random_graph_requires_at_least_one_branch(self):
        for branch_count in [0, -1]:
            with self.subTest(branch_count=branch_count):
                with self.assertRaisesRegex(ValueError, "branch_count"):
                    generate_random_nested_subflow_graph(
                        seed=7, branch_count=branch_count
                    )


if __name__ == "__main__":
    unittest.main()
