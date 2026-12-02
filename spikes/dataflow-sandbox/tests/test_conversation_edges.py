"""conversation_log 事件流边界行为的单元测试。

对照 ``test_json_graph_edges.py`` 与 ``test_markdown_edges.py``，覆盖对话流方案的
差异（事件按到达顺序追加、按需重放重建）：

1. 重复事件：同一 change / fact_correct / marker_correct / conflict 按去重键只保留一条，
   重复追加不使事件流无界增长、序列化字节不变；
2. 乱序事件：修正事件（``fact_correct`` / ``marker_correct``）先于目标事实/标记到达时
   先挂起、待目标出现后按到达顺序应用；目标始终未出现时由 ``inspect_state`` 暴露，
   不静默丢弃；
3. 修正：同一 change_id 的 ``fact_correct`` 与同一 marker id 的 ``marker_correct`` 原地
   替换（最后一次写入胜出），不重复追加；
4. 待确认冲突：``record_conflict`` 追加 ``conflict`` 事件（按 id 去重）并以
   ``needs_confirmation`` 呈现，不默默覆盖任何事实或标记状态；
5. 对照另外两种方案的回溯步骤：同一变更在 json / markdown / 对话流中的显式编辑计数
   一致，但消漂移步骤数不同（json 一步自动传播，markdown 与对话流两步），且对话流保留
   完整事件轨迹、可重放重建出与对象图谱一致的最终状态。
"""

import sys
import unittest
from pathlib import Path

# 让测试无论从哪里运行都能 import 到同目录上一级的三个方案模块与 fixture。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import conversation_log  # noqa: E402
import json_graph  # noqa: E402
import markdown_hybrid  # noqa: E402


def _change(**overrides):
    """构造一条指向 REQ-001 / IMPL-001 的默认修改事件，便于各用例按需覆盖字段。"""
    base = {
        "id": "CHG-EDGE",
        "requirement_id": "REQ-001",
        "field": "description",
        "old_value": "旧描述",
        "new_value": "新描述",
        "related_marker_ids": ("IMPL-001",),
    }
    base.update(overrides)
    return fixture.ChangeEvent(**base)


