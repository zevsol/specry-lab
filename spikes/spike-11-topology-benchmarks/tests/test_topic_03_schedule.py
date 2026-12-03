import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_schedule import POLICIES
from topic_03_schedule import build_comparison, schedule_nested
from 嵌套_subflow import generate_random_nested_subflow_graph


class Topic03ScheduleTest(unittest.TestCase):
    def load_fixture(self):
        with (SPIKE_ROOT / "fixtures" / "topic-03-schedule.json").open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_same_workload_produces_expected_sequences_at_each_layer(self):
        fixture = self.load_fixture()
        report = build_comparison()
        expected = fixture["expected"]
        workload = report["workload"]
        child = next(node for node in workload["nodes"] if node["name"] == "child")
        subflow = child["subflow"]

        self.assertEqual(fixture["fixture"], report["fixture"])
        self.assertEqual(fixture["seed"], workload["seed"])
        self.assertEqual(fixture["branch_count"], workload["branch_count"])
        self.assertEqual(fixture["node_cost"], workload["node_cost"])
        self.assertEqual(3, len(workload["nodes"]))
        self.assertEqual(2, len(workload["edges"]))
        self.assertEqual(fixture["branch_count"] + 2, len(subflow["nodes"]))
        self.assertEqual(fixture["branch_count"] * 2, len(subflow["edges"]))
        self.assertTrue(report["same_completion_sequence"])

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = report["schedules"][policy]
                inner_observation = observation["subflows"]["child"]
                self.assertEqual(["child"], list(observation["subflows"]))
                self.assertEqual({}, inner_observation["subflows"])

                for expected_level, actual_level in (
                    (expected, observation),
                    (expected["subflows"]["child"], inner_observation),
                ):
                    self.assertEqual(
                        expected_level["completion_sequence"],
                        actual_level["completion_sequence"],
                    )
                    self.assertEqual(
                        expected_level["critical_path_ranks"],
                        [step["critical_path_rank"] for step in actual_level["steps"]],
                    )
                    self.assertEqual(
                        expected_level["ready_before"],
                        [step["ready_before"] for step in actual_level["steps"]],
                    )
                    self.assertEqual("completed", actual_level["termination"]["reason"])
                    self.assertEqual(0, actual_level["termination"]["remaining_count"])

                for level_graph, level_observation in (
                    (workload, observation),
                    (subflow, inner_observation),
                ):
                    completed_at = {
                        name: index
                        for index, name in enumerate(
                            level_observation["completion_sequence"]
                        )
                    }
                    for edge in level_graph["edges"]:
                        self.assertLess(
                            completed_at[edge["source"]],
                            completed_at[edge["target"]],
                        )

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_schedulers_share_nested_workload_without_mutating_it(self):
        graph = generate_random_nested_subflow_graph(
            seed=20261203, branch_count=4
        )
        original = copy.deepcopy(graph)

        fifo = schedule_nested(graph, "fifo")
        critical_path = schedule_nested(graph, "critical_path")

        self.assertEqual(original, graph)
        self.assertEqual(fifo, critical_path)

    def test_single_branch_boundary_removes_ready_choice_at_each_layer(self):
        graph = generate_random_nested_subflow_graph(seed=0, branch_count=1)
        expected_outer = ["root", "child", "after"]
        expected_inner = ["entry", "branch_000", "join"]

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = schedule_nested(graph, policy)
                inner_observation = observation["subflows"]["child"]

                for expected, actual in (
                    (expected_outer, observation),
                    (expected_inner, inner_observation),
                ):
                    self.assertEqual(expected, actual["completion_sequence"])
                    self.assertEqual(
                        [[name] for name in expected],
                        [step["ready_before"] for step in actual["steps"]],
                    )
                    self.assertEqual(
                        [3, 2, 1],
                        [step["critical_path_rank"] for step in actual["steps"]],
                    )


if __name__ == "__main__":
    unittest.main()
