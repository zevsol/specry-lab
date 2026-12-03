import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_fairness import (
    build_classed_graph,
    build_comparison,
    measure_fairness,
)
from topic_01_schedule import POLICIES, schedule


class Topic01FairnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-01-fairness.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_fixed_seed_replays_exact_sequences_and_metrics(self):
        report = build_comparison()

        self.assertEqual(self.fixture["fixture"], report["fixture"])
        self.assertEqual(self.fixture["seed"], report["seed"])
        self.assertEqual(self.fixture["node_cost"], report["node_cost"])
        self.assertEqual(self.fixture["class_specs"], report["class_specs"])
        self.assertEqual(
            self.fixture["expected"]["chain_order"], report["chain_order"]
        )
        self.assertEqual(24, len(report["workload"]["nodes"]))
        self.assertEqual(18, len(report["workload"]["edges"]))

        for policy in POLICIES:
            with self.subTest(policy=policy):
                expected = self.fixture["expected"]["policies"][policy]
                actual = report["policies"][policy]
                self.assertEqual(
                    expected["completion_sequence"],
                    actual["completion_sequence"],
                )
                self.assertEqual(expected["metrics"], actual["metrics"])

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_node_observations_reconstruct_all_metrics(self):
        report = build_comparison()
        class_order = [
            spec["task_class"] for spec in self.fixture["class_specs"]
        ]

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = report["policies"][policy]
                nodes = observation["node_observations"]
                self.assertEqual(
                    observation["completion_sequence"],
                    [node["node"] for node in nodes],
                )
                for node in nodes:
                    self.assertEqual(
                        node["completion_index"] - node["ready_step"],
                        node["wait_steps"],
                    )
                    self.assertGreaterEqual(node["wait_steps"], 0)

                means = []
                for task_class in class_order:
                    class_nodes = [
                        node for node in nodes
                        if node["task_class"] == task_class
                    ]
                    actual = observation["metrics"]["by_class"][task_class]
                    mean_wait = sum(
                        node["wait_steps"] for node in class_nodes
                    ) / len(class_nodes)
                    means.append(mean_wait)
                    self.assertEqual(len(class_nodes), actual["node_count"])
                    self.assertEqual(
                        sum(node["completion_index"] for node in class_nodes)
                        / len(class_nodes),
                        actual["mean_completion_index"],
                    )
                    self.assertEqual(mean_wait, actual["mean_wait_steps"])
                    self.assertEqual(
                        max(node["wait_steps"] for node in class_nodes),
                        actual["max_wait_steps"],
                    )

                slowdowns = [mean + 1 for mean in means]
                self.assertEqual(
                    sum(slowdowns) ** 2
                    / (len(slowdowns) * sum(value ** 2 for value in slowdowns)),
                    observation["metrics"]["jain_mean_slowdown"],
                )
                self.assertEqual(
                    max(means) - min(means),
                    observation["metrics"]["mean_wait_range_steps"],
                )

    def test_seeded_graph_and_measurement_are_repeatable_without_mutation(self):
        specs = self.fixture["class_specs"]
        seed = self.fixture["seed"]
        first = build_classed_graph(seed, specs)
        second = build_classed_graph(seed, specs)
        original = copy.deepcopy(first)

        self.assertEqual(first, second)
        self.assertEqual(seed, first["seed"])
        for policy in POLICIES:
            with self.subTest(policy=policy):
                scheduled = schedule(first, policy, self.fixture["node_cost"])
                class_order = [spec["task_class"] for spec in specs]
                first_measurement = measure_fairness(
                    first, scheduled, class_order
                )
                second_measurement = measure_fairness(
                    first, schedule(second, policy, self.fixture["node_cost"]),
                    class_order,
                )
                self.assertEqual(first_measurement, second_measurement)
                self.assertEqual(original, first)

    def test_single_node_class_has_zero_wait_and_unit_jain_index(self):
        specs = [{"task_class": "only", "chain_length": 1, "chain_count": 1}]
        graph = build_classed_graph(0, specs)

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = measure_fairness(
                    graph, schedule(graph, policy), ["only"]
                )
                self.assertEqual(["only_00_00"], observation["completion_sequence"])
                self.assertEqual(
                    [{
                        "node": "only_00_00",
                        "task_class": "only",
                        "completion_index": 0,
                        "ready_step": 0,
                        "wait_steps": 0,
                    }],
                    observation["node_observations"],
                )
                self.assertEqual(
                    {
                        "by_class": {
                            "only": {
                                "node_count": 1,
                                "mean_completion_index": 0.0,
                                "mean_wait_steps": 0.0,
                                "max_wait_steps": 0,
                            }
                        },
                        "jain_mean_slowdown": 1.0,
                        "mean_wait_range_steps": 0.0,
                    },
                    observation["metrics"],
                )


if __name__ == "__main__":
    unittest.main()
