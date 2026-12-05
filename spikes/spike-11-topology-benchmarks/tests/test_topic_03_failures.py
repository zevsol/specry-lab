import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_03_failures import build_comparison, run_nested_failure_scenario


class Topic03FailureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-03-failures.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def assert_unique_final_states(self, graph, observation, expected):
        names = [node["name"] for node in graph["nodes"]]
        final_event_names = [event["node"] for event in observation["final_events"]]

        self.assertEqual(expected["final_states"], observation["final_states"])
        self.assertEqual(set(names), set(observation["final_states"]))
        self.assertEqual(set(names), set(final_event_names))
        self.assertEqual(len(names), len(final_event_names))
        for name in names:
            with self.subTest(node=name):
                self.assertEqual(1, final_event_names.count(name))
                self.assertIn(
                    observation["final_states"][name],
                    {"succeeded", "failed", "cancelled", "skipped"},
                )

        nodes_by_name = {node["name"]: node for node in graph["nodes"]}
        container_names = {
            node["name"] for node in graph["nodes"] if "subflow" in node
        }
        self.assertEqual(container_names, set(observation["subflows"]))

        node_count = len(names)
        for name, subflow_observation in observation["subflows"].items():
            node_count += self.assert_unique_final_states(
                nodes_by_name[name]["subflow"],
                subflow_observation,
                expected["subflows"][name],
            )
        return node_count

    def test_every_node_at_every_layer_has_exactly_one_final_state_and_replays(self):
        report = build_comparison()

        self.assertEqual(
            14,
            self.assert_unique_final_states(
                self.fixture["graph"], report, self.fixture["expected"]
            ),
        )
        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_container_retry_and_inner_retry_exhaustion_finalize_once(self):
        report = build_comparison()
        inner = report["subflows"]["child"]
        outer_events = {event["node"]: event for event in report["final_events"]}
        inner_events = {event["node"]: event for event in inner["final_events"]}

        for observation, expected in (
            (report, self.fixture["expected"]),
            (inner, self.fixture["expected"]["subflows"]["child"]),
            (
                report["subflows"]["cancelled_container"],
                self.fixture["expected"]["subflows"]["cancelled_container"],
            ),
        ):
            self.assertEqual(
                expected["attempt_counts"],
                {
                    name: len(attempts)
                    for name, attempts in observation["attempts"].items()
                },
            )

        self.assertEqual(
            ["failure", "success"],
            [attempt["outcome"] for attempt in report["attempts"]["child"]],
        )
        self.assertEqual(2, outer_events["child"]["attempt"])
        self.assertEqual("succeeded", outer_events["child"]["state"])
        self.assertEqual("succeeded", outer_events["after"]["state"])
        self.assertEqual(
            ["failure", "failure"],
            [attempt["outcome"] for attempt in inner["attempts"]["terminal"]],
        )
        self.assertEqual(2, inner_events["terminal"]["attempt"])
        self.assertEqual("failed", inner_events["terminal"]["state"])
        self.assertEqual("retry_exhausted", inner_events["terminal"]["reason"])
        self.assertEqual(0, inner_events["dependent"]["attempt"])
        self.assertEqual("skipped", inner_events["dependent"]["state"])

    def test_cancellation_races_accept_only_the_first_final_event_at_each_layer(self):
        report = build_comparison()
        inner = report["subflows"]["child"]
        outer_events = {event["node"]: event for event in report["final_events"]}
        inner_events = {event["node"]: event for event in inner["final_events"]}

        self.assertEqual("cancelled", outer_events["cancelled_container"]["state"])
        self.assertEqual("cancelled", inner_events["cancel_wins"]["state"])
        self.assertEqual("cancelled", inner_events["cancel_retry"]["state"])
        self.assertEqual(2, inner_events["cancel_retry"]["attempt"])
        self.assertEqual("succeeded", inner_events["complete_wins"]["state"])
        self.assertEqual("succeeded", inner_events["after_complete"]["state"])
        self.assertEqual(
            self.fixture["expected"]["ignored_events"], report["ignored_events"]
        )
        self.assertEqual(
            self.fixture["expected"]["subflows"]["child"]["ignored_events"],
            inner["ignored_events"],
        )

    def test_cancelled_container_closes_descendants_without_attempts(self):
        skipped = build_comparison()["subflows"]["cancelled_container"]

        self.assertEqual(
            {"inner_root": "skipped", "inner_after": "skipped"},
            skipped["final_states"],
        )
        self.assertEqual({"inner_root": [], "inner_after": []}, skipped["attempts"])
        self.assertEqual([], skipped["ignored_events"])
        self.assertEqual({}, skipped["subflows"])
        self.assertEqual(
            [
                {
                    "node": "inner_root",
                    "state": "skipped",
                    "attempt": 0,
                    "reason": "parent_not_succeeded",
                },
                {
                    "node": "inner_after",
                    "state": "skipped",
                    "attempt": 0,
                    "reason": "parent_not_succeeded",
                },
            ],
            skipped["final_events"],
        )

    def test_scenario_does_not_mutate_graph_or_behaviors(self):
        graph = copy.deepcopy(self.fixture["graph"])
        behaviors = copy.deepcopy(self.fixture["behaviors"])
        original = copy.deepcopy((graph, behaviors))

        run_nested_failure_scenario(graph, behaviors)

        self.assertEqual(original, (graph, behaviors))


if __name__ == "__main__":
    unittest.main()
