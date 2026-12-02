"""runner.py 的单元测试：用同一 fixture 运行三种拓扑，验证最终状态、轨迹差异与失败结果。"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixtures 与 runner 模块。
_TOPOLOGY_LAB = Path(__file__).resolve().parents[1]
if str(_TOPOLOGY_LAB) not in sys.path:
    sys.path.insert(0, str(_TOPOLOGY_LAB))

import fixtures  # noqa: E402
import runner  # noqa: E402

_ACTION_NAMES = tuple(action.name for action in fixtures.build_action_table())
_FULL_ORDER = (
    "parse_code",
    "classify_fragment",
    "summarize_fragment",
    "suggest_tests",
    "validate_input",
)


class RunnerConstructionTests(unittest.TestCase):
    """验证 runner 用同一份 fixture 构造三种默认拓扑。"""

    def test_default_runner_builds_all_three_topologies(self):
        r = runner.Runner()
        self.assertEqual(r.pipeline.connection_order, _ACTION_NAMES)
        self.assertEqual(r.blackboard.subscribers, _ACTION_NAMES)
        self.assertEqual(r.composer.catalog, _ACTION_NAMES)

    def test_report_carries_fixture_version(self):
        report = runner.run_comparison()
        self.assertEqual(report.fixture_version, fixtures.FIXTURE_VERSION)

    def test_report_covers_every_sample_in_fixture(self):
        report = runner.run_comparison()
        expected = [sample.key for sample in fixtures.build_sample_inputs()]
        self.assertEqual([sample.sample_key for sample in report.samples], expected)

    def test_each_sample_has_one_outcome_per_topology(self):
        report = runner.run_comparison()
        for sample in report.samples:
            self.assertEqual(
                tuple(outcome.topology for outcome in sample.outcomes),
                runner.TOPOLOGY_NAMES,
            )

    def test_unknown_topology_is_rejected(self):
        r = runner.Runner()
        sample = fixtures.build_sample_inputs()[0]
        with self.assertRaises(ValueError):
            r.run_outcome("nope", sample)


class FinalStateEquivalenceTests(unittest.TestCase):
    """验证 happy path 最终状态一致、失败路径最终状态按拓扑机制分歧。"""

    def _comparison(self, key):
        report = runner.run_comparison()
        return next(s for s in report.samples if s.sample_key == key)

    def test_function_happy_path_final_state_agrees(self):
        comp = self._comparison("function")
        self.assertTrue(comp.final_state_agreement)
        self.assertTrue(comp.ok_agreement)
        states = comp.final_states()
        self.assertEqual(states["pipeline"], states["blackboard"])
        self.assertEqual(states["blackboard"], states["skills"])
        self.assertEqual(states["pipeline"]["fragment_kind"], "function")
        self.assertEqual(states["pipeline"]["tests"], ["test_function_happy_path"])

    def test_class_happy_path_final_state_agrees(self):
        comp = self._comparison("class")
        self.assertTrue(comp.final_state_agreement)
        self.assertEqual(comp.final_states()["pipeline"]["fragment_kind"], "class")
        self.assertEqual(comp.final_states()["skills"]["tests"], ["test_class_happy_path"])

    def test_failure_path_final_states_diverge(self):
        for key in ("empty", "unknown"):
            comp = self._comparison(key)
            self.assertFalse(comp.final_state_agreement)
            skills_state = comp.final_states()["skills"]
            pipeline_state = comp.final_states()["pipeline"]
            # Skills 在失败分支跳过摘要与建议，Pipeline/Blackboard 仍执行并产出。
            self.assertNotIn("summary", skills_state)
            self.assertNotIn("tests", skills_state)
            self.assertIn("summary", pipeline_state)
            self.assertIn("tests", pipeline_state)
            self.assertIn("error", skills_state)


class FailureResultTests(unittest.TestCase):
    """验证三种拓扑在失败路径上给出可读且一致的结果。"""

    def _comparison(self, key):
        report = runner.run_comparison()
        return next(s for s in report.samples if s.sample_key == key)

    def test_all_topologies_agree_on_failure(self):
        for key in ("empty", "unknown"):
            comp = self._comparison(key)
            self.assertTrue(comp.ok_agreement)
            self.assertTrue(all(not outcome.ok for outcome in comp.outcomes))

    def test_failure_errors_are_readable_and_consistent(self):
        comp = self._comparison("empty")
        errors = comp.errors()
        self.assertEqual(errors["pipeline"], "空输入：无法解析")
        self.assertEqual(errors["blackboard"], errors["pipeline"])
        self.assertEqual(errors["skills"], errors["pipeline"])

        comp = self._comparison("unknown")
        errors = comp.errors()
        self.assertEqual(errors["pipeline"], "未知片段：无法生成建议")
        self.assertEqual(errors["blackboard"], errors["pipeline"])
        self.assertEqual(errors["skills"], errors["pipeline"])

    def test_happy_path_has_no_error(self):
        comp = self._comparison("function")
        self.assertTrue(all(outcome.ok for outcome in comp.outcomes))
        self.assertTrue(all(outcome.error == "" for outcome in comp.outcomes))


class TrajectoryDifferenceTests(unittest.TestCase):
    """验证执行顺序（轨迹差异）被如实汇总，且差异来源可定位。"""

    def _comparison(self, key):
        report = runner.run_comparison()
        return next(s for s in report.samples if s.sample_key == key)

    def test_happy_path_skills_skips_validate(self):
        comp = self._comparison("function")
        orders = comp.executed_orders()
        self.assertEqual(orders["pipeline"], _FULL_ORDER)
        self.assertEqual(orders["blackboard"], _FULL_ORDER)
        self.assertEqual(
            orders["skills"],
            ("parse_code", "classify_fragment", "summarize_fragment", "suggest_tests"),
        )
        self.assertFalse(comp.executed_order_agreement)

    def test_failure_path_skills_skips_summary_and_suggest(self):
        comp = self._comparison("empty")
        orders = comp.executed_orders()
        self.assertEqual(orders["pipeline"], _FULL_ORDER)
        self.assertEqual(orders["blackboard"], _FULL_ORDER)
        self.assertEqual(
            orders["skills"],
            ("parse_code", "classify_fragment", "validate_input"),
        )
        skills = comp.outcome("skills")
        self.assertEqual(skills.detail["selected"], ["parse_code", "classify_fragment", "validate_input"])
        self.assertEqual(skills.detail["skipped"], ["summarize_fragment", "suggest_tests"])

    def test_blackboard_event_log_drives_order(self):
        comp = self._comparison("function")
        blackboard = comp.outcome("blackboard")
        self.assertEqual(blackboard.executed_order, _FULL_ORDER)
        self.assertEqual(
            blackboard.detail["event_log"],
            ["raw", "normalized", "fragment_kind", "summary", "tests"],
        )

    def test_executed_orders_never_fully_agree(self):
        report = runner.run_comparison()
        for sample in report.samples:
            self.assertFalse(sample.executed_order_agreement)


class DeterminismAndSerializationTests(unittest.TestCase):
    """验证对照报告确定、可序列化且状态相互隔离。"""

    def test_comparison_is_deterministic(self):
        self.assertEqual(
            runner.run_comparison().as_dict(),
            runner.run_comparison().as_dict(),
        )

    def test_report_is_json_friendly(self):
        payload = json.dumps(runner.run_comparison().as_dict(), sort_keys=True)
        self.assertIn("fixture_version", payload)
        self.assertIn("executed_order", payload)
        self.assertIn("final_state_agreement", payload)

    def test_repeated_runs_are_isolated(self):
        r = runner.Runner()
        first = r.compare().as_dict()
        second = r.compare().as_dict()
        self.assertEqual(first, second)


class RunnerNoNetworkTests(unittest.TestCase):
    """验证运行对照不产生任何网络调用。"""

    def test_running_comparison_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：runner 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            report = runner.run_comparison()
            self.assertEqual(report.fixture_version, fixtures.FIXTURE_VERSION)
            self.assertGreater(len(report.samples), 0)


if __name__ == "__main__":
    unittest.main()
