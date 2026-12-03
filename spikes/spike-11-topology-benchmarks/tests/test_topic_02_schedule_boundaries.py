import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_schedule import POLICIES, build_boundary_graph, schedule


class Topic02ScheduleBoundaryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-02-schedule-boundaries.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_boundary_shapes_complete_in_dependency_order(self):
        for case in self.fixture["cases"]:
            graph = build_boundary_graph(case)
            expected = case["expected"]
            names = [node["name"] for node in graph["nodes"]]
            indegrees = {name: 0 for name in names}
            for edge in graph["edges"]:
                indegrees[edge["target"]] += 1

            self.assertEqual(expected["node_count"], len(names), case["name"])
            self.assertEqual(expected["edge_count"], len(graph["edges"]), case["name"])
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
                    observation = schedule(
                        graph, policy, self.fixture["node_cost"]
                    )
                    self.assertEqual(names, observation["completion_sequence"])
                    self.assertEqual(
                        expected["depth"],
                        max(
                            step["critical_path_rank"]
                            for step in observation["steps"]
                        ),
                    )
                    self.assertEqual(
                        {
                            "reason": "completed",
                            "max_steps": None,
                            "completed_count": expected["node_count"],
                            "remaining_count": 0,
                            "remaining": [],
                        },
                        observation["termination"],
                    )

                    completed_at = {
                        name: index
                        for index, name in enumerate(
                            observation["completion_sequence"]
                        )
                    }
                    for edge in graph["edges"]:
                        self.assertLess(
                            completed_at[edge["source"]],
                            completed_at[edge["target"]],
                        )

    def test_resource_limit_stops_at_exact_step_bound_without_mutation(self):
        for case in self.fixture["cases"]:
            graph = build_boundary_graph(case)
            original = copy.deepcopy(graph)
            limit = case["resource_limit"]
            node_count = case["expected"]["node_count"]

            for policy in POLICIES:
                with self.subTest(case=case["name"], policy=policy):
                    observation = schedule(
                        graph,
                        policy,
                        self.fixture["node_cost"],
                        max_steps=limit,
                    )
                    self.assertEqual(limit, len(observation["steps"]))
                    self.assertLessEqual(len(observation["steps"]), limit)
                    self.assertEqual(
                        {
                            "reason": "resource_limit",
                            "max_steps": limit,
                            "completed_count": limit,
                            "remaining_count": node_count - limit,
                            "remaining": [
                                node["name"] for node in graph["nodes"][limit:]
                            ],
                        },
                        observation["termination"],
                    )
                    self.assertEqual(
                        observation,
                        schedule(
                            graph,
                            policy,
                            self.fixture["node_cost"],
                            max_steps=limit,
                        ),
                    )
                    self.assertEqual(original, graph)

    def test_zero_limit_does_no_work_and_exact_limit_completes(self):
        case = self.fixture["cases"][-1]
        graph = build_boundary_graph(case)
        names = [node["name"] for node in graph["nodes"]]

        for policy in POLICIES:
            with self.subTest(policy=policy, limit=0):
                observation = schedule(graph, policy, max_steps=0)
                self.assertEqual([], observation["steps"])
                self.assertEqual(
                    {
                        "reason": "resource_limit",
                        "max_steps": 0,
                        "completed_count": 0,
                        "remaining_count": len(names),
                        "remaining": names,
                    },
                    observation["termination"],
                )

            with self.subTest(policy=policy, limit=len(names)):
                observation = schedule(graph, policy, max_steps=len(names))
                self.assertEqual(names, observation["completion_sequence"])
                self.assertEqual("completed", observation["termination"]["reason"])
                self.assertEqual(0, observation["termination"]["remaining_count"])

    def test_cycles_are_rejected_before_any_step_even_with_zero_limit(self):
        graph = self.fixture["cycle"]
        for policy in POLICIES:
            for limit in (None, 0, 1):
                with self.subTest(policy=policy, max_steps=limit):
                    with self.assertRaises(ValueError) as raised:
                        schedule(graph, policy, max_steps=limit)
                    self.assertEqual(
                        self.fixture["expected_cycle_error"], str(raised.exception)
                    )

    def test_invalid_resource_limits_are_rejected(self):
        graph = build_boundary_graph(self.fixture["cases"][0])
        for limit in (-1, 1.5, True):
            with self.subTest(limit=limit):
                with self.assertRaisesRegex(ValueError, "max_steps"):
                    schedule(graph, "fifo", max_steps=limit)


if __name__ == "__main__":
    unittest.main()