class DuplicateEventTests(unittest.TestCase):
    """重复事件：按去重键只保留一条，序列化字节不变。"""

    def test_repeated_apply_change_keeps_single_change_and_correct_event(self):
        log = conversation_log.ConversationLog()
        log.apply_change(_change())
        first = log.serialize()
        log.apply_change(_change())

        change_ids = [c["id"] for c in log.changes_view() if c["id"] == "CHG-EDGE"]
        self.assertEqual(len(change_ids), 1)

        events = log.to_events()
        change_events = [
            e
            for e in events
            if e["type"] == conversation_log.EVENT_CHANGE and e["id"] == "CHG-EDGE"
        ]
        correct_events = [
            e
            for e in events
            if e["type"] == conversation_log.EVENT_FACT_CORRECT
            and e.get("change_id") == "CHG-EDGE"
        ]
        self.assertEqual(len(change_events), 1)
        self.assertEqual(len(correct_events), 1)
        self.assertEqual(log.serialize(), first)

    def test_duplicate_fact_add_last_wins(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "旧标题",
                "description": "旧描述",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "新标题",
                "description": "新描述",
                "acceptance_criteria": ["甲"],
                "version": fixture.FIXTURE_VERSION,
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(len(state["facts"]), 1)
        self.assertEqual(state["facts"]["REQ-001"]["title"], "新标题")

    def test_duplicate_marker_add_last_wins(self):
        events = [
            {
                "type": conversation_log.EVENT_MARKER_ADD,
                "id": "IMPL-001",
                "requirement_id": "REQ-001",
                "status": fixture.STATUS_SYNCED,
                "note": "",
            },
            {
                "type": conversation_log.EVENT_MARKER_ADD,
                "id": "IMPL-001",
                "requirement_id": "REQ-001",
                "status": fixture.STATUS_STALE,
                "note": "已过期",
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(len(state["markers"]), 1)
        self.assertEqual(state["markers"]["IMPL-001"]["status"], fixture.STATUS_STALE)

    def test_repeated_record_conflict_is_idempotent(self):
        log = conversation_log.ConversationLog()
        log.record_conflict(fixture.build_conflicts()[0])
        first = log.serialize()
        log.record_conflict(fixture.build_conflicts()[0])

        conflicts = [c for c in log.conflicts_view() if c["id"] == "CONFLICT-001"]
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(log.serialize(), first)

    def test_repeated_record_marker_status_is_idempotent(self):
        log = conversation_log.ConversationLog()
        log.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        first = log.serialize()
        log.record_marker_status("IMPL-002", fixture.STATUS_STALE)

        corrects = [
            e
            for e in log.to_events()
            if e["type"] == conversation_log.EVENT_MARKER_CORRECT
            and e["id"] == "IMPL-002"
        ]
        self.assertEqual(len(corrects), 1)
        self.assertEqual(log.serialize(), first)


class OutOfOrderEventTests(unittest.TestCase):
    """乱序事件：修正先于目标到达时挂起、待目标出现后应用；悬空修正被显式暴露。"""

    def test_fact_correct_before_fact_add_is_applied(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-X",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "先行修正",
            },
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "标题",
                "description": "旧描述",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["facts"]["REQ-001"]["description"], "先行修正")
        self.assertEqual(state["dangling_corrections"], [])

    def test_marker_correct_before_marker_add_is_applied(self):
        events = [
            {
                "type": conversation_log.EVENT_MARKER_CORRECT,
                "id": "IMPL-001",
                "status": fixture.STATUS_STALE,
            },
            {
                "type": conversation_log.EVENT_MARKER_ADD,
                "id": "IMPL-001",
                "requirement_id": "REQ-001",
                "status": fixture.STATUS_SYNCED,
                "note": "",
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["markers"]["IMPL-001"]["status"], fixture.STATUS_STALE)
        self.assertEqual(state["dangling_corrections"], [])

    def test_multiple_out_of_order_corrections_last_arrival_wins(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "C1",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "v1",
            },
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "C2",
                "requirement_id": "REQ-001",
                "field": "description",
                "new_value": "v2",
            },
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "标题",
                "description": "旧描述",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(state["facts"]["REQ-001"]["description"], "v2")

    def test_change_before_fact_add_is_not_reported_missing(self):
        events = [
            {
                "type": conversation_log.EVENT_CHANGE,
                "id": "CHG-X",
                "requirement_id": "REQ-001",
                "field": "description",
                "old_value": "旧描述",
                "new_value": "新描述",
                "related_marker_ids": ["IMPL-001"],
            },
            {
                "type": conversation_log.EVENT_FACT_ADD,
                "id": "REQ-001",
                "title": "标题",
                "description": "旧描述",
                "acceptance_criteria": [],
                "version": fixture.FIXTURE_VERSION,
            },
            {
                "type": conversation_log.EVENT_MARKER_ADD,
                "id": "IMPL-001",
                "requirement_id": "REQ-001",
                "status": fixture.STATUS_SYNCED,
                "note": "",
            },
        ]
        log = conversation_log.ConversationLog(events)
        self.assertNotIn("REQ-001", log.inspect_state()["missing_relations"])

    def test_dangling_fact_correction_is_surfaced(self):
        events = conversation_log.build_log()
        events.append(
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-GHOST",
                "requirement_id": "REQ-999",
                "field": "description",
                "new_value": "幽灵修正",
            }
        )
        log = conversation_log.ConversationLog(events)
        self.assertIn("REQ-999", log.inspect_state()["missing_relations"])

    def test_dangling_marker_correction_is_surfaced(self):
        events = conversation_log.build_log()
        events.append(
            {
                "type": conversation_log.EVENT_MARKER_CORRECT,
                "id": "IMPL-999",
                "status": fixture.STATUS_STALE,
            }
        )
        log = conversation_log.ConversationLog(events)
        self.assertIn("IMPL-999", log.inspect_state()["missing_relations"])

    def test_replay_reports_dangling_corrections_in_state(self):
        events = [
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "C1",
                "requirement_id": "REQ-999",
                "field": "description",
                "new_value": "x",
            },
            {
                "type": conversation_log.EVENT_MARKER_CORRECT,
                "id": "IMPL-999",
                "status": fixture.STATUS_STALE,
            },
        ]
        state = conversation_log.replay(events)
        self.assertEqual(
            state["dangling_corrections"],
            [
                {"type": conversation_log.EVENT_FACT_CORRECT, "target": "REQ-999"},
                {"type": conversation_log.EVENT_MARKER_CORRECT, "target": "IMPL-999"},
            ],
        )


