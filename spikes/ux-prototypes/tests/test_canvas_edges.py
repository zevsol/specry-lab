"""画布边界测试：孤立节点、错误关联、未确认选择及总览与局部遮蔽。"""

import json
import sys
import unittest
from pathlib import Path

_UX_PROTOTYPES = Path(__file__).resolve().parents[1]
if str(_UX_PROTOTYPES) not in sys.path:
    sys.path.insert(0, str(_UX_PROTOTYPES))

import canvas_flow  # noqa: E402
import scenario  # noqa: E402


def _event(session, kind):
    return next(event for event in session["events"] if event["kind"] == kind)


def _graph_with_isolated_node():
    graph = canvas_flow.build_graph()
    isolated = scenario.RelatedNode(
        id="NODE-ISOLATED",
        requirement_id=scenario.build_requirement().id,
        label="尚未建立关联的视图",
        kind=scenario.NODE_KIND_UI,
        relationship="unconnected",
        status=scenario.NODE_STATUS_MISSING,
    )
    graph["nodes"].append(isolated.as_dict())
    return graph


def _graph_with_invalid_edge():
    graph = canvas_flow.build_graph()
    graph["edges"].append(
        {
            "id": "EDGE-BROKEN",
            "source": "NODE-CANVAS",
            "target": "NODE-DOES-NOT-EXIST",
            "relationship": "renders",
        }
    )
    return graph


class CanvasIsolatedNodeTests(unittest.TestCase):
    def test_overview_retains_isolated_node_without_inventing_an_edge(self):
        graph = _graph_with_isolated_node()
        session = canvas_flow.run(graph=graph, selected_node_id="NODE-ISOLATED")
        overview = _event(session, canvas_flow.EVENT_GRAPH_RENDERED)

        self.assertEqual(overview["node_count"], 6)
        self.assertEqual(overview["edge_count"], 4)
        self.assertEqual(overview["isolated_node_ids"], ["NODE-ISOLATED"])
        self.assertEqual(overview["invalid_edge_ids"], [])
        self.assertIn("NODE-ISOLATED", overview["node_ids"])
        self.assertFalse(
            any(
                "NODE-ISOLATED" in (edge["source"], edge["target"])
                for edge in session["edges"]
            )
        )

    def test_isolated_selection_expands_to_an_empty_local_neighborhood(self):
        session = canvas_flow.run(
            graph=_graph_with_isolated_node(), selected_node_id="NODE-ISOLATED"
        )
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)

        self.assertTrue(expansion["isolated"])
        self.assertEqual(expansion["edge_ids"], [])
        self.assertEqual(expansion["related_node_ids"], [])
        self.assertEqual(expansion["related_nodes"], [])
        self.assertEqual(expansion["visible_node_ids"], ["NODE-ISOLATED"])
        self.assertEqual(session["expanded_node_ids"], [])
        self.assertEqual(session["end_state"], canvas_flow.END_STATE_EXPANDED)

    def test_isolated_focus_masks_other_nodes_but_not_global_context(self):
        session = canvas_flow.run(
            graph=_graph_with_isolated_node(), selected_node_id="NODE-ISOLATED"
        )
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)

        self.assertEqual(
            expansion["hidden_node_ids"],
            [scenario.build_requirement().id]
            + [node.id for node in scenario.build_related_nodes()],
        )
        self.assertEqual(
            expansion["hidden_edge_ids"],
            [f"EDGE-{node.id}" for node in scenario.build_related_nodes()],
        )
        self.assertEqual(len(session["nodes"]), 6)
        self.assertEqual(session["uncertain"], [scenario.build_risk_signal().id])
        self.assertEqual(
            session["resolution"], scenario.CONFIRMATION_NEEDS_DECISION
        )


class CanvasInvalidAssociationTests(unittest.TestCase):
    def test_dangling_edge_stops_before_selection_or_local_expansion(self):
        session = canvas_flow.run(graph=_graph_with_invalid_edge())

        self.assertEqual(
            session["resolution"], canvas_flow.RESOLUTION_INVALID_ASSOCIATION
        )
        self.assertEqual(
            session["end_state"], canvas_flow.END_STATE_INVALID_ASSOCIATION
        )
        self.assertIsNone(session["selected_node_id"])
        self.assertEqual(session["expanded_node_ids"], [])
        self.assertEqual(
            [event["kind"] for event in session["events"]],
            [
                canvas_flow.EVENT_GRAPH_RENDERED,
                canvas_flow.EVENT_FEEDBACK,
                canvas_flow.EVENT_END,
            ],
        )

    def test_invalid_association_is_visible_without_discarding_overview(self):
        session = canvas_flow.run(graph=_graph_with_invalid_edge())
        overview = _event(session, canvas_flow.EVENT_GRAPH_RENDERED)
        feedback = _event(session, canvas_flow.EVENT_FEEDBACK)

        self.assertEqual(overview["invalid_edge_ids"], ["EDGE-BROKEN"])
        self.assertEqual(overview["node_count"], 5)
        self.assertEqual(overview["edge_count"], 5)
        self.assertEqual(
            feedback["feedback_kind"], canvas_flow.FEEDBACK_INVALID_ASSOCIATION
        )
        self.assertEqual(feedback["invalid_edge_ids"], ["EDGE-BROKEN"])
        self.assertEqual(
            feedback["invalid_edges"][0]["target"], "NODE-DOES-NOT-EXIST"
        )
        self.assertIn("错误关联", feedback["text"])
        self.assertEqual(len(session["nodes"]), 5)
        self.assertEqual(len(session["edges"]), 5)

    def test_unknown_selected_node_remains_an_explicit_error(self):
        for operation in (canvas_flow.build_events, canvas_flow.run):
            with self.subTest(operation=operation.__name__):
                with self.assertRaisesRegex(ValueError, "未知画布节点"):
                    operation(selected_node_id="NODE-DOES-NOT-EXIST")


