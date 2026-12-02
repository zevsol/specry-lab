"""json_graph.py 的单元测试：节点/关系构建、只读视图、变更传播与漂移探针。"""

import json
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

# 让测试无论从哪里运行都能 import 到同目录上一级的 fixture 与 json_graph 模块。
_DATAFLOW_LAB = Path(__file__).resolve().parents[1]
if str(_DATAFLOW_LAB) not in sys.path:
    sys.path.insert(0, str(_DATAFLOW_LAB))

import fixture  # noqa: E402
import json_graph  # noqa: E402


class GraphConstructionTests(unittest.TestCase):
    """验证由共同 fixture 构建出的节点与关系完整、可序列化且确定。"""

    def test_build_creates_nodes_for_all_entities(self):
        graph = json_graph.build_graph()
        nodes = graph["nodes"]

        self.assertIn("REQ-001", nodes)
        self.assertIn("REQ-002", nodes)
        self.assertIn("REQ-003", nodes)
        self.assertIn("IMPL-001", nodes)
        self.assertIn("IMPL-002", nodes)
        self.assertIn("IMPL-003", nodes)
        self.assertIn("CHG-001", nodes)
        self.assertIn("CONFLICT-001", nodes)

        self.assertEqual(nodes["REQ-001"]["type"], json_graph.NODE_REQUIREMENT)
        self.assertEqual(nodes["IMPL-002"]["type"], json_graph.NODE_MARKER)
        self.assertEqual(nodes["CHG-001"]["type"], json_graph.NODE_CHANGE)
        self.assertEqual(nodes["CONFLICT-001"]["type"], json_graph.NODE_CONFLICT)

    def test_build_creates_expected_relations(self):
        relations = json_graph.build_graph()["relations"]
        implements = [r for r in relations if r["type"] == json_graph.REL_IMPLEMENTS]
        modifies = [r for r in relations if r["type"] == json_graph.REL_MODIFIES]
        affects = [r for r in relations if r["type"] == json_graph.REL_AFFECTS]
        flags = [r for r in relations if r["type"] == json_graph.REL_FLAGS]

        self.assertEqual(len(implements), 3)
        self.assertEqual(len(modifies), 1)
        self.assertEqual(len(affects), 1)
        self.assertEqual(len(flags), 1)
        self.assertIn(
            {"type": json_graph.REL_AFFECTS, "from": "CHG-001", "to": "IMPL-002"},
            affects,
        )

    def test_graph_is_json_serializable_and_round_trips(self):
        payload = json.loads(json_graph.JsonGraph().serialize())
        self.assertEqual(payload["version"], fixture.FIXTURE_VERSION)
        self.assertIn("nodes", payload)
        self.assertIn("relations", payload)
        self.assertIsInstance(payload["nodes"], dict)
        self.assertIsInstance(payload["relations"], list)

    def test_build_is_deterministic(self):
        self.assertEqual(json_graph.build_graph(), json_graph.build_graph())

    def test_default_graph_uses_common_fixture(self):
        graph = json_graph.JsonGraph()
        self.assertEqual(graph.to_dict()["version"], fixture.FIXTURE_VERSION)
        self.assertEqual(len(graph.requirements_view()), 3)


class ReadOnlyViewTests(unittest.TestCase):
    """验证视图是自动投影且为只读深拷贝。"""

    def test_requirements_view_lists_all_requirements(self):
        view = json_graph.JsonGraph().requirements_view()
        self.assertEqual({node["id"] for node in view}, {"REQ-001", "REQ-002", "REQ-003"})

    def test_markers_view_lists_all_markers(self):
        view = json_graph.JsonGraph().markers_view()
        self.assertEqual({node["id"] for node in view}, {"IMPL-001", "IMPL-002", "IMPL-003"})

    def test_changes_and_conflicts_views(self):
        graph = json_graph.JsonGraph()
        self.assertEqual([node["id"] for node in graph.changes_view()], ["CHG-001"])
        self.assertEqual([node["id"] for node in graph.conflicts_view()], ["CONFLICT-001"])

    def test_views_are_deep_copies_not_live_references(self):
        graph = json_graph.JsonGraph()
        before = graph.serialize()

        view = graph.requirements_view()
        view[0]["title"] = "被篡改"
        view[0]["acceptance_criteria"].append("额外标准")

        relations = graph.relations_view()
        relations.clear()

        state = graph.state_view()
        state[0]["markers"].append({"id": "FAKE", "status": "synced"})

        self.assertEqual(graph.serialize(), before)

    def test_state_view_projects_markers_per_requirement(self):
        view = json_graph.JsonGraph().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertIn("REQ-002", by_id)

        marker_ids = {m["id"] for m in by_id["REQ-002"]["markers"]}
        self.assertIn("IMPL-002", marker_ids)
        impl2 = next(m for m in by_id["REQ-002"]["markers"] if m["id"] == "IMPL-002")
        # fixture 中 IMPL-002 刻意保持 synced，漂移由 inspect_state 暴露
        self.assertEqual(impl2["status"], fixture.STATUS_SYNCED)

    def test_state_view_includes_acceptance_criteria(self):
        view = json_graph.JsonGraph().state_view()
        by_id = {item["requirement_id"]: item for item in view}
        self.assertGreater(len(by_id["REQ-001"]["acceptance_criteria"]), 0)


