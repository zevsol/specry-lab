"""markdown_hybrid.py 的单元测试：渲染/解析、只读视图、变更写入、人工维护与漂移探针。"""

import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 markdown_hybrid 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import markdown_hybrid  # noqa: E402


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


class RenderAndParseTests(unittest.TestCase):
    """验证共同 fixture 被表达为普通文本 + 局部结构化标记，且可解析回等价结构。"""

    def test_document_contains_plain_text_and_local_markers(self):
        doc = markdown_hybrid.render()
        # 普通文本层
        self.assertIn("## REQ-001 事实来源可追溯", doc)
        self.assertIn("系统应记录每条需求事实的来源与更新时间", doc)
        self.assertIn("- 每条事实都带有来源标签", doc)
        # 局部结构化标记层
        self.assertIn('<!-- specry:version fixture-2026.12.02 -->', doc)
        self.assertIn('<!-- specry:requirement id="REQ-001"', doc)
        self.assertIn('<!-- specry:marker id="IMPL-002"', doc)
        self.assertIn('<!-- specry:change id="CHG-001"', doc)
        self.assertIn('<!-- specry:conflict id="CONFLICT-001"', doc)

    def test_render_is_deterministic(self):
        self.assertEqual(markdown_hybrid.render(), markdown_hybrid.render())

    def test_parse_round_trips_fixture_facts(self):
        data = markdown_hybrid.parse(markdown_hybrid.render())
        bundle = fixture.build_fixture_bundle()

        self.assertEqual(data["version"], fixture.FIXTURE_VERSION)
        self.assertEqual(
            [r["id"] for r in data["requirements"]], ["REQ-001", "REQ-002", "REQ-003"]
        )
        fact_by_id = {fact.id: fact for fact in bundle["requirement_facts"]}
        for req in data["requirements"]:
            self.assertEqual(req["title"], fact_by_id[req["id"]].title)
            self.assertEqual(req["description"], fact_by_id[req["id"]].description)
            self.assertEqual(
                req["acceptance_criteria"],
                list(fact_by_id[req["id"]].acceptance_criteria),
            )

    def test_parse_round_trips_markers_changes_conflicts(self):
        data = markdown_hybrid.parse(markdown_hybrid.render())

        self.assertEqual({m["id"] for m in data["markers"]}, {"IMPL-001", "IMPL-002", "IMPL-003"})
        impl2 = next(m for m in data["markers"] if m["id"] == "IMPL-002")
        self.assertEqual(impl2["status"], fixture.STATUS_SYNCED)
        self.assertEqual(impl2["requirement_id"], "REQ-002")

        self.assertEqual(len(data["changes"]), 1)
        self.assertEqual(data["changes"][0]["id"], "CHG-001")
        self.assertEqual(data["changes"][0]["related_marker_ids"], ["IMPL-002"])

        self.assertEqual(len(data["conflicts"]), 1)
        self.assertEqual(
            data["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_serialize_then_parse_round_trips(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        parsed = markdown_hybrid.parse(hybrid.serialize())
        self.assertEqual(parsed["version"], fixture.FIXTURE_VERSION)
        self.assertEqual(len(parsed["requirements"]), 3)


class ViewTests(unittest.TestCase):
    """验证视图是自动投影且为只读深拷贝。"""

    def test_requirements_view_lists_all_requirements(self):
        view = markdown_hybrid.MarkdownHybrid().requirements_view()
        self.assertEqual({r["id"] for r in view}, {"REQ-001", "REQ-002", "REQ-003"})

    def test_markers_view_lists_all_markers(self):
        view = markdown_hybrid.MarkdownHybrid().markers_view()
        self.assertEqual({m["id"] for m in view}, {"IMPL-001", "IMPL-002", "IMPL-003"})

    def test_changes_and_conflicts_views(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        self.assertEqual([c["id"] for c in hybrid.changes_view()], ["CHG-001"])
        self.assertEqual([c["id"] for c in hybrid.conflicts_view()], ["CONFLICT-001"])

    def test_views_are_deep_copies_not_live_references(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        before = hybrid.serialize()

        requirements = hybrid.requirements_view()
        requirements[0]["title"] = "被篡改"
        requirements[0]["acceptance_criteria"].append("额外标准")

        markers = hybrid.markers_view()
        markers[0]["status"] = "missing"

        state = hybrid.state_view()
        state[0]["markers"].append({"id": "FAKE", "status": "synced"})

        self.assertEqual(hybrid.serialize(), before)

    def test_state_view_projects_markers_per_requirement(self):
        view = markdown_hybrid.MarkdownHybrid().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertIn("REQ-002", by_id)

        marker_ids = {m["id"] for m in by_id["REQ-002"]["markers"]}
        self.assertIn("IMPL-002", marker_ids)
        impl2 = next(m for m in by_id["REQ-002"]["markers"] if m["id"] == "IMPL-002")
        # fixture 中 IMPL-002 刻意保持 synced，漂移由 inspect_state 暴露
        self.assertEqual(impl2["status"], fixture.STATUS_SYNCED)

    def test_state_view_includes_acceptance_criteria(self):
        view = markdown_hybrid.MarkdownHybrid().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertGreater(len(by_id["REQ-001"]["acceptance_criteria"]), 0)


class ApplyChangeTests(unittest.TestCase):
    """验证写入事实、记录变更，以及不自动传播（需人工维护）的关键差异。"""

    def test_apply_change_updates_fact_field(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change())
        self.assertTrue(trace["updated"])
        facts = {r["id"]: r for r in hybrid.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")
        self.assertIn("新描述", hybrid.serialize())

    def test_apply_change_records_change_event(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        hybrid.apply_change(_change())
        change_ids = {c["id"] for c in hybrid.changes_view()}
        self.assertIn("CHG-002", change_ids)
        self.assertIn('<!-- specry:change id="CHG-002"', hybrid.serialize())

    def test_apply_change_does_not_auto_propagate_to_marker(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change())
        # 关键差异：markdown 方案不自动传播，标记仍为 synced，需人工维护。
        markers = {m["id"]: m for m in hybrid.markers_view()}
        self.assertEqual(markers["IMPL-001"]["status"], fixture.STATUS_SYNCED)
        self.assertIn("IMPL-001", trace["manual_edits_required"])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_apply_change_returns_structured_trace(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change())
        self.assertEqual(trace["event_id"], "CHG-002")
        self.assertEqual(trace["requirement_id"], "REQ-001")
        self.assertEqual(trace["field"], "description")
        self.assertIsInstance(trace["manual_edits_required"], list)
        self.assertIsInstance(trace["missing_relations"], list)

    def test_apply_change_missing_requirement_is_reported(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change(requirement_id="REQ-999"))
        self.assertFalse(trace["updated"])
        self.assertIn("REQ-999", trace["missing_relations"])
        self.assertEqual(trace["manual_edits_required"], [])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_apply_change_missing_marker_is_reported_without_crash(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertTrue(trace["updated"])
        self.assertIn("IMPL-999", trace["missing_relations"])
        self.assertEqual(trace["manual_edits_required"], [])
        facts = {r["id"]: r for r in hybrid.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_apply_change_accepts_dict_event(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change().as_dict())
        self.assertTrue(trace["updated"])

    def test_apply_change_splits_acceptance_criteria(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        hybrid.apply_change(_change(field="acceptance_criteria", new_value="甲；乙"))
        facts = {r["id"]: r for r in hybrid.requirements_view()}
        self.assertEqual(facts["REQ-001"]["acceptance_criteria"], ["甲", "乙"])

    def test_repeated_event_is_idempotent(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        first = hybrid.apply_change(_change())
        first_doc = hybrid.serialize()
        second = hybrid.apply_change(_change())

        change_nodes = [c for c in hybrid.changes_view() if c["id"] == "CHG-002"]
        self.assertEqual(len(change_nodes), 1)
        self.assertEqual(second["explicit_edit_count"], first["explicit_edit_count"])
        # 文档保持确定，不因重复事件增长
        self.assertEqual(hybrid.serialize(), first_doc)


class ManualMaintenanceTests(unittest.TestCase):
    """验证 markdown 方案的人工维护步骤：改标记状态以消除漂移。"""

    def test_update_marker_status_changes_status(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.update_marker_status("IMPL-002", fixture.STATUS_STALE)
        self.assertTrue(trace["updated"])
        self.assertEqual(trace["old_status"], fixture.STATUS_SYNCED)
        markers = {m["id"]: m for m in hybrid.markers_view()}
        self.assertEqual(markers["IMPL-002"]["status"], fixture.STATUS_STALE)

    def test_update_unknown_marker_reports_failure(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.update_marker_status("IMPL-999", fixture.STATUS_STALE)
        self.assertFalse(trace["updated"])
        self.assertIsNone(trace["old_status"])

    def test_manual_update_resolves_recorded_change_drift(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        self.assertIn("IMPL-002", hybrid.inspect_state()["drifted_markers"])

        trace = hybrid.apply_change(fixture.build_change_events()[0])
        self.assertIn("IMPL-002", trace["manual_edits_required"])
        # 不自动传播：应用变更后漂移仍在
        self.assertIn("IMPL-002", hybrid.inspect_state()["drifted_markers"])

        hybrid.update_marker_status("IMPL-002", fixture.STATUS_STALE)
        result = hybrid.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])


class InspectStateTests(unittest.TestCase):
    """验证漂移探针暴露 fixture 的刻意不一致与缺失关系。"""

    def test_inspect_detects_deliberate_drift(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        self.assertIn("IMPL-002", result["drifted_markers"])

    def test_inspect_reports_missing_markers(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        self.assertIn("IMPL-003", result["missing_markers"])

    def test_inspect_reports_conflicts_needing_confirmation(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(
            result["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_inspect_reports_requirement_ids(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        self.assertEqual(set(result["requirements"]), {"REQ-001", "REQ-002", "REQ-003"})

    def test_inspect_surfaces_dangling_marker_reference(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        hybrid.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertIn("IMPL-999", hybrid.inspect_state()["missing_relations"])

    def test_inspect_detects_marker_referencing_missing_requirement(self):
        doc = markdown_hybrid.render()
        doc += '\n<!-- specry:marker id="IMPL-999" requirement_id="REQ-999" status="synced" -->\n'
        hybrid = markdown_hybrid.MarkdownHybrid(doc)
        self.assertIn("REQ-999", hybrid.inspect_state()["missing_relations"])


class DeterminismTests(unittest.TestCase):
    """验证序列化稳定、同输入同输出。"""

    def test_serialize_is_stable(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        self.assertEqual(hybrid.serialize(), hybrid.serialize())

    def test_same_change_yields_same_result(self):
        def run():
            hybrid = markdown_hybrid.MarkdownHybrid()
            event = fixture.ChangeEvent(
                id="CHG-002",
                requirement_id="REQ-001",
                field="description",
                old_value="旧",
                new_value="新",
                related_marker_ids=("IMPL-001",),
            )
            hybrid.apply_change(event)
            return hybrid.serialize()

        self.assertEqual(run(), run())


class NoNetworkTests(unittest.TestCase):
    """验证 markdown_hybrid 源码与运行均不引入网络依赖。"""

    def test_source_has_no_network_imports(self):
        source = Path(markdown_hybrid.__file__).read_text(encoding="utf-8")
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
            raise AssertionError("网络访问被禁止：markdown_hybrid 不应打开 socket")

        hybrid = markdown_hybrid.MarkdownHybrid()
        with mock.patch.object(socket, "socket", side_effect=_boom):
            hybrid.serialize()
            hybrid.state_view()
            hybrid.inspect_state()
            hybrid.apply_change(fixture.build_change_events()[0])


if __name__ == "__main__":
    unittest.main()