class CanvasUnconfirmedSelectionTests(unittest.TestCase):
    def test_unconfirmed_selection_waits_without_expanding_relationships(self):
        session = canvas_flow.run(expansion_confirmed=False)

        self.assertEqual(session["selected_node_id"], "REQ-UX-001")
        self.assertEqual(session["expanded_node_ids"], [])
        self.assertEqual(session["end_state"], canvas_flow.END_STATE_WAITING)
        self.assertEqual(
            session["resolution"], scenario.CONFIRMATION_NEEDS_DECISION
        )
        self.assertFalse(
            any(
                event["kind"]
                in (
                    canvas_flow.EVENT_EXPAND_RELATIONSHIPS,
                    canvas_flow.EVENT_RELATIONSHIPS_EXPANDED,
                )
                for event in session["events"]
            )
        )

    def test_unconfirmed_selection_keeps_overview_but_masks_local_details(self):
        session = canvas_flow.run(expansion_confirmed=False)
        overview = _event(session, canvas_flow.EVENT_GRAPH_RENDERED)
        confirmation = _event(session, canvas_flow.EVENT_EXPANSION_CONFIRMATION)

        self.assertEqual(overview["node_count"], 5)
        self.assertEqual(overview["edge_count"], 4)
        self.assertEqual(confirmation["visible_node_ids"], ["REQ-UX-001"])
        self.assertEqual(
            confirmation["hidden_node_ids"],
            [node.id for node in scenario.build_related_nodes()],
        )
        self.assertEqual(
            confirmation["hidden_edge_ids"],
            [f"EDGE-{node.id}" for node in scenario.build_related_nodes()],
        )
        self.assertEqual(confirmation["confirmation_id"], "CONFIRM-UX-001")
        self.assertEqual(confirmation["uncertain"], ["RISK-UX-001"])
        self.assertEqual(session["uncertain"], ["RISK-UX-001"])

    def test_unconfirmed_and_confirmed_paths_share_selection_prefix(self):
        unconfirmed = canvas_flow.run(expansion_confirmed=False)
        confirmed = canvas_flow.run(expansion_confirmed=True)

        self.assertEqual(unconfirmed["events"][:3], confirmed["events"][:3])
        self.assertEqual(unconfirmed, canvas_flow.run(expansion_confirmed=False))
        self.assertEqual(confirmed, canvas_flow.run())
        self.assertEqual(len(confirmed["events"]), 6)
        self.assertEqual(confirmed["end_state"], canvas_flow.END_STATE_EXPANDED)


class CanvasVisibilityComparisonTests(unittest.TestCase):
    def test_global_overview_maximizes_discovery_while_focus_reduces_visible_nodes(self):
        session = canvas_flow.run(selected_node_id="NODE-CANVAS")
        overview = _event(session, canvas_flow.EVENT_GRAPH_RENDERED)
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)

        self.assertEqual(overview["node_count"], 5)
        self.assertEqual(
            expansion["visible_node_ids"], ["REQ-UX-001", "NODE-CANVAS"]
        )
        self.assertEqual(
            expansion["hidden_node_ids"], ["NODE-IMPL", "NODE-TEST", "NODE-CLI"]
        )
        self.assertLess(len(expansion["visible_node_ids"]), overview["node_count"])
        self.assertEqual(expansion["edge_ids"], ["EDGE-NODE-CANVAS"])
        self.assertEqual(
            expansion["hidden_edge_ids"],
            ["EDGE-NODE-IMPL", "EDGE-NODE-TEST", "EDGE-NODE-CLI"],
        )

    def test_requirement_expansion_avoids_masking_shared_context(self):
        session = canvas_flow.run()
        expansion = _event(session, canvas_flow.EVENT_RELATIONSHIPS_EXPANDED)

        self.assertEqual(expansion["hidden_node_ids"], [])
        self.assertEqual(expansion["hidden_edge_ids"], [])
        self.assertFalse(expansion["isolated"])
        self.assertEqual(expansion["confirmation_id"], "CONFIRM-UX-001")
        self.assertEqual(
            expansion["resolution"], scenario.CONFIRMATION_NEEDS_DECISION
        )
        self.assertEqual(expansion["uncertain"], ["RISK-UX-001"])


class CanvasEdgeDeterminismTests(unittest.TestCase):
    def test_edge_event_numbers_are_ordered(self):
        sessions = (
            canvas_flow.run(
                graph=_graph_with_isolated_node(), selected_node_id="NODE-ISOLATED"
            ),
            canvas_flow.run(graph=_graph_with_invalid_edge()),
            canvas_flow.run(expansion_confirmed=False),
        )
        for session in sessions:
            with self.subTest(end_state=session["end_state"]):
                self.assertEqual(
                    [event["event"] for event in session["events"]],
                    list(range(1, len(session["events"]) + 1)),
                )

    def test_edge_sessions_and_serialization_are_deterministic(self):
        cases = (
            {
                "graph": _graph_with_isolated_node(),
                "selected_node_id": "NODE-ISOLATED",
            },
            {"graph": _graph_with_invalid_edge()},
            {"expansion_confirmed": False},
        )
        for kwargs in cases:
            with self.subTest(kwargs=tuple(kwargs)):
                self.assertEqual(canvas_flow.run(**kwargs), canvas_flow.run(**kwargs))
                self.assertEqual(
                    canvas_flow.serialize(**kwargs), canvas_flow.serialize(**kwargs)
                )
                payload = json.loads(canvas_flow.serialize(**kwargs))
                self.assertEqual(payload["end_state"], canvas_flow.run(**kwargs)["end_state"])


if __name__ == "__main__":
    unittest.main()
