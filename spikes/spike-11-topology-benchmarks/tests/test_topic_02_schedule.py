import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import generate_random_fan_out_fan_in_graph
from topic_01_schedule import POLICIES, schedule
from topic_02_schedule import build_comparison


class Topic02ScheduleTest(unittest.TestCase):
    def load_fixture(self):
        with (SPIKE_ROOT / "fixtures" / "topic-02-schedule.json").open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_same_workload_produces_expected_completion_sequences(self):
        fixture = self.load_fixture()
        report = build_comparison()
        expected = fixture["expected"]
        workload = report["workload"]

        self.assertEqual(fixture["fixture"], report["fixture"])
        self.assertEqual(fixture["seed"], workload["seed"])
        self.assertEqual(fixture["branch_count"], workload["branch_count"])
        self.assertEqual(fixture["node_cost"], workload["node_cost"])
        self.assertEqual(fixture["branch_count"] + 2, workload["node_count"])
        self.assertEqual(fixture["branch_count"] * 2, workload["edge_count"])
        self.assertTrue(report["same_completion_sequence"])

        root_targets = [
            edge["target"]
            for edge in workload["edges"]
            if edge["source"] == "root"
        ]
        self.assertEqual(root_targets, expected["completion_sequence"][1:-1])

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = report["schedules"][policy]
                self.assertEqual(
                    expected["completion_sequence"],
                    observation["completion_sequence"],
                )
                self.assertEqual(
                    expected["critical_path_ranks"],
                    [step["critical_path_rank"] for step in observation["steps"]],
                )
                self.assertEqual(
                    expected["ready_before"],
                    [step["ready_before"] for step in observation["steps"]],
                )
                self.assertEqual("completed", observation["termination"]["reason"])
                self.assertEqual(0, observation["termination"]["remaining_count"])

                completed_at = {
                    name: index
                    for index, name in enumerate(observation["completion_sequence"])
                }
                for edge in workload["edges"]:
                    self.assertLess(
                        completed_at[edge["source"]], completed_at[edge["target"]]
                    )

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_schedulers_share_workload_without_mutating_it(self):
        graph = generate_random_fan_out_fan_in_graph(
            seed=20261203, branch_count=4
        )
        original = copy.deepcopy(graph)

        fifo = schedule(graph, "fifo")
        critical_path = schedule(graph, "critical_path")

        self.assertEqual(original, graph)
        self.assertEqual(fifo["completion_sequence"], critical_path["completion_sequence"])

    def test_single_branch_boundary_removes_ready_choice(self):
        graph = generate_random_fan_out_fan_in_graph(seed=0, branch_count=1)
        expected = ["root", "branch_000", "join"]

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = schedule(graph, policy)
                self.assertEqual(expected, observation["completion_sequence"])
                self.assertEqual(
                    [[name] for name in expected],
                    [step["ready_before"] for step in observation["steps"]],
                )
                self.assertEqual(
                    [3, 2, 1],
                    [step["critical_path_rank"] for step in observation["steps"]],
                )


if __name__ == "__main__":
    unittest.main()
