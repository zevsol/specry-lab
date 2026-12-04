import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_fairness import measure_fairness
from topic_01_schedule import POLICIES
from topic_03_fairness import build_classed_graph, build_comparison
from topic_03_schedule import schedule_nested


class Topic03FairnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-03-fairness.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_fixed_seed_replays_exact_sequences_and_metrics(self):
        report = build_comparison()
        expected = self.fixture["expected"]

        self.assertEqual(self.fixture["fixture"], report["fixture"])
        self.assertEqual(self.fixture["seed"], report["seed"])
        self.assertEqual(self.fixture["node_cost"], report["node_cost"])
        self.assertEqual(self.fixture["class_specs"], report["class_specs"])
        self.assertEqual(expected["component_order"], report["component_order"])
        self.assertEqual(expected["branch_order"], report["branch_order"])
        self.assertEqual(
            expected["outer_node_count"], len(report["workload"]["nodes"])
        )
        self.assertEqual(
            expected["outer_edge_count"], len(report["workload"]["edges"])
        )

        outer_nodes = {
            node["name"]: node for node in report["workload"]["nodes"]
        }
        for component_id, counts in expected["subflow_counts"].items():
            subflow = outer_nodes[f"{component_id}_child"]["subflow"]
            self.assertEqual(counts["node_count"], len(subflow["nodes"]))
            self.assertEqual(counts["edge_count"], len(subflow["edges"]))

        for policy in POLICIES:
            with self.subTest(policy=policy):
                expected_policy = expected["policies"][policy]
                actual = report["policies"][policy]
                self.assertEqual(
                    expected_policy["completion_sequence"],
                    actual["completion_sequence"],
                )
                self.assertEqual(expected_policy["metrics"], actual["metrics"])
                self.assertEqual(
                    expected_policy["subflow_completion_sequences"],
                    {
                        name: subflow["completion_sequence"]
                        for name, subflow in actual["subflows"].items()
                    },
                )
                for subflow in actual["subflows"].values():
                    self.assertEqual("completed", subflow["termination"]["reason"])
                    self.assertEqual(0, subflow["termination"]["remaining_count"])

                completed_at = {
                    name: index
                    for index, name in enumerate(actual["completion_sequence"])
                }
                self.assertEqual(expected["outer_node_count"], len(completed_at))
                for edge in report["workload"]["edges"]:
                    self.assertLess(
                        completed_at[edge["source"]], completed_at[edge["target"]]
                    )

                for child_name, subflow_observation in actual["subflows"].items():
                    subflow = outer_nodes[child_name]["subflow"]
                    inner_completed_at = {
                        name: index
                        for index, name in enumerate(
                            subflow_observation["completion_sequence"]
                        )
                    }
                    for edge in subflow["edges"]:
                        self.assertLess(
                            inner_completed_at[edge["source"]],
                            inner_completed_at[edge["target"]],
                        )

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_outer_node_observations_reconstruct_all_metrics(self):
        report = build_comparison()
        class_order = [
            spec["task_class"] for spec in self.fixture["class_specs"]
        ]
        predecessors = {
            node["name"]: [] for node in report["workload"]["nodes"]
        }
        for edge in report["workload"]["edges"]:
            predecessors[edge["target"]].append(edge["source"])

        for policy in POLICIES:
            with self.subTest(policy=policy):
                observation = report["policies"][policy]
                nodes = observation["node_observations"]
                completion_indices = {
                    name: index
                    for index, name in enumerate(observation["completion_sequence"])
                }
                self.assertEqual(
                    observation["completion_sequence"],
                    [node["node"] for node in nodes],
                )
                for node in nodes:
                    expected_ready = max(
                        (
                            completion_indices[predecessor] + 1
                            for predecessor in predecessors[node["node"]]
                        ),
                        default=0,
                    )
                    self.assertEqual(expected_ready, node["ready_step"])
                    self.assertEqual(
                        node["completion_index"] - node["ready_step"],
                        node["wait_steps"],
                    )
                    self.assertGreaterEqual(node["wait_steps"], 0)

                mean_waits = []
                for task_class in class_order:
                    class_nodes = [
                        node for node in nodes
                        if node["task_class"] == task_class
                    ]
                    actual = observation["metrics"]["by_class"][task_class]
                    mean_wait = sum(
                        node["wait_steps"] for node in class_nodes
                    ) / len(class_nodes)
                    mean_waits.append(mean_wait)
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

                slowdowns = [mean + 1 for mean in mean_waits]
                self.assertEqual(
                    sum(slowdowns) ** 2
                    / (len(slowdowns) * sum(value ** 2 for value in slowdowns)),
                    observation["metrics"]["jain_mean_slowdown"],
                )
                self.assertEqual(
                    max(mean_waits) - min(mean_waits),
                    observation["metrics"]["mean_wait_range_steps"],
                )

    def test_seeded_graph_and_measurement_are_repeatable_without_mutation(self):
        specs = self.fixture["class_specs"]
        seed = self.fixture["seed"]
        first = build_classed_graph(seed, specs)
        second = build_classed_graph(seed, specs)
        original = copy.deepcopy(first)
        class_order = [spec["task_class"] for spec in specs]

        self.assertEqual(first, second)
        self.assertEqual(seed, first["seed"])
        for policy in POLICIES:
            with self.subTest(policy=policy):
                first_schedule = schedule_nested(
                    first, policy, self.fixture["node_cost"]
                )
                second_schedule = schedule_nested(
                    second, policy, self.fixture["node_cost"]
                )
                self.assertEqual(first_schedule, second_schedule)
                self.assertEqual(
                    measure_fairness(first, first_schedule, class_order),
                    measure_fairness(second, second_schedule, class_order),
                )
                self.assertEqual(original, first)
                self.assertEqual(original, second)

    def test_single_component_boundary_has_zero_outer_wait(self):
        specs = [
            {
                "task_class": "only",
                "outer_tail": 0,
                "branch_count": 1,
                "branch_depth": 1,
            }
        ]
        graph = build_classed_graph(0, specs)
        expected_outer = ["only_00_root", "only_00_child"]
        expected_inner = ["entry", "branch_00_00", "join"]

        self.assertEqual(["only_00"], graph["component_order"])
        self.assertEqual({"only_00": [0]}, graph["branch_order"])
        for policy in POLICIES:
            with self.subTest(policy=policy):
                scheduled = schedule_nested(graph, policy)
                observation = measure_fairness(graph, scheduled, ["only"])
                self.assertEqual(expected_outer, observation["completion_sequence"])
                self.assertEqual(
                    expected_inner,
                    scheduled["subflows"]["only_00_child"]["completion_sequence"],
                )
                self.assertEqual(
                    [0, 0],
                    [node["wait_steps"] for node in observation["node_observations"]],
                )
                self.assertEqual(
                    {
                        "by_class": {
                            "only": {
                                "node_count": 2,
                                "mean_completion_index": 0.5,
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
