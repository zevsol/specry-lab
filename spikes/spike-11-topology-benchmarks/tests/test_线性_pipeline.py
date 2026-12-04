import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import generate_random_linear_graph, run_pipeline


class LinearPipelineTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_pipeline(fixture["raw"], fixture["stages"]))

    def test_invalid_fixture_reports_precise_diagnostic(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        diagnostic = actual["diagnostics"][0]
        self.assertEqual("LINEAR_PIPELINE_MISSING_INPUT", diagnostic["code"])
        self.assertEqual("stages[1].inputs[0]", diagnostic["path"])
        self.assertEqual(actual["error"], diagnostic["message"])

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["stages"][1]["inputs"][0] = "z_missing"
        fixture["stages"][2]["inputs"][0] = "a_missing"

        first = run_pipeline(fixture["raw"], fixture["stages"])
        second = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(
            [
                {
                    "code": "LINEAR_PIPELINE_MISSING_INPUT",
                    "path": "stages[1].inputs[0]",
                    "message": "stages[1].inputs[0] 引用了未提供的键 z_missing；它不等于 raw，也不是任何前序阶段的输出",
                },
                {
                    "code": "LINEAR_PIPELINE_MISSING_INPUT",
                    "path": "stages[2].inputs[0]",
                    "message": "stages[2].inputs[0] 引用了未提供的键 a_missing；它不等于 raw，也不是任何前序阶段的输出",
                },
            ],
            first["diagnostics"],
        )
        self.assertEqual(first, second)
        self.assertEqual(first["diagnostics"][0]["message"], first["error"])

    def test_empty_raw_boundary_is_preserved_and_appended(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual("", actual["trajectory"][0]["inputs"]["raw"])
        self.assertEqual("A", actual["trajectory"][0]["outputs"]["a"])

    def test_unicode_boundary_is_preserved_exactly(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual("你好🙂", actual["trajectory"][0]["inputs"]["raw"])
        self.assertEqual("你好🙂→世界", actual["final_state"]["结果"])

    def assert_generated_graph_invariants(self, graph, result):
        nodes = graph["nodes"]
        edges = graph["edges"]
        names = [node["name"] for node in nodes]
        output_keys = [node["outputs"][0] for node in nodes]

        self.assertGreater(len(nodes), 0)
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(output_keys), len(set(output_keys)))
        self.assertEqual(len(nodes) - 1, len(edges))

        expected_edges = []
        for index, node in enumerate(nodes):
            self.assertEqual(1, len(node["outputs"]))
            expected_input = "raw" if index == 0 else output_keys[index - 1]
            self.assertEqual([expected_input], node["inputs"])
            if index:
                expected_edges.append(
                    {
                        "source": names[index - 1],
                        "target": names[index],
                        "key": output_keys[index - 1],
                    }
                )
        self.assertEqual(expected_edges, edges)

        self.assertTrue(result["ok"])
        self.assertEqual("", result["error"])
        self.assertEqual(names, result["connection_order"])
        self.assertEqual(len(nodes), len(result["trajectory"]))
        self.assertEqual(graph["raw"], result["final_state"]["raw"])
        self.assertEqual(len(nodes) + 1, len(result["final_state"]))

        expected_value = graph["raw"]
        for index, (node, trace) in enumerate(zip(nodes, result["trajectory"])):
            input_key = node["inputs"][0]
            output_key = node["outputs"][0]
            self.assertEqual(index, trace["index"])
            self.assertEqual(node["name"], trace["name"])
            self.assertEqual({input_key: expected_value}, trace["inputs"])
            expected_value += node["operation"]["suffix"]
            self.assertEqual({output_key: expected_value}, trace["outputs"])
            self.assertEqual(expected_value, result["final_state"][output_key])

    def test_same_seed_repeats_node_edge_and_result_order(self):
        first_graph = generate_random_linear_graph(seed=20261203, node_count=12)
        second_graph = generate_random_linear_graph(seed=20261203, node_count=12)

        self.assertEqual(first_graph["nodes"], second_graph["nodes"])
        self.assertEqual(first_graph["edges"], second_graph["edges"])

        first_result = run_pipeline(first_graph["raw"], first_graph["nodes"])
        second_result = run_pipeline(second_graph["raw"], second_graph["nodes"])

        self.assertEqual(first_result, second_result)
        self.assert_generated_graph_invariants(first_graph, first_result)

    def test_generated_graph_invariants_hold_for_seeds_and_single_node(self):
        for seed, node_count in [(0, 1), (1, 2), (42, 8), (2**32, 12)]:
            with self.subTest(seed=seed, node_count=node_count):
                graph = generate_random_linear_graph(seed, node_count)
                result = run_pipeline(graph["raw"], graph["nodes"])
                self.assert_generated_graph_invariants(graph, result)
                if node_count == 1:
                    self.assertEqual([], graph["edges"])

    def test_random_graph_requires_at_least_one_node(self):
        for node_count in [0, -1]:
            with self.subTest(node_count=node_count):
                with self.assertRaisesRegex(ValueError, "node_count"):
                    generate_random_linear_graph(seed=7, node_count=node_count)


if __name__ == "__main__":
    unittest.main()
