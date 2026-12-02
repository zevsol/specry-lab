"""runner.py 的单元测试：用同一共同事件运行三种事实源，对照变更轨迹、人工操作计数、视图结果与漂移可见性。

覆盖四条可复核假设：
1. 变更轨迹：三种方案对同一 ``ChangeEvent`` 都写入事实字段并报告相同的
   ``explicit_edit_count`` 口径；
2. 人工操作计数：json 自动传播（0 次额外维护），markdown / 对话流各需 1 次人工
   状态修正（``update_marker_status`` / ``record_marker_status``）；
3. 视图结果：三种方案投影出的 ``state_view`` 都反映 REQ-002 验收标准被更新；
4. 漂移可见性：json 把受影响标记置为 ``stale``（不再算漂移），markdown / 对话流
   保持 ``synced`` 并以 ``drifted_markers`` 暴露同一脱节；人工维护后三者收敛为
   ``stale``。
"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 runner 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import runner  # noqa: E402

# 变更后 REQ-002 验收标准被拆成的固定列表（共同 fixture 的 CHG-001 new_value）。
_UPDATED_CRITERIA = ["相同输入两次序列化得到相同字节", "结果可解析回等价结构"]


def _report():
    return runner.run_comparison()


def _outcome(paradigm):
    return _report().outcome(paradigm)


def _req_view(state_view, requirement_id):
    for entry in state_view:
        if entry["requirement_id"] == requirement_id:
            return entry
    raise AssertionError(f"state_view 中缺少需求 {requirement_id}")


def _marker_status(state_view, requirement_id, marker_id):
    entry = _req_view(state_view, requirement_id)
    for marker in entry["markers"]:
        if marker["id"] == marker_id:
            return marker["status"]
    raise AssertionError(f"需求 {requirement_id} 的视图中缺少标记 {marker_id}")


class RunnerConstructionTests(unittest.TestCase):
    """验证 runner 用同一共同 fixture 与变更事件运行三种事实源。"""

    def test_default_runner_constructs_all_three_paradigms(self):
        report = _report()
        self.assertEqual(
            tuple(outcome.paradigm for outcome in report.paradigms),
            runner.PARADIGM_NAMES,
        )

    def test_report_carries_fixture_version(self):
        self.assertEqual(_report().fixture_version, fixture.FIXTURE_VERSION)

    def test_unknown_paradigm_is_rejected(self):
        with self.assertRaises(ValueError):
            runner.Runner().run_paradigm("nope")

    def test_report_is_built_from_common_bundle(self):
        r = runner.Runner()
        self.assertEqual(set(r.bundle["requirement_facts"]), set(
            fixture.build_requirement_facts()
        ))
        self.assertEqual(r.change_event.id, "CHG-001")


class ChangeTrajectoryTests(unittest.TestCase):
    """验证三种方案对同一变更事件都写入事实字段并返回可对照的操作轨迹。"""

    def test_all_paradigms_report_updated(self):
        for paradigm in runner.PARADIGM_NAMES:
            self.assertTrue(_outcome(paradigm).change_trace["updated"], paradigm)

    def test_all_paradigms_target_req_002(self):
        for paradigm in runner.PARADIGM_NAMES:
            self.assertEqual(
                _outcome(paradigm).change_trace["requirement_id"], "REQ-002", paradigm
            )

    def test_all_traces_carry_explicit_edit_count(self):
        for paradigm in runner.PARADIGM_NAMES:
            trace = _outcome(paradigm).change_trace
            self.assertIn("explicit_edit_count", trace, paradigm)
            self.assertIsInstance(trace["explicit_edit_count"], int, paradigm)


class ManualOperationCountTests(unittest.TestCase):
    """验证人工操作计数：变更的显式编辑数一致，维护动作数因自动/手动传播而分歧。"""

    def test_explicit_edit_count_is_one_across_paradigms(self):
        counts = _report().explicit_edit_counts()
        self.assertEqual(counts["json_graph"], 1)
        self.assertEqual(counts["markdown_hybrid"], 1)
        self.assertEqual(counts["conversation_log"], 1)

    def test_json_auto_propagates_without_maintenance(self):
        outcome = _outcome("json_graph")
        self.assertEqual(outcome.propagation["mode"], "automatic")
        self.assertEqual(outcome.propagation["propagated"], ["IMPL-002"])
        self.assertEqual(outcome.maintenance_action_count, 0)

    def test_markdown_and_conversation_require_one_manual_status_edit(self):
        for paradigm in ("markdown_hybrid", "conversation_log"):
            outcome = _outcome(paradigm)
            self.assertEqual(outcome.propagation["mode"], "manual", paradigm)
            self.assertEqual(
                outcome.propagation["manual_edits_required"], ["IMPL-002"], paradigm
            )
            self.assertEqual(outcome.maintenance_action_count, 1, paradigm)

    def test_maintenance_action_resolves_marker_status(self):
        markdown = _outcome("markdown_hybrid")
        self.assertEqual(
            markdown.maintenance_actions[0],
            {
                "marker_id": "IMPL-002",
                "old_status": fixture.STATUS_SYNCED,
                "new_status": fixture.STATUS_STALE,
                "updated": True,
            },
        )
        conversation = _outcome("conversation_log")
        self.assertEqual(conversation.maintenance_actions[0]["marker_id"], "IMPL-002")
        self.assertEqual(conversation.maintenance_actions[0]["updated"], True)


class ViewResultTests(unittest.TestCase):
    """验证三种方案投影出的 state_view 都反映 REQ-002 验收标准被更新。"""

    def test_all_state_views_show_updated_acceptance_criteria(self):
        for paradigm in runner.PARADIGM_NAMES:
            entry = _req_view(_outcome(paradigm).state_view, "REQ-002")
            self.assertEqual(entry["acceptance_criteria"], _UPDATED_CRITERIA, paradigm)

    def test_json_view_shows_auto_propagated_stale_marker(self):
        status = _marker_status(_outcome("json_graph").state_view, "REQ-002", "IMPL-002")
        self.assertEqual(status, fixture.STATUS_STALE)

    def test_manual_views_keep_marker_synced_until_maintenance(self):
        for paradigm in ("markdown_hybrid", "conversation_log"):
            status = _marker_status(
                _outcome(paradigm).state_view, "REQ-002", "IMPL-002"
            )
            self.assertEqual(status, fixture.STATUS_SYNCED, paradigm)


class DriftVisibilityTests(unittest.TestCase):
    """验证漂移可见性：json 置为 stale，markdown/对话流以 drifted 暴露同一脱节。"""

    def test_json_drift_is_resolved_to_stale_immediately(self):
        drift = _outcome("json_graph").drift_before_maintenance
        self.assertEqual(drift["drifted_markers"], [])
        self.assertIn("IMPL-002", drift["stale_markers"])

    def test_markdown_and_conversation_expose_drift_before_maintenance(self):
        for paradigm in ("markdown_hybrid", "conversation_log"):
            drift = _outcome(paradigm).drift_before_maintenance
            self.assertIn("IMPL-002", drift["drifted_markers"], paradigm)
            self.assertEqual(drift["stale_markers"], [], paradigm)

    def test_all_paradigms_report_missing_and_conflict(self):
        for paradigm in runner.PARADIGM_NAMES:
            drift = _outcome(paradigm).drift_before_maintenance
            self.assertIn("IMPL-003", drift["missing_markers"], paradigm)
            self.assertEqual(len(drift["conflicts"]), 1, paradigm)
            self.assertEqual(drift["missing_relations"], [], paradigm)

    def test_after_maintenance_drift_converges_to_stale(self):
        for paradigm in runner.PARADIGM_NAMES:
            drift = _outcome(paradigm).drift_after_maintenance
            self.assertEqual(drift["drifted_markers"], [], paradigm)
            self.assertIn("IMPL-002", drift["stale_markers"], paradigm)


class DeterminismAndSerializationTests(unittest.TestCase):
    """验证对照报告确定、可序列化且状态相互隔离。"""

    def test_comparison_is_deterministic(self):
        self.assertEqual(_report().as_dict(), _report().as_dict())

    def test_report_is_json_friendly(self):
        payload = json.dumps(_report().as_dict(), sort_keys=True, ensure_ascii=False)
        self.assertIn("fixture_version", payload)
        self.assertIn("change_trace", payload)
        self.assertIn("explicit_edit_count", payload)
        self.assertIn("state_view", payload)
        self.assertIn("drift_before_maintenance", payload)

    def test_repeated_runs_are_isolated(self):
        r = runner.Runner()
        self.assertEqual(r.compare().as_dict(), r.compare().as_dict())


class RunnerNoNetworkTests(unittest.TestCase):
    """验证运行对照不引入网络依赖、不产生任何网络调用。"""

    def test_source_has_no_network_imports(self):
        source = Path(runner.__file__).read_text(encoding="utf-8")
        forbidden = (
            "import socket",
            "import urllib",
            "import http",
            "import requests",
            "urlopen",
            "socket.socket",
        )
        for token in forbidden:
            self.assertNotIn(token, source)

    def test_running_comparison_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：runner 不应打开 socket")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            report = runner.run_comparison()
            self.assertEqual(report.fixture_version, fixture.FIXTURE_VERSION)
            self.assertEqual(len(report.paradigms), 3)


if __name__ == "__main__":
    unittest.main()
