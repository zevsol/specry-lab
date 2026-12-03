from __future__ import annotations

from typing import Any

from loader import DEFAULT_MAX_SLICE_LINES, validate_project


def project(
    document: Any,
    *,
    max_slice_lines: int = DEFAULT_MAX_SLICE_LINES,
) -> dict[str, Any]:
    diagnostics = validate_project(document, max_slice_lines=max_slice_lines)
    if diagnostics:
        details = "\n".join(str(diagnostic) for diagnostic in diagnostics)
        raise ValueError(f"cannot project an invalid document:\n{details}")

    operations = sorted(document["operations"], key=lambda record: record["id"])
    data_nodes = sorted(document["data_nodes"], key=lambda record: record["id"])

    slice_ids_by_operation = {operation["id"]: [] for operation in operations}
    for slice_record in document["slices"]:
        for operation_id in slice_record.get("operation_ids", []):
            slice_ids_by_operation[operation_id].append(slice_record["id"])
    for slice_ids in slice_ids_by_operation.values():
        slice_ids[:] = sorted(set(slice_ids))

    children_by_parent = {operation["id"]: [] for operation in operations}
    roots = []
    for operation in operations:
        parent_id = operation.get("parent_id")
        if parent_id is None:
            roots.append(operation)
        else:
            children_by_parent[parent_id].append(operation)

    visited = set()

    def build_operation(operation: dict[str, Any]) -> dict[str, Any]:
        operation_id = operation["id"]
        visited.add(operation_id)
        return {
            "id": operation_id,
            "name": operation.get("name"),
            "slice_ids": slice_ids_by_operation[operation_id],
            "children": [
                build_operation(child) for child in children_by_parent[operation_id]
            ],
        }

    operation_tree = [build_operation(operation) for operation in roots]
    if len(visited) != len(operations):
        cyclic_id = next(
            operation["id"]
            for operation in operations
            if operation["id"] not in visited
        )
        raise ValueError(
            f"operation parent cycle prevents tree projection at {cyclic_id!r}"
        )

    nodes = sorted(
        [
            {"id": record["id"], "name": record.get("name"), "kind": "data"}
            for record in data_nodes
        ]
        + [
            {"id": record["id"], "name": record.get("name"), "kind": "operation"}
            for record in operations
        ],
        key=lambda node: node["id"],
    )
    edges = []
    for operation in operations:
        operation_id = operation["id"]
        for data_id in operation.get("input_ids", []):
            edges.append({"source": data_id, "target": operation_id, "kind": "input"})
        for data_id in operation.get("output_ids", []):
            edges.append({"source": operation_id, "target": data_id, "kind": "output"})
    edges.sort(key=lambda edge: (edge["source"], edge["target"], edge["kind"]))

    return {
        "operation_tree": operation_tree,
        "data_flow": {"nodes": nodes, "edges": edges},
    }


def query_impact(
    document: Any,
    operation_id: str,
    *,
    max_slice_lines: int = DEFAULT_MAX_SLICE_LINES,
) -> dict[str, Any]:
    projection = project(document, max_slice_lines=max_slice_lines)
    nodes = projection["data_flow"]["nodes"]
    operation_ids = {
        node["id"] for node in nodes if node["kind"] == "operation"
    }
    if operation_id not in operation_ids:
        raise ValueError(f"unknown changed operation ID {operation_id!r}")

    direct_slices = sorted(
        (
            {"id": record["id"], "name": record.get("name")}
            for record in document["slices"]
            if operation_id in record.get("operation_ids", [])
        ),
        key=lambda record: record["id"],
    )

    adjacency = {node["id"]: [] for node in nodes}
    for edge in projection["data_flow"]["edges"]:
        adjacency[edge["source"]].append(edge["target"])

    reachable = set()
    pending = list(adjacency[operation_id])
    while pending:
        node_id = pending.pop()
        if node_id in reachable:
            continue
        reachable.add(node_id)
        pending.extend(adjacency[node_id])
    reachable.discard(operation_id)

    downstream_nodes = [
        dict(node) for node in nodes if node["id"] in reachable
    ]
    return {
        "changed_operation_id": operation_id,
        "direct_slices": direct_slices,
        "downstream_nodes": downstream_nodes,
        "relations": {
            "direct_slices": {
                "kind": "explicit",
                "source": "slices[].operation_ids",
            },
            "downstream_nodes": {
                "kind": "derived",
                "source": "operations[].input_ids/output_ids",
            },
        },
        "limitations": [
            "Only slices explicitly referencing the changed operation are direct impacts; slices of downstream operations are not inferred.",
            "Only declared input/output edges are traversed; implicit dependencies, conditions, side effects, and external consumers are blind spots.",
        ],
    }
