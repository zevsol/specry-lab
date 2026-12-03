"""验证画布节点/边 JSON 以及选择节点、展开关联的确定性模拟事件。"""

import json
import socket
import sys
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import canvas_flow  # noqa: E402
import scenario  # noqa: E402


def _event(session, kind):
    return next(event for event in session["events"] if event["kind"] == kind)


class CanvasGraphTests(unittest.TestCase):
    def test_graph_contains_requirement_and_all_shared_related_nodes(self):
        graph = canvas_flow.build_graph()
        requirement = scenario.build_requirement()
        related_nodes = scenario.build_related_nodes()

        self.assertEqual(
            [node["id"] for node in graph["nodes"]],
            [requirement.id] + [node.id for node in related_nodes],
        )
        root = graph["nodes"][0]
        self.assertEqual(root["title"], requirement.title)
        self.assertEqual(root["kind"], scenario.NODE_KIND_REQUIREMENT)
        self.assertEqual(
            root["acceptance_criteria"], list(requirement.acceptance_criteria)
        )

    def test_edges_preserve_shared_relationships_and_valid_endpoints(self):
        graph = canvas_flow.build_graph()
        requirement = scenario.build_requirement()
        related_nodes = scenario.build_related_nodes()
        node_ids = {node["id"] for node in graph["nodes"]}

        self.assertEqual(len(graph["edges"]), len(related_nodes))
        for edge, related in zip(graph["edges"], related_nodes):
            self.assertEqual(edge["source"], related.id)
            self.assertEqual(edge["target"], requirement.id)
            self.assertEqual(edge["relationship"], related.relationship)
            self.assertIn(edge["source"], node_ids)
            self.assertIn(edge["target"], node_ids)

    def test_replaceable_scenario_flows_into_node_json(self):
        bundle = scenario.build_scenario_bundle()
        bundle["requirement"] = replace(
            bundle["requirement"], title="可替换的画布节点标题"
        )

        payload = json.loads(canvas_flow.serialize(bundle))

        self.assertEqual(payload["nodes"][0]["title"], "可替换的画布节点标题")
        selected = _event(payload, canvas_flow.EVENT_NODE_SELECTED)
        self.assertEqual(selected["node"]["title"], "可替换的画布节点标题")


class CanvasEventTests(unittest.TestCase):
    def test_events_are_ordered_and_mark_user_and_system_actions(self):
        events = canvas_flow.build_events()

        self.assertEqual(
            [event["event"] for event in events], list(range(1, 7))
        )
        self.assertEqual(
            [event["kind"] for event in events],
            [
                canvas_flow.EVENT_GRAPH_RENDERED,
                canvas_flow.EVENT_SELECT_NODE,
                canvas_flow.EVENT_NODE_SELECTED,
                canvas_flow.EVENT_EXPAND_RELATIONSHIPS,
                canvas_flow.EVENT_RELATIONSHIPS_EXPANDED,
                canvas_flow.EVENT_END,
            ],
        )
        self.assertEqual(
            [event["actor"] for event in events],
            [
                canvas_flow.ACTOR_SYSTEM,
                canvas_flow.ACTOR_USER,
                canvas_flow.ACTOR_SYSTEM,
                canvas_flow.ACTOR_USER,
                canvas_flow.ACTOR_SYSTEM,
                canvas_flow.ACTOR_SYSTEM,
            ],
        )

    def test_selection_targets_the_shared_requirement_node(self):
        session = canvas_flow.run()
        selection = _event(session, canvas_flow.EVENT_SELECT_NODE)
        selected = _event(session, canvas_flow.EVENT_NODE_SELECTED)

        self.assertEqual(session["selected_node_id"], scenario.build_requirement().id)
        self.assertEqual(selection["node_id"], session["selected_node_id"])
        self.assertEqual(selected["node"]["id"], session["selected_node_id"])

    def test_expansion_returns_direct_edges_and_related_node_details(self):
        session = canvas_flow.run()
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)
        related_nodes = scenario.build_related_nodes()

        self.assertEqual(expansion["node_id"], session["selected_node_id"])
        self.assertEqual(
            expansion["related_node_ids"], [node.id for node in related_nodes]
        )
        self.assertEqual(
            expansion["edge_ids"], [edge["id"] for edge in session["edges"]]
        )
        self.assertEqual(expansion["edges"], session["edges"])
        self.assertEqual(
            [node["id"] for node in expansion["related_nodes"]],
            expansion["related_node_ids"],
        )

    def test_selecting_a_related_node_expands_only_its_direct_relationship(self):
        session = canvas_flow.run(selected_node_id="NODE-CANVAS")
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)

        self.assertEqual(session["selected_node_id"], "NODE-CANVAS")
        self.assertEqual(expansion["edge_ids"], ["EDGE-NODE-CANVAS"])
        self.assertEqual(
            expansion["related_node_ids"], [scenario.build_requirement().id]
        )
        self.assertEqual(session["expanded_node_ids"], ["REQ-UX-001"])

    def test_expansion_does_not_confirm_pending_branch_or_hide_risk(self):
        session = canvas_flow.run()
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)
        confirmation = scenario.build_confirmation_branch()
        risk = scenario.build_risk_signal()

        self.assertEqual(session["confirmation_id"], confirmation.id)
        self.assertEqual(session["resolution"], scenario.CONFIRMATION_NEEDS_DECISION)
        self.assertEqual(expansion["resolution"], confirmation.resolution)
        self.assertEqual(session["uncertain"], [risk.id])
        self.assertEqual(expansion["uncertain"], [risk.id])
        self.assertEqual(session["end_state"], canvas_flow.END_STATE_EXPANDED)


class CanvasSessionTests(unittest.TestCase):
    def test_cross_check_all_true(self):
        checks = canvas_flow.cross_check()

        self.assertTrue(checks)
        for name, passed in checks.items():
            self.assertTrue(passed, f"cross_check[{name!r}] 未命中")

    def test_session_and_serialization_are_deterministic(self):
        self.assertEqual(canvas_flow.build_graph(), canvas_flow.build_graph())
        self.assertEqual(canvas_flow.build_events(), canvas_flow.build_events())
        self.assertEqual(canvas_flow.run(), canvas_flow.run())
        self.assertEqual(canvas_flow.serialize(), canvas_flow.serialize())

    def test_serialization_round_trips_nodes_edges_and_events_to_json(self):
        payload = json.loads(canvas_flow.serialize())

        self.assertEqual(payload["form"], canvas_flow.FORM_CANVAS)
        self.assertEqual(len(payload["nodes"]), 5)
        self.assertEqual(len(payload["edges"]), 4)
        self.assertEqual(len(payload["events"]), 6)
        self.assertEqual(payload["end_state"], canvas_flow.END_STATE_EXPANDED)

    def test_running_canvas_does_not_touch_network(self):
        def _boom(*_args, **_kwargs):
            raise AssertionError("画布 JSON 模拟不应访问网络")

        with mock.patch.object(socket, "socket", side_effect=_boom):
            self.assertEqual(len(canvas_flow.run()["events"]), 6)
            self.assertIsInstance(canvas_flow.serialize(), str)
            self.assertTrue(canvas_flow.cross_check()["related_nodes_match"])


if __name__ == "__main__":
    unittest.main()
