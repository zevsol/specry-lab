import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_03_backpressure_recompute import build_comparison, run_scenario


class Topic03BackpressureRecomputeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (
            SPIKE_ROOT / "fixtures" / "topic-03-backpressure-recompute.json"
        ).open(encoding="utf-8") as fixture_file:
            cls.fixture = json.load(fixture_file)

    def run_fixture(self, pending_capacity=None, recompute_count=None):
        return run_scenario(
            self.fixture["graph"],
            self.fixture["recompute_target"],
            self.fixture["recompute_count"]
            if recompute_count is None
            else recompute_count,
            self.fixture["pending_capacity"]
            if pending_capacity is None
            else pending_capacity,
        )

    def assert_layer_matches_expected(self, graph, observation, expected):
        self.assertEqual(expected["submission_counts"], observation["submission_counts"])
        self.assertEqual(
            expected["submission_sequence"],
            [event["node"] for event in observation["submissions"]],
        )
        self.assertEqual(expected["output_sequence"], observation["output_sequence"])
        self.assertEqual(expected["flushes"], observation["flushes"])
        self.assertEqual(
            expected["reused_dependencies"], observation["reused_dependencies"]
        )
        self.assertEqual(expected["final_values"], observation["final_values"])

        for edge in graph["edges"]:
            with self.subTest(dependency=edge["source"]):
                self.assertEqual(1, observation["submission_counts"][edge["source"]])

        nodes_by_name = {node["name"]: node for node in graph["nodes"]}
        container_names = {
            node["name"] for node in graph["nodes"] if "subflow" in node
        }
        self.assertEqual(container_names, set(observation["subflows"]))
        node_count = len(graph["nodes"])
        for name in container_names:
            node_count += self.assert_layer_matches_expected(
                nodes_by_name[name]["subflow"],
                observation["subflows"][name],
                expected["subflows"][name],
            )
        return node_count

    def assert_output_tree_equal(self, expected, actual):
        self.assertEqual(expected["outputs"], actual["outputs"])
        self.assertEqual(expected["output_sequence"], actual["output_sequence"])
        self.assertEqual(set(expected["subflows"]), set(actual["subflows"]))
        for name, expected_subflow in expected["subflows"].items():
            self.assert_output_tree_equal(expected_subflow, actual["subflows"][name])

    def assert_backpressure_bounded(self, observation, pending_capacity):
        self.assertLessEqual(observation["max_pending"], pending_capacity)
        for flush in observation["flushes"]:
            self.assertLessEqual(len(flush["nodes"]), pending_capacity)
        for subflow in observation["subflows"].values():
            self.assert_backpressure_bounded(subflow, pending_capacity)

    def test_recompute_reuses_dependencies_at_each_nested_layer(self):
        report = build_comparison()

        self.assertEqual(self.fixture["fixture"], report["fixture"])
        self.assertEqual(self.fixture["graph"], report["workload"])
        self.assertEqual(
            7,
            self.assert_layer_matches_expected(
                self.fixture["graph"], report, self.fixture["expected"]
            ),
        )
        self.assertEqual(
            [(1, "after"), (2, "after")],
            [
                (event["wave"], event["node"])
                for event in report["submissions"]
                if event["reason"] == "recompute"
            ],
        )
        self.assertEqual([], report["subflows"]["child"]["reused_dependencies"])

    def test_backpressure_is_bounded_and_output_tree_is_capacity_independent(self):
        baseline = build_comparison()

        self.assertEqual(1, baseline["max_pending"])
        self.assertEqual(2, baseline["subflows"]["child"]["max_pending"])
        for capacity in (1, 2, 3, 4, 8):
            with self.subTest(pending_capacity=capacity):
                observation = self.run_fixture(pending_capacity=capacity)
                self.assert_output_tree_equal(baseline, observation)
                self.assert_backpressure_bounded(observation, capacity)

    def test_replays_are_identical_and_do_not_mutate_the_workload(self):
        graph = copy.deepcopy(self.fixture["graph"])
        original = copy.deepcopy(graph)
        arguments = (
            graph,
            self.fixture["recompute_target"],
            self.fixture["recompute_count"],
            self.fixture["pending_capacity"],
        )

        first = run_scenario(*arguments)
        second = run_scenario(*arguments)

        self.assertEqual(first, second)
        self.assertEqual(original, graph)
        json.dumps(first, ensure_ascii=False)

    def test_zero_recomputes_only_runs_the_initial_outer_wave(self):
        observation = self.run_fixture(recompute_count=0)
        expected = self.fixture["expected"]

        self.assertEqual(
            expected["submission_sequence"][:3],
            [event["node"] for event in observation["submissions"]],
        )
        self.assertEqual(expected["output_sequence"][:3], observation["output_sequence"])
        self.assertEqual([], observation["reused_dependencies"])
        self.assertEqual(1, observation["submission_counts"]["after"])
        self.assertEqual(
            build_comparison()["subflows"]["child"],
            observation["subflows"]["child"],
        )

    def test_invalid_arguments_are_rejected(self):
        for capacity in (0, -1, 1.5, True):
            with self.subTest(pending_capacity=capacity):
                with self.assertRaisesRegex(ValueError, "pending_capacity"):
                    self.run_fixture(pending_capacity=capacity)

        for count in (-1, 1.5, True):
            with self.subTest(recompute_count=count):
                with self.assertRaisesRegex(ValueError, "recompute_count"):
                    self.run_fixture(recompute_count=count)

        with self.assertRaisesRegex(ValueError, "recompute_target"):
            run_scenario(self.fixture["graph"], "missing", 1, 2)
        with self.assertRaisesRegex(ValueError, "汇节点"):
            run_scenario(self.fixture["graph"], "root", 1, 2)


if __name__ == "__main__":
    unittest.main()
