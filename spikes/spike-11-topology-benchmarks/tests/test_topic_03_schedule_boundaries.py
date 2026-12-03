import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_schedule import POLICIES
from topic_03_schedule import build_nested_boundary_graph, schedule_nested


class Topic03ScheduleBoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-03-schedule-boundaries.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_nested_boundary_shapes_complete_in_dependency_order(self):
        for case in self.fixture["cases"]:
            graph = build_nested_boundary_graph(case)
            subflow = graph["nodes"][1]["subflow"]
            expected = case["expected"]
            names = [node["name"] for node in subflow["nodes"]]
            indegrees = {name: 0 for name in names}
            for edge in subflow["edges"]:
                indegrees[edge["target"]] += 1

            self.assertEqual(expected["node_count"], len(names), case["name"])
            self.assertEqual(expected["edge_count"], len(subflow["edges"]), case["name"])
            self.assertEqual(
                expected["initial_ready_count"],
                sum(count == 0 for count in indegrees.values()),
                case["name"],
            )
            self.assertEqual(
                expected["max_indegree"], max(indegrees.values()), case["name"]
            )

            for policy in POLICIES:
                with self.subTest(case=case["name"], policy=policy):
                    observation = schedule_nested(
                        graph, policy, self.fixture["node_cost"]
                    )
                    inner_observation = observation["subflows"]["child"]
                    self.assertEqual(
                        ["root", "child", "after"],
                        observation["completion_sequence"],
                    )
                    self.assertEqual([3, 2, 1], [
                        step["critical_path_rank"] for step in observation["steps"]
                    ])
                    self.assertEqual(names, inner_observation["completion_sequence"])
                    self.assertEqual(
                        expected["depth"],
                        max(
                            step["critical_path_rank"]
                            for step in inner_observation["steps"]
                        ),
                    )
                    self.assertEqual({}, inner_observation["subflows"])

                    for level_observation, node_count in (
                        (observation, 3),
                        (inner_observation, expected["node_count"]),
                    ):
                        self.assertEqual(
                            {
                                "reason": "completed",
                                "max_steps": None,
                                "completed_count": node_count,
                                "remaining_count": 0,
                                "remaining": [],
                            },
                            level_observation["termination"],
                        )

                    for level_graph, level_observation in (
                        (graph, observation),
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

    def test_resource_limit_bounds_each_reached_layer_without_mutation(self):
        for case in self.fixture["cases"]:
            graph = build_nested_boundary_graph(case)
            subflow = graph["nodes"][1]["subflow"]
            original = copy.deepcopy(graph)
            limit = case["resource_limit"]
            names = [node["name"] for node in subflow["nodes"]]

            for policy in POLICIES:
                with self.subTest(case=case["name"], policy=policy):
                    observation = schedule_nested(
                        graph,
                        policy,
                        self.fixture["node_cost"],
                        max_steps=limit,
                    )
                    inner_observation = observation["subflows"]["child"]
                    self.assertEqual(3, len(observation["steps"]))
                    self.assertEqual(
                        "completed", observation["termination"]["reason"]
                    )
                    self.assertEqual(limit, len(inner_observation["steps"]))
                    self.assertEqual(
                        {
                            "reason": "resource_limit",
                            "max_steps": limit,
                            "completed_count": limit,
                            "remaining_count": len(names) - limit,
                            "remaining": names[limit:],
                        },
                        inner_observation["termination"],
                    )
                    self.assertLessEqual(len(inner_observation["steps"]), limit)
                    self.assertEqual(
                        observation,
                        schedule_nested(
                            graph,
                            policy,
                            self.fixture["node_cost"],
                            max_steps=limit,
                        ),
                    )
                    self.assertEqual(original, graph)

    def test_zero_limit_does_no_work_and_layer_exact_limit_completes(self):
        case = self.fixture["cases"][-1]
        graph = build_nested_boundary_graph(case)
        subflow = graph["nodes"][1]["subflow"]
        outer_names = [node["name"] for node in graph["nodes"]]
        inner_names = [node["name"] for node in subflow["nodes"]]

        for policy in POLICIES:
            with self.subTest(policy=policy, limit=0):
                observation = schedule_nested(graph, policy, max_steps=0)
                self.assertEqual([], observation["steps"])
                self.assertEqual({}, observation["subflows"])
                self.assertEqual(
                    {
                        "reason": "resource_limit",
                        "max_steps": 0,
                        "completed_count": 0,
                        "remaining_count": len(outer_names),
                        "remaining": outer_names,
                    },
                    observation["termination"],
                )

            with self.subTest(policy=policy, limit=len(inner_names)):
                observation = schedule_nested(
                    graph, policy, max_steps=len(inner_names)
                )
                inner_observation = observation["subflows"]["child"]
                self.assertEqual(outer_names, observation["completion_sequence"])
                self.assertEqual(inner_names, inner_observation["completion_sequence"])
                self.assertEqual("completed", observation["termination"]["reason"])
                self.assertEqual(
                    "completed", inner_observation["termination"]["reason"]
                )
                self.assertEqual(0, inner_observation["termination"]["remaining_count"])

    def test_nested_cycles_are_rejected_even_with_zero_limit(self):
        graph = self.fixture["cycle"]
        for policy in POLICIES:
            for limit in (None, 0, 1):
                with self.subTest(policy=policy, max_steps=limit):
                    with self.assertRaises(ValueError) as raised:
                        schedule_nested(graph, policy, max_steps=limit)
                    self.assertEqual(
                        self.fixture["expected_cycle_error"], str(raised.exception)
                    )

    def test_invalid_resource_limits_are_rejected(self):
        graph = build_nested_boundary_graph(self.fixture["cases"][0])
        for limit in (-1, 1.5, True):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "max_steps"):
                    schedule_nested(graph, "fifo", max_steps=limit)


if __name__ == "__main__":
    unittest.main()
