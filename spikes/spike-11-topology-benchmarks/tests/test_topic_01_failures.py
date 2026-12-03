import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_failures import build_comparison, run_failure_scenario


class Topic01FailureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (SPIKE_ROOT / "fixtures" / "topic-01-failures.json").open(
            encoding="utf-8"
        ) as fixture_file:
            cls.fixture = json.load(fixture_file)

    def test_every_node_has_exactly_one_final_state_and_replays(self):
        report = build_comparison()
        names = [node["name"] for node in self.fixture["graph"]["nodes"]]
        final_event_names = [
            event["node"] for event in report["final_events"]
        ]

        self.assertEqual(
            self.fixture["expected"]["final_states"], report["final_states"]
        )
        self.assertEqual(set(names), set(final_event_names))
        self.assertEqual(len(names), len(final_event_names))
        for name in names:
            with self.subTest(node=name):
                self.assertEqual(1, final_event_names.count(name))
                self.assertIn(report["final_states"][name], {
                    "succeeded", "failed", "cancelled", "skipped",
                })

        self.assertEqual(report, build_comparison())
        json.dumps(report, ensure_ascii=False)

    def test_failures_retry_and_exhaustion_finalize_dependents_once(self):
        report = build_comparison()
        expected = self.fixture["expected"]
        events = {event["node"]: event for event in report["final_events"]}

        self.assertEqual(
            expected["attempt_counts"],
            {name: len(attempts) for name, attempts in report["attempts"].items()},
        )
        self.assertEqual(
            ["failure", "success"],
            [attempt["outcome"] for attempt in report["attempts"]["recover"]],
        )
        self.assertEqual(2, events["recover"]["attempt"])
        self.assertEqual("succeeded", events["recover"]["state"])
        self.assertEqual(
            ["failure", "failure"],
            [attempt["outcome"] for attempt in report["attempts"]["terminal"]],
        )
        self.assertEqual(2, events["terminal"]["attempt"])
        self.assertEqual("failed", events["terminal"]["state"])
        self.assertEqual("retry_exhausted", events["terminal"]["reason"])
        self.assertEqual(0, events["dependent"]["attempt"])
        self.assertEqual("skipped", events["dependent"]["state"])
        self.assertEqual(
            "dependency_not_succeeded", events["dependent"]["reason"]
        )

    def test_cancellation_races_accept_only_the_first_final_event(self):
        report = build_comparison()
        events = {event["node"]: event for event in report["final_events"]}

        self.assertEqual("cancelled", events["cancel_wins"]["state"])
        self.assertEqual("cancelled", events["cancel_retry"]["state"])
        self.assertEqual(2, events["cancel_retry"]["attempt"])
        self.assertEqual("succeeded", events["complete_wins"]["state"])
        self.assertEqual("succeeded", events["after_complete"]["state"])
        self.assertEqual("skipped", events["cancel_dependent"]["state"])
        self.assertEqual(
            self.fixture["expected"]["ignored_events"], report["ignored_events"]
        )

    def test_scenario_does_not_mutate_graph_or_behaviors(self):
        graph = copy.deepcopy(self.fixture["graph"])
        behaviors = copy.deepcopy(self.fixture["behaviors"])
        original = copy.deepcopy((graph, behaviors))

        run_failure_scenario(graph, behaviors)

        self.assertEqual(original, (graph, behaviors))


if __name__ == "__main__":
    unittest.main()
