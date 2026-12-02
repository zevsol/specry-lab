"""conversation_log.py 的单元测试：事件流构建、按需重建视图、变更写入、修正与漂移探针。"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 conversation_log 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import conversation_log  # noqa: E402


def _change(**overrides):
    """构造一条指向 REQ-001 / IMPL-001 的默认修改事件，便于各用例按需覆盖字段。"""
    base = {
        "id": "CHG-002",
        "requirement_id": "REQ-001",
        "field": "description",
        "old_value": "旧描述",
        "new_value": "新描述",
        "related_marker_ids": ("IMPL-001",),
    }
    base.update(overrides)
    return fixture.ChangeEvent(**base)


class LogConstructionTests(unittest.TestCase):
    """验证由共同 fixture 构造出的事件流完整、可重放重建且确定。"""

    def test_build_starts_with_version_event(self):
        events = conversation_log.build_log()
        self.assertEqual(events[0]["type"], conversation_log.EVENT_VERSION)
        self.assertEqual(events[0]["version"], fixture.FIXTURE_VERSION)

    def test_build_creates_events_for_all_entities(self):
        events = conversation_log.build_log()
        types = [e["type"] for e in events]

        self.assertEqual(types.count(conversation_log.EVENT_FACT_ADD), 3)
        self.assertEqual(types.count(conversation_log.EVENT_MARKER_ADD), 3)
        self.assertEqual(types.count(conversation_log.EVENT_CHANGE), 1)
        self.assertEqual(types.count(conversation_log.EVENT_CONFLICT), 1)

        change = next(e for e in events if e["type"] == conversation_log.EVENT_CHANGE)
        self.assertEqual(change["id"], "CHG-001")
        self.assertEqual(change["related_marker_ids"], ["IMPL-002"])

    def test_replay_rebuilds_facts_and_markers(self):
        state = conversation_log.replay(conversation_log.build_log())
        self.assertEqual(set(state["facts"]), {"REQ-001", "REQ-002", "REQ-003"})
        self.assertEqual(
            set(state["markers"]), {"IMPL-001", "IMPL-002", "IMPL-003"}
        )
        self.assertEqual(set(state["changes"]), {"CHG-001"})
        self.assertEqual(set(state["conflicts"]), {"CONFLICT-001"})

    def test_replay_preserves_deliberate_drift(self):
        # change 事件只记录、不落地：重放后 REQ-002 事实仍保持原始验收标准，IMPL-002
        # 仍为 synced，漂移由 inspect_state 暴露。
        state = conversation_log.replay(conversation_log.build_log())
        self.assertEqual(
            state["facts"]["REQ-002"]["acceptance_criteria"],
            ["相同输入两次序列化得到相同字节", "序列化结果可解析回等价结构"],
        )
        self.assertEqual(state["markers"]["IMPL-002"]["status"], fixture.STATUS_SYNCED)

    def test_build_is_deterministic(self):
        self.assertEqual(conversation_log.build_log(), conversation_log.build_log())

    def test_default_log_uses_common_fixture(self):
        log = conversation_log.ConversationLog()
        self.assertEqual(log._state()["version"], fixture.FIXTURE_VERSION)
        self.assertEqual(len(log.requirements_view()), 3)


class ReadOnlyViewTests(unittest.TestCase):
    """验证视图按需重建且为只读深拷贝。"""

    def test_requirements_view_lists_all_requirements(self):
        view = conversation_log.ConversationLog().requirements_view()
        self.assertEqual({r["id"] for r in view}, {"REQ-001", "REQ-002", "REQ-003"})

    def test_markers_view_lists_all_markers(self):
        view = conversation_log.ConversationLog().markers_view()
        self.assertEqual(
            {m["id"] for m in view}, {"IMPL-001", "IMPL-002", "IMPL-003"}
        )

    def test_changes_and_conflicts_views(self):
        log = conversation_log.ConversationLog()
        self.assertEqual([c["id"] for c in log.changes_view()], ["CHG-001"])
        self.assertEqual([c["id"] for c in log.conflicts_view()], ["CONFLICT-001"])

    def test_views_are_deep_copies_not_live_references(self):
        log = conversation_log.ConversationLog()
        before = log.serialize()

        requirements = log.requirements_view()
        requirements[0]["title"] = "被篡改"
        requirements[0]["acceptance_criteria"].append("额外标准")

        markers = log.markers_view()
        markers[0]["status"] = "missing"

        state = log.state_view()
        state[0]["markers"].append({"id": "FAKE", "status": "synced"})

        events = log.to_events()
        events.clear()

        self.assertEqual(log.serialize(), before)

    def test_state_view_projects_markers_per_requirement(self):
        view = conversation_log.ConversationLog().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertIn("REQ-002", by_id)

        marker_ids = {m["id"] for m in by_id["REQ-002"]["markers"]}
        self.assertIn("IMPL-002", marker_ids)
        impl2 = next(m for m in by_id["REQ-002"]["markers"] if m["id"] == "IMPL-002")
        # fixture 中 IMPL-002 刻意保持 synced，漂移由 inspect_state 暴露
        self.assertEqual(impl2["status"], fixture.STATUS_SYNCED)

    def test_state_view_includes_acceptance_criteria(self):
        view = conversation_log.ConversationLog().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertGreater(len(by_id["REQ-001"]["acceptance_criteria"]), 0)


class RebuildOnDemandTests(unittest.TestCase):
    """验证视图来自事件流重放重建，追加事件后视图自动更新，最后写入胜出。"""

    def test_view_derives_from_events_not_cached_state(self):
        events = conversation_log.build_log()
        events.append(
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-004",
                "title": "独立需求",
                "description": "由额外事件追加的事实",
                "acceptance_criteria": ["唯一标准"],
                "version": fixture.FIXTURE_VERSION,
            }
        )
        log = conversation_log.ConversationLog(events)
        self.assertEqual(
            {r["id"] for r in log.requirements_view()},
            {"REQ-001", "REQ-002", "REQ-003", "REQ-004"},
        )

    def test_fact_correct_event_updates_fact_on_replay(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "标题",
                "description": "旧描述",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-X",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "新描述",
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["facts"]["REQ-001"]["description"], "新描述")

    def test_latest_fact_correct_wins(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "标题",
                "description": "v0",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-1",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "v1",
            },
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-2",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "v2",
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["facts"]["REQ-001"]["description"], "v2")

    def test_marker_correct_event_updates_status_on_replay(self):
        events = [
            {
                "type": conversation_log.EVENT_MARKER_ADD,
                "id": "IMPL-001",
                "requirement_id": "REQ-001",
                "status": fixture.STATUS_SYNCED,
                "note": "",
            },
            {
                "type": conversation_log.EVENT_MARKER_CORRECT,
                "id": "IMPL-001",
                "status": fixture.STATUS_STALE,
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["markers"]["IMPL-001"]["status"], fixture.STATUS_STALE)


class ApplyChangeTests(unittest.TestCase):
    """验证写入事实、记录变更，以及不自动传播（需人工追加修正事件）的关键差异。"""

    def test_apply_change_updates_fact_field(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change())
        self.assertTrue(trace["updated"])
        facts = {r["id"]: r for r in log.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_apply_change_records_change_event(self):
        log = conversation_log.ConversationLog()
        log.apply_change(_change())
        change_ids = {c["id"] for c in log.changes_view()}
        self.assertIn("CHG-002", change_ids)

    def test_apply_change_does_not_auto_propagate_to_marker(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change())
        # 关键差异：对话流方案不自动传播，标记仍为 synced，需人工追加修正事件。
        markers = {m["id"]: m for m in log.markers_view()}
        self.assertEqual(markers["IMPL-001"]["status"], fixture.STATUS_SYNCED)
        self.assertIn("IMPL-001", trace["manual_edits_required"])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_apply_change_returns_structured_trace(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change())
        self.assertEqual(trace["event_id"], "CHG-002")
        self.assertEqual(trace["requirement_id"], "REQ-001")
        self.assertEqual(trace["field"], "description")
        self.assertIsInstance(trace["manual_edits_required"], list)
        self.assertIsInstance(trace["missing_relations"], list)

    def test_apply_change_missing_requirement_is_reported(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change(requirement_id="REQ-999"))
        self.assertFalse(trace["updated"])
        self.assertIn("REQ-999", trace["missing_relations"])
        self.assertEqual(trace["manual_edits_required"], [])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_apply_change_missing_marker_is_reported_without_crash(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertTrue(trace["updated"])
        self.assertIn("IMPL-999", trace["missing_relations"])
        self.assertEqual(trace["manual_edits_required"], [])
        facts = {r["id"]: r for r in log.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_apply_change_accepts_dict_event(self):
        log = conversation_log.ConversationLog()
        trace = log.apply_change(_change().as_dict())
        self.assertTrue(trace["updated"])

    def test_apply_change_splits_acceptance_criteria(self):
        log = conversation_log.ConversationLog()
        log.apply_change(_change(field="acceptance_criteria", new_value="甲；乙"))
        facts = {r["id"]: r for r in log.requirements_view()}
        self.assertEqual(facts["REQ-001"]["acceptance_criteria"], ["甲", "乙"])

    def test_repeated_event_is_idempotent(self):
        log = conversation_log.ConversationLog()
        first = log.apply_change(_change())
        first_serialized = log.serialize()
        second = log.apply_change(_change())

        change_nodes = [c for c in log.changes_view() if c["id"] == "CHG-002"]
        self.assertEqual(len(change_nodes), 1)
        self.assertEqual(second["explicit_edit_count"], first["explicit_edit_count"])
        # 事件流保持确定，不因重复事件增长
        self.assertEqual(log.serialize(), first_serialized)

    def test_applying_fixture_change_updates_criteria_on_replay(self):
        log = conversation_log.ConversationLog()
        log.apply_change(fixture.build_change_events()[0])
        facts = {r["id"]: r for r in log.requirements_view()}
        self.assertEqual(
            facts["REQ-002"]["acceptance_criteria"],
            ["相同输入两次序列化得到相同字节", "结果可解析回等价结构"],
        )


class CorrectionTests(unittest.TestCase):
    """验证对话流方案的人工维护步骤：追加 marker_correct 事件以消除漂移。"""

    def test_record_marker_status_changes_status(self):
        log = conversation_log.ConversationLog()
        trace = log.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        self.assertTrue(trace["updated"])
        self.assertEqual(trace["old_status"], fixture.STATUS_SYNCED)
        markers = {m["id"]: m for m in log.markers_view()}
        self.assertEqual(markers["IMPL-002"]["status"], fixture.STATUS_STALE)

    def test_record_unknown_marker_reports_failure(self):
        log = conversation_log.ConversationLog()
        trace = log.record_marker_status("IMPL-999", fixture.STATUS_STALE)
        self.assertFalse(trace["updated"])
        self.assertIsNone(trace["old_status"])

    def test_marker_correction_resolves_recorded_change_drift(self):
        log = conversation_log.ConversationLog()
        self.assertIn("IMPL-002", log.inspect_state()["drifted_markers"])

        trace = log.apply_change(fixture.build_change_events()[0])
        self.assertIn("IMPL-002", trace["manual_edits_required"])
        # 不自动传播：应用变更后漂移仍在
        self.assertIn("IMPL-002", log.inspect_state()["drifted_markers"])

        log.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        result = log.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])


class InspectStateTests(unittest.TestCase):
    """验证漂移探针暴露 fixture 的刻意不一致与缺失关系。"""

    def test_inspect_detects_deliberate_drift(self):
        result = conversation_log.ConversationLog().inspect_state()
        self.assertIn("IMPL-002", result["drifted_markers"])

    def test_inspect_reports_missing_markers(self):
        result = conversation_log.ConversationLog().inspect_state()
        self.assertIn("IMPL-003", result["missing_markers"])

    def test_inspect_reports_conflicts_needing_confirmation(self):
        result = conversation_log.ConversationLog().inspect_state()
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(
            result["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_inspect_reports_requirement_ids(self):
        result = conversation_log.ConversationLog().inspect_state()
        self.assertEqual(set(result["requirements"]), {"REQ-001", "REQ-002", "REQ-003"})

    def test_inspect_surfaces_dangling_marker_reference(self):
        log = conversation_log.ConversationLog()
        log.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertIn("IMPL-999", log.inspect_state()["missing_relations"])


class DeterminismTests(unittest.TestCase):
    """验证序列化稳定、同输入同输出。"""

    def test_serialize_is_stable(self):
        log = conversation_log.ConversationLog()
        self.assertEqual(log.serialize(), log.serialize())

    def test_same_change_yields_same_result(self):
        def run():
            log = conversation_log.ConversationLog()
            event = fixture.ChangeEvent(
                id="CHG-002",
                requirement_id="REQ-001",
                field="description",
                old_value="旧",
                new_value="新",
                related_marker_ids=("IMPL-001",),
            )
            log.apply_change(event)
            return log.serialize()

        self.assertEqual(run(), run())


class NoNetworkTests(unittest.TestCase):
    """验证 conversation_log 源码与运行均不引入网络依赖。"""

    def test_source_has_no_network_imports(self):
        source = Path(conversation_log.__file__).read_text(encoding="utf-8")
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

    def test_operations_do_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("网络访问被禁止：conversation_log 不应打开 socket")

        log = conversation_log.ConversationLog()
        with mock.patch.object(socket, "socket", side_effect=_boom):
            log.serialize()
            log.state_view()
            log.inspect_state()
            log.apply_change(fixture.build_change_events()[0])
            log.record_marker_status("IMPL-002", fixture.STATUS_STALE)


if __name__ == "__main__":
    unittest.main()
