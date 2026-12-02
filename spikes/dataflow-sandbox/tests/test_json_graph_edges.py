"""json_graph 关系边行为的单元测试。

覆盖四条可复核假设：
1. 事实修改后的关系传播（modifies / affects 显式边、synced -> stale 自动传播）；
2. 重复更新幂等（不重复加边、不重复建节点、不重复传播）；
3. 未知引用错误（需求或标记 id 不存在时记入 missing_relations，不崩溃、不静默跳过）；
4. 需要显式编辑的对象数（explicit_edit_count 口径：过期标记 + 未知引用各计 1）。
"""

import sys
import unittest
from pathlib import Path

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 json_graph 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import json_graph  # noqa: E402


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


class RelationshipPropagationTests(unittest.TestCase):
    """验证修改事实后，modifies / affects 显式关系被建立并自动传播到受影响标记。"""

    def test_apply_change_creates_modifies_edge_to_requirement(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change())

        modifies = [
            r
            for r in graph.relations_view()
            if r["type"] == json_graph.REL_MODIFIES and r["from"] == "CHG-EDGE"
        ]
        self.assertEqual(
            modifies, [{"type": json_graph.REL_MODIFIES, "from": "CHG-EDGE", "to": "REQ-001"}]
        )

    def test_apply_change_creates_affects_edge_to_each_related_marker(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change(related_marker_ids=("IMPL-001", "IMPL-002")))

        affects = [
            r
            for r in graph.relations_view()
            if r["type"] == json_graph.REL_AFFECTS and r["from"] == "CHG-EDGE"
        ]
        self.assertEqual(
            affects,
            [
                {"type": json_graph.REL_AFFECTS, "from": "CHG-EDGE", "to": "IMPL-001"},
                {"type": json_graph.REL_AFFECTS, "from": "CHG-EDGE", "to": "IMPL-002"},
            ],
        )

    def test_propagation_only_touches_related_markers(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change(related_marker_ids=("IMPL-001",)))

        markers = {node["id"]: node for node in graph.markers_view()}
        self.assertEqual(markers["IMPL-001"]["status"], fixture.STATUS_STALE)
        # 未关联的同步标记 IMPL-002 保持 synced，不被误传播
        self.assertEqual(markers["IMPL-002"]["status"], fixture.STATUS_SYNCED)

    def test_propagation_marks_all_related_synced_markers_stale(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(_change(related_marker_ids=("IMPL-001", "IMPL-002")))
        self.assertEqual(sorted(trace["propagated"]), ["IMPL-001", "IMPL-002"])

    def test_applying_recorded_change_adds_no_duplicate_edges(self):
        # build_graph 已为 CHG-001 建立 modifies/affects 各一条；再次应用同一事件
        # 不应重复加边。
        graph = json_graph.JsonGraph()
        graph.apply_change(fixture.build_change_events()[0])

        relations = graph.relations_view()
        modifies = [
            r for r in relations if r["type"] == json_graph.REL_MODIFIES and r["from"] == "CHG-001"
        ]
        affects = [
            r for r in relations if r["type"] == json_graph.REL_AFFECTS and r["from"] == "CHG-001"
        ]
        self.assertEqual(len(modifies), 1)
        self.assertEqual(len(affects), 1)

    def test_applying_recorded_change_resolves_deliberate_drift(self):
        graph = json_graph.JsonGraph()
        self.assertIn("IMPL-002", graph.inspect_state()["drifted_markers"])

        graph.apply_change(fixture.build_change_events()[0])

        result = graph.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])


