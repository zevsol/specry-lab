import copy
import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_02_backpressure_recompute import build_comparison, run_scenario


class Topic02BackpressureRecomputeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (
            SPIKE_ROOT / "fixtures" / "topic-02-backpressure-recompute.json"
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

    def test_recompute_reuses_fan_in_dependencies_without_resubmitting_them(self):
        report = build_comparison()
        expected = self.fixture["expected"]

        self.assertEqual(self.fixture["fixture"], report["fixture"])
        self.assertEqual(expected["submission_counts"], report["submission_counts"])
        self.assertEqual(
            expected["submission_sequence"],
            [event["node"] for event in report["submissions"]],
        )
        self.assertEqual(
            expected["reused_dependencies"], report["reused_dependencies"]
        )
        self.assertEqual(expected["final_values"], report["final_values"])
        dependency_names = sorted(
            {edge["source"] for edge in self.fixture["graph"]["edges"]}
        )
        for name in dependency_names:
            with self.subTest(dependency=name):
                self.assertEqual(1, report["submission_counts"][name])
        self.assertEqual(
            [(1, "join"), (2, "join")],
            [
                (event["wave"], event["node"])
                for event in report["submissions"]
                if event["reason"] == "recompute"
            ],
        )

    def test_backpressure_is_bounded_and_output_order_is_capacity_independent(self):
        expected = self.fixture["expected"]
        baseline = build_comparison()

        self.assertEqual(expected["output_sequence"], baseline["output_sequence"])
        self.assertEqual(expected["flushes"], baseline["flushes"])
        self.assertEqual(2, baseline["max_pending"])

        for capacity in (1, 2, 3, 4, 8):
            with self.subTest(pending_capacity=capacity):
                observation = self.run_fixture(pending_capacity=capacity)
                self.assertEqual(expected["output_sequence"], observation["output_sequence"])
                self.assertEqual(baseline["outputs"], observation["outputs"])
                self.assertLessEqual(observation["max_pending"], capacity)
                for flush in observation["flushes"]:
                    self.assertLessEqual(len(flush["nodes"]), capacity)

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

    def test_zero_recomputes_only_runs_the_initial_wave(self):
        observation = self.run_fixture(recompute_count=0)
        expected = self.fixture["expected"]

        self.assertEqual(
            expected["submission_sequence"][:5],
            [event["node"] for event in observation["submissions"]],
        )
        self.assertEqual(
            expected["output_sequence"][:5], observation["output_sequence"]
        )
        self.assertEqual([], observation["reused_dependencies"])
        self.assertEqual(1, observation["submission_counts"]["join"])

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