class CorrectionTests(unittest.TestCase):
    """修正：按去重键原地替换，最后一次写入胜出，不重复追加。"""

    def test_reapplying_same_change_id_updates_fact_last_wins(self):
        log = conversation_log.ConversationLog()
        log.apply_change(_change(new_value="v1"))
        log.apply_change(_change(new_value="v2"))

        facts = {r["id"]: r for r in log.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "v2")

        corrects = [
            e
            for e in log.to_events()
            if e["type"] == conversation_log.EVENT_FACT_CORRECT
            and e.get("change_id") == "CHG-EDGE"
        ]
        self.assertEqual(len(corrects), 1)

    def test_record_marker_status_replaces_same_marker_correct(self):
        log = conversation_log.ConversationLog()
        log.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        log.record_marker_status("IMPL-002", fixture.STATUS_MISSING)

        markers = {m["id"]: m for m in log.markers_view()}
        self.assertEqual(markers["IMPL-002"]["status"], fixture.STATUS_MISSING)

        corrects = [
            e
            for e in log.to_events()
            if e["type"] == conversation_log.EVENT_MARKER_CORRECT
            and e["id"] == "IMPL-002"
        ]
        self.assertEqual(len(corrects), 1)

    def test_correction_splits_acceptance_criteria_on_replay(self):
        events = conversation_log.build_log()
        events.append(
            {
                "type": conversation_log.EVENT_FACT_CORRECT,
                "change_id": "CHG-001",
                "requirement_id": "REQ-002",
                "field": "acceptance_criteria",
                "new_value": "甲；乙；丙",
            }
        )
        state = conversation_log.replay(events)
        self.assertEqual(
            state["facts"]["REQ-002"]["acceptance_criteria"], ["甲", "乙", "丙"]
        )

    def test_marker_correction_resolves_drift(self):
        log = conversation_log.ConversationLog()
        log.apply_change(fixture.build_change_events()[0])
        self.assertIn("IMPL-002", log.inspect_state()["drifted_markers"])

        log.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        result = log.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])


