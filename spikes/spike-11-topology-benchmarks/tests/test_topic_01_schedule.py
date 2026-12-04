import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import generate_random_linear_graph
from topic_01_schedule import POLICIES, build_comparison, schedule


class Topic01ScheduleTest(unittest.TestCase):
    def load_fixture(self):
        with (SPIKE_ROOT / "fixtures" / "topic-01-schedule.json").open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_same_workload_produces_expected_completion_sequences(self):
        fixture = self.load_fixture()
        report = build_comparison()
        expected_names = fixture["expected"]["completion_sequence"]

        self.assertEqual(fixture["fixture"], report["fixture"])
        self.assertEqual(fixture["seed"], report["workload"]["seed"])
        self.assertEqual(fixture["node_count"], report["workload"]["node_count"])
        self.assertEqual(fixture["node_cost"], report["workload"]["node_cost"])
        self.assertEqual(expected_names, [
            node["name"] for node in report["workload"]["nodes"]
        ])
        self.assertTrue(report["same_completion_sequence"])

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = report["schedules"][policy]
                self.assertEqual(expected_names, observation["completion_sequence"])
                self.assertEqual(
                    fixture["expected"]["critical_path_ranks"],
                    [step["critical_path_rank"] for step in observation["steps"]],
                )
                self.assertEqual(
                    [[name] for name in expected_names],
                    [step["ready_before"] for step in observation["steps"]],
                )

                completed_at = {
                    name: index
                    for index, name in enumerate(observation["completion_sequence"])
                }
                for edge in report["workload"]["edges"]:
                    self.assertLess(
                        completed_at[edge["source"]], completed_at[edge["target"]]
                    )

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_schedulers_share_workload_without_mutating_it(self):
        graph = generate_random_linear_graph(seed=20261203, node_count=6)
        original = copy.deepcopy(graph)

        fifo = schedule(graph, "fifo")
        critical_path = schedule(graph, "critical_path")

        self.assertEqual(original, graph)
        self.assertEqual(fifo["completion_sequence"], critical_path["completion_sequence"])

    def test_single_node_boundary_has_no_edge_and_unit_rank(self):
        graph = generate_random_linear_graph(seed=0, node_count=1)
        name = graph["nodes"][0]["name"]

        self.assertEqual([], graph["edges"])
        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = schedule(graph, policy)
                self.assertEqual([name], observation["completion_sequence"])
                self.assertEqual(
                    [
                        {
                            "completion_index": 0,
                            "completed": name,
                            "ready_before": [name],
                            "critical_path_rank": 1,
                        }
                    ],
                    observation["steps"],
                )

    def test_unknown_policy_is_rejected(self):
        graph = generate_random_linear_graph(seed=1, node_count=2)

        with self.assertRaisesRegex(ValueError, "policy"):
            schedule(graph, "unknown")


if __name__ == "__main__":
    unittest.main()