class RepeatedUpdateIdempotencyTests(unittest.TestCase):
    """验证重复应用同一修改不产生重复边、重复节点或重复传播。"""

    def test_repeated_apply_does_not_duplicate_relations(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change())
        graph.apply_change(_change())

        relations = graph.relations_view()
        modifies = [
            r for r in relations if r["type"] == json_graph.REL_MODIFIES and r["from"] == "CHG-EDGE"
        ]
        affects = [
            r for r in relations if r["type"] == json_graph.REL_AFFECTS and r["from"] == "CHG-EDGE"
        ]
        self.assertEqual(len(modifies), 1)
        self.assertEqual(len(affects), 1)

    def test_repeated_apply_keeps_single_change_node(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change())
        graph.apply_change(_change())

        change_nodes = [n for n in graph.changes_view() if n["id"] == "CHG-EDGE"]
        self.assertEqual(len(change_nodes), 1)

    def test_repeated_apply_does_not_repropagate(self):
        graph = json_graph.JsonGraph()
        first = graph.apply_change(_change())
        second = graph.apply_change(_change())

        self.assertIn("IMPL-001", first["propagated"])
        self.assertEqual(second["propagated"], [])

    def test_repeated_acceptance_criteria_split_is_idempotent(self):
        graph = json_graph.JsonGraph()
        event = _change(field="acceptance_criteria", new_value="甲；乙")
        graph.apply_change(event)
        graph.apply_change(event)

        facts = {node["id"]: node for node in graph.requirements_view()}
        self.assertEqual(facts["REQ-001"]["acceptance_criteria"], ["甲", "乙"])


class UnknownReferenceErrorTests(unittest.TestCase):
    """验证引用不存在的需求或标记时被显式报告，不崩溃、不静默跳过。"""

    def test_unknown_requirement_is_reported_and_not_applied(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(_change(requirement_id="REQ-999"))

        self.assertFalse(trace["updated"])
        self.assertIn("REQ-999", trace["missing_relations"])
        # 未知需求不应建立 modifies 边
        modifies = [
            r
            for r in graph.relations_view()
            if r["type"] == json_graph.REL_MODIFIES and r["from"] == "CHG-EDGE"
        ]
        self.assertEqual(modifies, [])

    def test_unknown_marker_is_reported_but_fact_still_updated(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(_change(related_marker_ids=("IMPL-999",)))

        self.assertTrue(trace["updated"])
        self.assertIn("IMPL-999", trace["missing_relations"])
        self.assertEqual(trace["propagated"], [])
        facts = {node["id"]: node for node in graph.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_unknown_references_do_not_crash(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change(requirement_id="REQ-999"))
        graph.apply_change(_change(related_marker_ids=("IMPL-999",)))
        # 正常检查仍可用，且不因悬空引用抛异常
        self.assertIsInstance(graph.inspect_state()["missing_relations"], list)

    def test_dangling_affects_edge_is_surfaced_by_inspect_state(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change(related_marker_ids=("IMPL-999",)))
        self.assertIn("IMPL-999", graph.inspect_state()["missing_relations"])

    def test_inspect_state_reports_reference_to_removed_node(self):
        raw = json_graph.JsonGraph().to_dict()
        del raw["nodes"]["IMPL-002"]
        result = json_graph.JsonGraph(raw).inspect_state()
        self.assertIn("IMPL-002", result["missing_relations"])


class ExplicitEditCountTests(unittest.TestCase):
    """验证 explicit_edit_count 口径：过期标记 + 未知引用各计 1，事实字段不计入。"""

    def test_single_synced_marker_counts_one(self):
        trace = json_graph.JsonGraph().apply_change(_change())
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_two_synced_markers_count_two(self):
        trace = json_graph.JsonGraph().apply_change(
            _change(related_marker_ids=("IMPL-001", "IMPL-002"))
        )
        self.assertEqual(trace["explicit_edit_count"], 2)

    def test_known_and_unknown_marker_count_two(self):
        trace = json_graph.JsonGraph().apply_change(
            _change(related_marker_ids=("IMPL-001", "IMPL-999"))
        )
        self.assertEqual(trace["explicit_edit_count"], 2)

    def test_unknown_requirement_counts_one(self):
        trace = json_graph.JsonGraph().apply_change(_change(requirement_id="REQ-999"))
        self.assertEqual(trace["explicit_edit_count"], 1)

    def test_no_related_markers_counts_zero(self):
        trace = json_graph.JsonGraph().apply_change(_change(related_marker_ids=()))
        self.assertTrue(trace["updated"])
        self.assertEqual(trace["explicit_edit_count"], 0)

    def test_idempotent_reapply_counts_zero(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(_change())
        second = graph.apply_change(_change())
        self.assertEqual(second["explicit_edit_count"], 0)


if __name__ == "__main__":
    unittest.main()
