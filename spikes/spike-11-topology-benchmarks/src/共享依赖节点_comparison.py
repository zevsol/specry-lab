import json
from pathlib import Path

from 共享依赖节点 import MISSING_NODE_CODE, run_shared_dependency


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_FILENAMES = (
    "共享依赖节点-valid.json",
    "共享依赖节点-invalid.json",
    "共享依赖节点-boundary-empty.json",
    "共享依赖节点-boundary-unicode.json",
)


def _diagnose_edges(graph: dict, declared_names: set[str], edge_indexes) -> list[dict]:
    located_diagnostics = []
    for edge_index in edge_indexes:
        edge = graph["edges"][edge_index]
        for endpoint_index, endpoint in enumerate(("source", "target")):
            name = edge[endpoint]
            if name not in declared_names:
                path = f"edges[{edge_index}].{endpoint}"
                message = (
                    f"{path} 引用了未声明节点 {name}；"
                    "边的 source 和 target 必须引用 nodes 中已声明的节点"
                )
                located_diagnostics.append(
                    (
                        edge_index,
                        endpoint_index,
                        {
                            "code": MISSING_NODE_CODE,
                            "path": path,
                            "message": message,
                        },
                    )
                )
    located_diagnostics.sort(
        key=lambda item: (item[0], item[1], item[2]["code"])
    )
    return [diagnostic for _, _, diagnostic in located_diagnostics]


def _failure(
    diagnostics: list[dict],
    trajectory: list[dict],
    execution_counts: dict,
    final_values: dict,
) -> dict:
    return {
        "ok": False,
        "error": diagnostics[0]["message"],
        "diagnostics": diagnostics,
        "completion_sequence": [step["name"] for step in trajectory],
        "execution_counts": execution_counts,
        "trajectory": trajectory,
        "final_values": final_values,
    }


def run_shared_dependency_at_node(graph: dict) -> dict:
    nodes = graph["nodes"]
    declared_names = {node["name"] for node in nodes}
    nodes_by_name = {node["name"]: node for node in nodes}
    incoming = {node["name"]: [] for node in nodes}
    outgoing = {node["name"]: [] for node in nodes}
    successors = {node["name"]: [] for node in nodes}
    predecessors = {node["name"]: [] for node in nodes}
    remaining_predecessors = {node["name"]: 0 for node in nodes}
    execution_counts = {node["name"]: 0 for node in nodes}

    for edge_index, edge in enumerate(graph["edges"]):
        source = edge["source"]
        target = edge["target"]
        if source in declared_names:
            outgoing[source].append(edge_index)
        if target in declared_names:
            incoming[target].append(edge_index)
        if source in declared_names and target in declared_names:
            successors[source].append(target)
            predecessors[target].append(source)
            remaining_predecessors[target] += 1

    ready = [
        node["name"]
        for node in nodes
        if remaining_predecessors[node["name"]] == 0
    ]
    final_values = {}
    trajectory = []

    while ready:
        name = ready.pop(0)
        incoming_diagnostics = _diagnose_edges(
            graph, declared_names, incoming[name]
        )
        if incoming_diagnostics:
            return _failure(
                incoming_diagnostics, trajectory, execution_counts, final_values
            )

        inputs = {
            predecessor: final_values[predecessor]
            for predecessor in predecessors[name]
        }
        node = nodes_by_name[name]
        output = node["value"] if "value" in node else sum(inputs.values())
        final_values[name] = output
        execution_counts[name] += 1
        trajectory.append(
            {
                "index": len(trajectory),
                "name": name,
                "inputs": inputs,
                "output": output,
            }
        )

        outgoing_diagnostics = _diagnose_edges(
            graph, declared_names, outgoing[name]
        )
        if outgoing_diagnostics:
            return _failure(
                outgoing_diagnostics, trajectory, execution_counts, final_values
            )

        for target in successors[name]:
            remaining_predecessors[target] -= 1
            if remaining_predecessors[target] == 0:
                ready.append(target)

    remaining_diagnostics = _diagnose_edges(
        graph, declared_names, range(len(graph["edges"]))
    )
    if remaining_diagnostics:
        return _failure(
            remaining_diagnostics, trajectory, execution_counts, final_values
        )

    return {
        "completion_sequence": [step["name"] for step in trajectory],
        "execution_counts": execution_counts,
        "trajectory": trajectory,
        "final_values": final_values,
    }


def _summarize(result: dict) -> dict:
    ok = result.get("ok", True)
    return {
        "ok": ok,
        "executed_nodes": result.get("completion_sequence", []),
        "execution_counts": result.get("execution_counts"),
        "final_values": result.get("final_values"),
        "diagnostics": [
            {"code": item["code"], "path": item["path"]}
            for item in result["diagnostics"]
        ]
        if not ok
        else [],
    }


def build_comparison() -> dict:
    cases = []
    for filename in FIXTURE_FILENAMES:
        fixture_path = SPIKE_ROOT / "fixtures" / filename
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}
        preflight_result = run_shared_dependency(graph)
        at_node_result = run_shared_dependency_at_node(graph)
        cases.append(
            {
                "fixture": f"fixtures/{filename}",
                "input": graph,
                "preflight_all": _summarize(preflight_result),
                "validate_at_node": _summarize(at_node_result),
            }
        )

    return {
        "strategies": ["preflight_all", "validate_at_node"],
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