class ApplyChangeTests(unittest.TestCase):
    """验证写入事实与自动传播到受影响实现标记。"""

    def _change(self, **overrides):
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

    def test_apply_change_updates_fact_field(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change())
        self.assertTrue(trace["updated"])
        facts = {node["id"]: node for node in graph.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_apply_change_propagates_synced_marker_to_stale(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change())
        self.assertIn("IMPL-001", trace["propagated"])
        markers = {node["id"]: node for node in graph.markers_view()}
        self.assertEqual(markers["IMPL-001"]["status"], fixture.STATUS_STALE)

    def test_apply_change_returns_structured_trace(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change())
        self.assertEqual(trace["event_id"], "CHG-002")
        self.assertEqual(trace["requirement_id"], "REQ-001")
        self.assertEqual(trace["field"], "description")
        self.assertIsInstance(trace["propagated"], list)
        self.assertIsInstance(trace["missing_relations"], list)

    def test_apply_change_missing_requirement_is_reported(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change(requirement_id="REQ-999"))
        self.assertFalse(trace["updated"])
        self.assertIn("REQ-999", trace["missing_relations"])

    def test_apply_change_missing_marker_is_reported_without_crash(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change(related_marker_ids=("IMPL-999",)))
        self.assertIn("IMPL-999", trace["missing_relations"])
        self.assertEqual(trace["propagated"], [])
        # 事实仍应被更新
        facts = {node["id"]: node for node in graph.requirements_view()}
        self.assertEqual(facts["REQ-001"]["description"], "新描述")

    def test_apply_change_is_idempotent_for_repeated_event(self):
        graph = json_graph.JsonGraph()
        first = graph.apply_change(self._change())
        second = graph.apply_change(self._change())

        self.assertIn("IMPL-001", first["propagated"])
        self.assertEqual(second["propagated"], [])

        change_nodes = [n for n in graph.changes_view() if n["id"] == "CHG-002"]
        self.assertEqual(len(change_nodes), 1)
        affects = [
            r
            for r in graph.relations_view()
            if r["type"] == json_graph.REL_AFFECTS and r["from"] == "CHG-002"
        ]
        self.assertEqual(len(affects), 1)

    def test_apply_change_accepts_dict_event(self):
        graph = json_graph.JsonGraph()
        trace = graph.apply_change(self._change().as_dict())
        self.assertTrue(trace["updated"])

    def test_apply_change_splits_acceptance_criteria(self):
        graph = json_graph.JsonGraph()
        graph.apply_change(
            self._change(field="acceptance_criteria", new_value="甲；乙")
        )
        facts = {node["id"]: node for node in graph.requirements_view()}
        self.assertEqual(facts["REQ-001"]["acceptance_criteria"], ["甲", "乙"])


class InspectStateTests(unittest.TestCase):
    """验证漂移探针暴露 fixture 的刻意不一致与缺失关系。"""

    def test_inspect_detects_deliberate_drift(self):
        result = json_graph.JsonGraph().inspect_state()
        self.assertIn("IMPL-002", result["drifted_markers"])

    def test_inspect_reports_missing_markers(self):
        result = json_graph.JsonGraph().inspect_state()
        self.assertIn("IMPL-003", result["missing_markers"])

    def test_inspect_reports_conflicts_needing_confirmation(self):
        result = json_graph.JsonGraph().inspect_state()
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertEqual(
            result["conflicts"][0]["resolution"], fixture.RESOLUTION_NEEDS_CONFIRMATION
        )

    def test_inspect_reports_requirement_ids(self):
        result = json_graph.JsonGraph().inspect_state()
        self.assertEqual(set(result["requirements"]), {"REQ-001", "REQ-002", "REQ-003"})

    def test_applying_recorded_change_resolves_drift(self):
        graph = json_graph.JsonGraph()
        self.assertIn("IMPL-002", graph.inspect_state()["drifted_markers"])

        trace = graph.apply_change(fixture.build_change_events()[0])
        self.assertIn("IMPL-002", trace["propagated"])

        result = graph.inspect_state()
        self.assertNotIn("IMPL-002", result["drifted_markers"])
        self.assertIn("IMPL-002", result["stale_markers"])

    def test_inspect_detects_missing_relations_after_node_removal(self):
        graph = json_graph.JsonGraph()
        raw = graph.to_dict()
        del raw["nodes"]["IMPL-002"]
        result = json_graph.JsonGraph(raw).inspect_state()
        self.assertIn("IMPL-002", result["missing_relations"])


class DeterminismTests(unittest.TestCase):
    """验证序列化稳定、同输入同输出。"""

    def test_serialize_is_stable(self):
        graph = json_graph.JsonGraph()
        self.assertEqual(graph.serialize(), graph.serialize())

    def test_same_change_yields_same_result(self):
        def run():
            graph = json_graph.JsonGraph()
            event = fixture.ChangeEvent(
                id="CHG-002",
                requirement_id="REQ-001",
                field="description",
                old_value="旧",
                new_value="新",
                related_marker_ids=("IMPL-001",),
            )
            graph.apply_change(event)
            return graph.serialize()

        self.assertEqual(run(), run())


class NoNetworkTests(unittest.TestCase):
    """验证 json_graph 源码与运行均不引入网络依赖。"""

    def test_source_has_no_network_imports(self):
        source = Path(json_graph.__file__).read_text(encoding="utf-8")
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
            raise AssertionError("网络访问被禁止：json_graph 不应打开 socket")

        graph = json_graph.JsonGraph()
        with mock.patch.object(socket, "socket", side_effect=_boom):
            graph.serialize()
            graph.state_view()
            graph.inspect_state()
            graph.apply_change(fixture.build_change_events()[0])


if __name__ == "__main__":
    unittest.main()
