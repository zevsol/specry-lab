"""markdown_hybrid 关系边与人工维护行为的单元测试。

对照 ``test_json_graph_edges.py`` 的四条可复核假设，覆盖 markdown 方案的差异：

1. 缺失标记 / 未知引用：引用不存在的需求或标记时记入 ``missing_relations``，不崩溃、
   不静默跳过；
2. 重复引用幂等：同一标记在 ``related_marker_ids`` 中重复出现只计一次，重复事件不
   重复追加；
3. 手工文本与结构化标记冲突：标题（散文）与 requirement 注释（结构化标记）的 id 不
   一致时由 ``inspect_state`` 暴露，不默默覆盖；
4. 对照 JSON 方案的显式更新步骤：``explicit_edit_count`` 口径一致，但 markdown 不自动
   传播，需要额外的人工 ``update_marker_status`` 步骤。
"""

import sys
import unittest
from pathlib import Path

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture / markdown_hybrid / json_graph。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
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


class MissingMarkerTests(unittest.TestCase):
    """缺失标记 / 未知引用：被引用但不存在的需求或标记必须显式暴露。"""

    def test_apply_change_missing_marker_is_reported(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change(related_marker_ids=("IMPL-999",)))

        self.assertTrue(trace["updated"])
        self.assertEqual(trace["manual_edits_required"], [])
        self.assertEqual(trace["missing_relations"], ["IMPL-999"])

    def test_apply_change_missing_requirement_short_circuits_marker_check(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(
            _change(requirement_id="REQ-999", related_marker_ids=("IMPL-999",))
        )

        self.assertFalse(trace["updated"])
        # 需求缺失时先报需求本身、不进入标记校验，与 json 方案的 fail-fast 一致。
        self.assertEqual(trace["missing_relations"], ["REQ-999"])

    def test_dangling_marker_reference_surfaced_by_inspect_state(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        hybrid.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertIn("IMPL-999", hybrid.inspect_state()["missing_relations"])

    def test_marker_referencing_missing_requirement_is_reported(self):
        doc = markdown_hybrid.render()
        doc += '\n<!-- specry:marker id="IMPL-999" requirement_id="REQ-999" status="synced" -->\n'
        hybrid = markdown_hybrid.MarkdownHybrid(doc)
        self.assertIn("REQ-999", hybrid.inspect_state()["missing_relations"])

    def test_marker_with_missing_status_is_reported(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        # fixture 中 IMPL-003 状态为 missing（尚无实现）
        self.assertIn("IMPL-003", result["missing_markers"])

    def test_requirement_without_markers_projects_empty_list(self):
        # 需求没有任何实现标记时，状态视图给出空列表而非报错。
        doc = markdown_hybrid.render()
        doc += (
            '\n<!-- specry:requirement id="REQ-004" version="{}" -->\n'
            "## REQ-004 独立需求\n\n描述\n".format(fixture.FIXTURE_VERSION)
        )
        hybrid = markdown_hybrid.MarkdownHybrid(doc)
        view = {item["requirement_id"]: item for item in hybrid.state_view()}
        self.assertEqual(view["REQ-004"]["markers"], [])


class DuplicateReferenceTests(unittest.TestCase):
    """重复引用：同一标记重复出现只计一次，重复事件不重复追加。"""

    def test_duplicate_synced_marker_counts_once(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change(related_marker_ids=("IMPL-001", "IMPL-001")))

        self.assertEqual(trace["manual_edits_required"], ["IMPL-001"])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_duplicate_missing_marker_counts_once(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(_change(related_marker_ids=("IMPL-999", "IMPL-999")))

        self.assertEqual(trace["missing_relations"], ["IMPL-999"])
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_mixed_duplicate_and_distinct_markers(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        trace = hybrid.apply_change(
            _change(related_marker_ids=("IMPL-001", "IMPL-001", "IMPL-002"))
        )

        self.assertEqual(sorted(trace["manual_edits_required"]), ["IMPL-001", "IMPL-002"])
        self.assertEqual(trace["explicit_edit_count"], 2)

    def test_duplicate_change_event_is_idempotent(self):
        hybrid = markdown_hybrid.MarkdownHybrid()
        hybrid.apply_change(_change())
        first_doc = hybrid.serialize()
        hybrid.apply_change(_change())

        change_nodes = [c for c in hybrid.changes_view() if c["id"] == "CHG-EDGE"]
        self.assertEqual(len(change_nodes), 1)
        self.assertEqual(hybrid.serialize(), first_doc)


class TextMarkerConflictTests(unittest.TestCase):
    """手工文本与结构化标记冲突：标题 id 与注释 id 不一致时显式暴露，不默默覆盖。"""

    def test_rendered_fixture_has_no_text_marker_conflict(self):
        result = markdown_hybrid.MarkdownHybrid().inspect_state()
        self.assertEqual(result["text_marker_conflicts"], [])

    def test_heading_id_mismatch_is_reported(self):
        doc = markdown_hybrid.render().replace(
            "## REQ-001 事实来源可追溯", "## REQ-002 事实来源可追溯"
        )
        result = markdown_hybrid.MarkdownHybrid(doc).inspect_state()
        self.assertIn(
            {"requirement_id": "REQ-001", "heading_id": "REQ-002"},
            result["text_marker_conflicts"],
        )

    def test_heading_without_id_prefix_is_reported(self):
        doc = markdown_hybrid.render().replace(
            "## REQ-001 事实来源可追溯", "## 事实来源可追溯"
        )
        result = markdown_hybrid.MarkdownHybrid(doc).inspect_state()
        self.assertIn(
            {"requirement_id": "REQ-001", "heading_id": "事实来源可追溯"},
            result["text_marker_conflicts"],
        )

    def test_manual_title_edit_without_id_change_is_not_conflict(self):
        doc = markdown_hybrid.render().replace(
            "## REQ-001 事实来源可追溯", "## REQ-001 新标题"
        )
        hybrid = markdown_hybrid.MarkdownHybrid(doc)
        self.assertEqual(hybrid.inspect_state()["text_marker_conflicts"], [])
        facts = {r["id"]: r for r in hybrid.requirements_view()}
        self.assertEqual(facts["REQ-001"]["title"], "新标题")

    def test_conflict_is_not_silently_overwritten(self):
        doc = markdown_hybrid.render().replace(
            "## REQ-001 事实来源可追溯", "## REQ-002 事实来源可追溯"
        )
        hybrid = markdown_hybrid.MarkdownHybrid(doc)

        facts = {r["id"]: r for r in hybrid.requirements_view()}
        # 结构化 id 保持不变，散文标题保留未同步的 id，二者都不被自动修正。
        self.assertEqual(facts["REQ-001"]["id"], "REQ-001")
        self.assertEqual(facts["REQ-001"]["title"], "REQ-002 事实来源可追溯")
        self.assertIn(
            {"requirement_id": "REQ-001", "heading_id": "REQ-002"},
            hybrid.inspect_state()["text_marker_conflicts"],
        )


class ExplicitEditStepsVsJsonTests(unittest.TestCase):
    """对照 JSON 方案的显式更新步骤：口径一致，但机制（自动传播 vs 人工维护）不同。"""

    def test_same_change_yields_same_explicit_edit_count(self):
        event = fixture.build_change_events()[0]
        json_trace = json_graph.JsonGraph().apply_change(event)
        md_trace = markdown_hybrid.MarkdownHybrid().apply_change(event)

        self.assertEqual(json_trace["explicit_edit_count"], md_trace["explicit_edit_count"])
        self.assertEqual(json_trace["propagated"], ["IMPL-002"])
        self.assertEqual(md_trace["manual_edits_required"], ["IMPL-002"])

    def test_json_auto_propagates_markdown_keeps_synced(self):
        event = fixture.build_change_events()[0]
        json_g = json_graph.JsonGraph()
        md = markdown_hybrid.MarkdownHybrid()

        json_g.apply_change(event)
        md.apply_change(event)

        json_markers = {m["id"]: m for m in json_g.markers_view()}
        md_markers = {m["id"]: m for m in md.markers_view()}
        self.assertEqual(json_markers["IMPL-002"]["status"], fixture.STATUS_STALE)
        self.assertEqual(md_markers["IMPL-002"]["status"], fixture.STATUS_SYNCED)

    def test_markdown_needs_manual_step_to_resolve_drift(self):
        md = markdown_hybrid.MarkdownHybrid()
        event = fixture.build_change_events()[0]

        md.apply_change(event)
        # 不自动传播：应用变更后漂移仍在，需要额外的人工改状态步骤。
        self.assertIn("IMPL-002", md.inspect_state()["drifted_markers"])

        md.update_marker_status("IMPL-002", fixture.STATUS_STALE)
        result = md.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])

    def test_missing_relation_counts_parity_with_json(self):
        event = _change(related_marker_ids=("IMPL-999",))
        json_trace = json_graph.JsonGraph().apply_change(event)
        md_trace = markdown_hybrid.MarkdownHybrid().apply_change(event)

        self.assertEqual(json_trace["missing_relations"], ["IMPL-999"])
        self.assertEqual(md_trace["missing_relations"], ["IMPL-999"])
        self.assertEqual(json_trace["explicit_edit_count"], md_trace["explicit_edit_count"])

    def test_known_and_unknown_marker_count_parity(self):
        event = _change(related_marker_ids=("IMPL-001", "IMPL-999"))
        json_trace = json_graph.JsonGraph().apply_change(event)
        md_trace = markdown_hybrid.MarkdownHybrid().apply_change(event)

        self.assertEqual(json_trace["explicit_edit_count"], 2)
        self.assertEqual(md_trace["explicit_edit_count"], 2)

    def test_reapply_json_degrades_to_zero_markdown_keeps_pending_edit(self):
        # JSON 自动传播后第二次重放不再有待处理对象；markdown 不自动传播，待人工
        # 编辑保持为 1，直到人真正调用 update_marker_status。
        event = _change()

        json_g = json_graph.JsonGraph()
        json_g.apply_change(event)
        json_second = json_g.apply_change(event)

        md = markdown_hybrid.MarkdownHybrid()
        md.apply_change(event)
        md_second = md.apply_change(event)

        self.assertEqual(json_second["explicit_edit_count"], 0)
        self.assertEqual(md_second["explicit_edit_count"], 1)
        self.assertEqual(md_second["manual_edits_required"], ["IMPL-001"])


if __name__ == "__main__":
    unittest.main()
