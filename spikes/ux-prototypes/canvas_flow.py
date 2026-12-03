"""以确定性 JSON 模拟节点画布、节点选择与直接关系展开。"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import scenario

FORM_CANVAS = "canvas"
ACTOR_SYSTEM = "system"
ACTOR_USER = "user"

EVENT_GRAPH_RENDERED = "graph_rendered"
EVENT_SELECT_NODE = "select_node"
EVENT_NODE_SELECTED = "node_selected"
EVENT_EXPAND_RELATIONSHIPS = "expand_relationships"
EVENT_RELATIONSHIPS_EXPANDED = "relationships_expanded"
EVENT_EXPANSION_CONFIRMATION = "expansion_confirmation"
EVENT_FEEDBACK = "feedback"
EVENT_END = "end"

END_STATE_EXPANDED = "expanded"
END_STATE_WAITING = "waiting"
END_STATE_INVALID_ASSOCIATION = "invalid_association"
RESOLUTION_INVALID_ASSOCIATION = "invalid_association"
FEEDBACK_INVALID_ASSOCIATION = "invalid_association"


def build_graph(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    requirement = bundle["requirement"]
    related_nodes = bundle["related_nodes"]
    requirement_node = requirement.as_dict()
    requirement_node["kind"] = scenario.NODE_KIND_REQUIREMENT

    return {
        "nodes": [requirement_node]
        + [node.as_dict() for node in related_nodes],
        "edges": [
            {
                "id": f"EDGE-{node.id}",
                "source": node.id,
                "target": requirement.id,
                "relationship": node.relationship,
            }
            for node in related_nodes
        ],
    }


def build_events(
    bundle: Optional[Dict[str, Any]] = None,
    selected_node_id: Optional[str] = None,
    graph: Optional[Dict[str, Any]] = None,
    expansion_confirmed: bool = True,
) -> List[Dict[str, Any]]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()
    if graph is None:
        graph = build_graph(bundle)

    requirement = bundle["requirement"]
    confirmation = bundle["confirmation_branch"]
    risk = bundle["risk_signal"]
    selected_id = requirement.id if selected_node_id is None else selected_node_id
    node_ids = [node["id"] for node in graph["nodes"]]
    nodes_by_id = {node["id"]: node for node in graph["nodes"]}
    invalid_edges = [
        edge
        for edge in graph["edges"]
        if edge["source"] not in nodes_by_id or edge["target"] not in nodes_by_id
    ]
    valid_edges = [edge for edge in graph["edges"] if edge not in invalid_edges]
    connected_node_ids = {
        endpoint
        for edge in valid_edges
        for endpoint in (edge["source"], edge["target"])
    }
    overview = {
        "event": 1,
        "actor": ACTOR_SYSTEM,
        "kind": EVENT_GRAPH_RENDERED,
        "node_count": len(graph["nodes"]),
        "edge_count": len(graph["edges"]),
        "node_ids": node_ids,
        "edge_ids": [edge["id"] for edge in graph["edges"]],
        "isolated_node_ids": [
            node_id for node_id in node_ids if node_id not in connected_node_ids
        ],
        "invalid_edge_ids": [edge["id"] for edge in invalid_edges],
    }
    if invalid_edges:
        return [
            overview,
            {
                "event": 2,
                "actor": ACTOR_SYSTEM,
                "kind": EVENT_FEEDBACK,
                "feedback_kind": FEEDBACK_INVALID_ASSOCIATION,
                "resolution": RESOLUTION_INVALID_ASSOCIATION,
                "invalid_edge_ids": [edge["id"] for edge in invalid_edges],
                "invalid_edges": invalid_edges,
                "text": "错误关联指向不存在的节点；保留总览并停止局部展开。",
            },
            {
                "event": 3,
                "actor": ACTOR_SYSTEM,
                "kind": EVENT_END,
                "end_state": END_STATE_INVALID_ASSOCIATION,
            },
        ]
    if selected_id not in nodes_by_id:
        raise ValueError(f"未知画布节点：{selected_id}")

    connected_edges = [
        edge
        for edge in valid_edges
        if selected_id in (edge["source"], edge["target"])
    ]
    related_ids = {
        edge["target"] if edge["source"] == selected_id else edge["source"]
        for edge in connected_edges
    }
    related_nodes = [
        node for node in graph["nodes"] if node["id"] in related_ids
    ]
    visible_ids = {selected_id, *related_ids}
    hidden_node_ids = [node_id for node_id in node_ids if node_id not in visible_ids]
    connected_edge_ids = {edge["id"] for edge in connected_edges}
    hidden_edge_ids = [
        edge["id"] for edge in valid_edges if edge["id"] not in connected_edge_ids
    ]
    prefix = [
        overview,
        {
            "event": 2,
            "actor": ACTOR_USER,
            "kind": EVENT_SELECT_NODE,
            "node_id": selected_id,
        },
        {
            "event": 3,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_NODE_SELECTED,
            "node_id": selected_id,
            "node": nodes_by_id[selected_id],
        },
    ]
    if not expansion_confirmed:
        return prefix + [
            {
                "event": 4,
                "actor": ACTOR_SYSTEM,
                "kind": EVENT_EXPANSION_CONFIRMATION,
                "node_id": selected_id,
                "confirmation_id": confirmation.id,
                "resolution": confirmation.resolution,
                "visible_node_ids": [selected_id],
                "hidden_node_ids": [
                    node_id for node_id in node_ids if node_id != selected_id
                ],
                "hidden_edge_ids": [edge["id"] for edge in valid_edges],
                "uncertain": [risk.id],
            },
            {
                "event": 5,
                "actor": ACTOR_SYSTEM,
                "kind": EVENT_END,
                "end_state": END_STATE_WAITING,
            },
        ]

    return prefix + [
        {
            "event": 4,
            "actor": ACTOR_USER,
            "kind": EVENT_EXPAND_RELATIONSHIPS,
            "node_id": selected_id,
        },
        {
            "event": 5,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_RELATIONSHIPS_EXPANDED,
            "node_id": selected_id,
            "edge_ids": [edge["id"] for edge in connected_edges],
            "related_node_ids": [node["id"] for node in related_nodes],
            "visible_node_ids": [
                node_id for node_id in node_ids if node_id in visible_ids
            ],
            "hidden_node_ids": hidden_node_ids,
            "hidden_edge_ids": hidden_edge_ids,
            "isolated": not connected_edges,
            "edges": connected_edges,
            "related_nodes": related_nodes,
            "confirmation_id": confirmation.id,
            "resolution": confirmation.resolution,
            "uncertain": [risk.id],
        },
        {
            "event": 6,
            "actor": ACTOR_SYSTEM,
            "kind": EVENT_END,
            "end_state": END_STATE_EXPANDED,
        },
    ]


def run(
    bundle: Optional[Dict[str, Any]] = None,
    selected_node_id: Optional[str] = None,
    graph: Optional[Dict[str, Any]] = None,
    expansion_confirmed: bool = True,
) -> Dict[str, Any]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()
    if graph is None:
        graph = build_graph(bundle)

    requirement = bundle["requirement"]
    selected_id = requirement.id if selected_node_id is None else selected_node_id
    events = build_events(bundle, selected_id, graph, expansion_confirmed)
    expansion = next(
        (
            event
            for event in events
            if event["kind"] == EVENT_RELATIONSHIPS_EXPANDED
        ),
        None,
    )
    selected = next(
        (event for event in events if event["kind"] == EVENT_NODE_SELECTED), None
    )
    feedback = next(
        (event for event in events if event["kind"] == EVENT_FEEDBACK), None
    )
    resolution = bundle["confirmation_branch"].resolution
    if feedback is not None:
        resolution = feedback["resolution"]
    return {
        "form": FORM_CANVAS,
        "version": bundle["version"],
        "requirement_id": requirement.id,
        "selected_node_id": selected["node_id"] if selected else None,
        "expanded_node_ids": expansion["related_node_ids"] if expansion else [],
        "confirmation_id": bundle["confirmation_branch"].id,
        "resolution": resolution,
        "uncertain": [bundle["risk_signal"].id],
        "end_state": events[-1]["end_state"],
        "nodes": graph["nodes"],
        "edges": graph["edges"],
        "events": events,
    }


def serialize(
    bundle: Optional[Dict[str, Any]] = None,
    selected_node_id: Optional[str] = None,
    graph: Optional[Dict[str, Any]] = None,
    expansion_confirmed: bool = True,
) -> str:
    return json.dumps(
        run(bundle, selected_node_id, graph, expansion_confirmed),
        sort_keys=True,
        ensure_ascii=False,
    )


def cross_check(bundle: Optional[Dict[str, Any]] = None) -> Dict[str, bool]:
    if bundle is None:
        bundle = scenario.build_scenario_bundle()

    session = run(bundle)
    requirement = bundle["requirement"]
    related_nodes = bundle["related_nodes"]
    risk = bundle["risk_signal"]
    node_ids = {node["id"] for node in session["nodes"]}
    expansion = session["events"][4]

    return {
        "version_matches": session["version"] == bundle["version"],
        "requirement_node_present": requirement.id in node_ids,
        "related_nodes_match": {
            node.id for node in related_nodes
        }.issubset(node_ids),
        "edge_relationships_match": [
            edge["relationship"] for edge in session["edges"]
        ]
        == [node.relationship for node in related_nodes],
        "selection_matches_requirement": (
            session["selected_node_id"] == requirement.id
        ),
        "expansion_matches_related_nodes": expansion["related_node_ids"]
        == [node.id for node in related_nodes],
        "confirmation_remains_pending": (
            session["resolution"] == scenario.CONFIRMATION_NEEDS_DECISION
        ),
        "risk_remains_uncertain": session["uncertain"] == [risk.id],
    }