class ConflictTests(unittest.TestCase):
    """待确认冲突：以 needs_confirmation 呈现，不默默覆盖事实或标记。"""

    def test_fixture_conflict_surfaces_needs_confirmation(self):
        result = conversation_log.ConversationLog().inspect_state()
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(
            result["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_record_conflict_appends_and_surfaces(self):
        log = conversation_log.ConversationLog()
        trace = log.record_conflict(
            fixture.ConflictRecord(
                id="CONFLICT-002",
                requirement_id="REQ-003",
                source_a="实现标记",
                source_b="修改事件",
                summary="IMPL-003 标记为 missing 却被某变更引用。",
            )
        )
        self.assertEqual(trace["conflict_id"], "CONFLICT-002")
        self.assertEqual(trace["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION)

        ids = {c["id"] for c in log.inspect_state()["conflicts"]}
        self.assertIn("CONFLICT-002", ids)

    def test_record_conflict_does_not_change_facts_or_markers(self):
        log = conversation_log.ConversationLog()
        log.record_conflict(
            fixture.ConflictRecord(
                id="CONFLICT-002",
                requirement_id="REQ-002",
                source_a="实现标记",
                source_b="修改事件",
                summary="记录冲突不应改动事实或标记状态。",
            )
        )
        facts = {r["id"]: r for r in log.requirements_view()}
        markers = {m["id"]: m for m in log.markers_view()}
        self.assertEqual(
            facts["REQ-002"]["acceptance_criteria"],
            ["相同输入两次序列化得到相同字节", "序列化结果可解析回等价结构"],
        )
        self.assertEqual(markers["IMPL-002"]["status"], fixture.STATUS_SYNCED)

    def test_record_conflict_accepts_dict_and_defaults_resolution(self):
        log = conversation_log.ConversationLog()
        trace = log.record_conflict(
            {
                "id": "CONFLICT-003",
                "requirement_id": "REQ-001",
                "source_a": "a",
                "source_b": "b",
                "summary": "s",
            }
        )
        self.assertEqual(trace["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION)

    def test_conflict_is_not_silently_resolved_on_replay(self):
        log = conversation_log.ConversationLog()
        log.record_conflict(fixture.build_conflicts()[0])
        result = log.inspect_state()
        self.assertTrue(
            all(
                c["resolution"] == fixture.RESOLUTION_NEEDS_CONFIRMATION
                for c in result["conflicts"]
            )
        )


class CrossSchemeReplayStepTests(unittest.TestCase):
    """对照 json / markdown 的回溯步骤：计数一致、消漂移步骤数不同、事件轨迹可重放。"""

    def test_same_change_same_explicit_edit_count_across_schemes(self):
        event = fixture.build_change_events()[0]
        json_trace = json_graph.JsonGraph().apply_change(event)
        md_trace = markdown_hybrid.MarkdownHybrid().apply_change(event)
        conv_trace = conversation_log.ConversationLog().apply_change(event)

        self.assertEqual(json_trace["explicit_edit_count"], 1)
        self.assertEqual(md_trace["explicit_edit_count"], json_trace["explicit_edit_count"])
        self.assertEqual(conv_trace["explicit_edit_count"], json_trace["explicit_edit_count"])
        self.assertEqual(json_trace["propagated"], ["IMPL-002"])
        self.assertEqual(md_trace["manual_edits_required"], ["IMPL-002"])
        self.assertEqual(conv_trace["manual_edits_required"], ["IMPL-002"])

    def test_json_auto_propagates_others_keep_synced(self):
        event = fixture.build_change_events()[0]
        json_g = json_graph.JsonGraph()
        md = markdown_hybrid.MarkdownHybrid()
        conv = conversation_log.ConversationLog()

        json_g.apply_change(event)
        md.apply_change(event)
        conv.apply_change(event)

        self.assertEqual(
            {m["id"]: m for m in json_g.markers_view()}["IMPL-002"]["status"],
            fixture.STATUS_STALE,
        )
        self.assertEqual(
            {m["id"]: m for m in md.markers_view()}["IMPL-002"]["status"],
            fixture.STATUS_SYNCED,
        )
        self.assertEqual(
            {m["id"]: m for m in conv.markers_view()}["IMPL-002"]["status"],
            fixture.STATUS_SYNCED,
        )

    def test_resolve_drift_requires_one_or_two_steps(self):
        event = fixture.build_change_events()[0]

        # JSON：一步自动传播消漂移。
        json_g = json_graph.JsonGraph()
        json_g.apply_change(event)
        self.assertIn("IMPL-002", json_g.inspect_state()["stale_markers"])

        # Markdown 与对话流：需两步（apply_change + 显式改状态）。
        md = markdown_hybrid.MarkdownHybrid()
        md.apply_change(event)
        self.assertIn("IMPL-002", md.inspect_state()["drifted_markers"])
        md.update_marker_status("IMPL-002", fixture.STATUS_STALE)
        self.assertIn("IMPL-002", md.inspect_state()["stale_markers"])

        conv = conversation_log.ConversationLog()
        conv.apply_change(event)
        self.assertIn("IMPL-002", conv.inspect_state()["drifted_markers"])
        conv.record_marker_status("IMPL-002", fixture.STATUS_STALE)
        self.assertIn("IMPL-002", conv.inspect_state()["stale_markers"])

    def test_conversation_replay_reconstructs_resolved_state(self):
        conv = conversation_log.ConversationLog()
        conv.apply_change(fixture.build_change_events()[0])
        conv.record_marker_status("IMPL-002", fixture.STATUS_STALE)

        replayed = conversation_log.replay(conv.to_events())
        self.assertEqual(
            replayed["facts"]["REQ-002"]["acceptance_criteria"],
            ["相同输入两次序列化得到相同字节", "结果可解析回等价结构"],
        )
        self.assertEqual(replayed["markers"]["IMPL-002"]["status"], fixture.STATUS_STALE)
        self.assertEqual(replayed["dangling_corrections"], [])

    def test_conversation_keeps_full_event_trace(self):
        conv = conversation_log.ConversationLog()
        conv.apply_change(fixture.build_change_events()[0])
        conv.record_marker_status("IMPL-002", fixture.STATUS_STALE)

        event_types = [e["type"] for e in conv.to_events()]
        # 完整事件轨迹保留 change / fact_correct / marker_correct，可回溯每一步。
        self.assertIn(conversation_log.EVENT_CHANGE, event_types)
        self.assertIn(conversation_log.EVENT_FACT_CORRECT, event_types)
        self.assertIn(conversation_log.EVENT_MARKER_CORRECT, event_types)
        self.assertEqual(
            {m["id"]: m["status"] for m in conv.markers_view()}["IMPL-002"],
            fixture.STATUS_STALE,
        )


if __name__ == "__main__":
    unittest.main()
