MISSING_NODE_CODE = "SHARED_DEPENDENCY_MISSING_NODE"


def _diagnose_missing_nodes(nodes: list[dict], edges: list[dict]) -> list[dict]:
    declared_names = {node["name"] for node in nodes}
    located_diagnostics = []

    for edge_index, edge in enumerate(edges):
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


def run_shared_dependency(graph: dict) -> dict:
    diagnostics = _diagnose_missing_nodes(graph["nodes"], graph["edges"])
    if diagnostics:
        return {
            "ok": False,
            "error": diagnostics[0]["message"],
            "diagnostics": diagnostics,
        }

    nodes = graph["nodes"]
    nodes_by_name = {node["name"]: node for node in nodes}
    successors = {node["name"]: [] for node in nodes}
    predecessors = {node["name"]: [] for node in nodes}
    remaining_predecessors = {node["name"]: 0 for node in nodes}
    execution_counts = {node["name"]: 0 for node in nodes}

    for edge in graph["edges"]:
        source = edge["source"]
        target = edge["target"]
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

        for target in successors[name]:
            remaining_predecessors[target] -= 1
            if remaining_predecessors[target] == 0:
                ready.append(target)

    return {
        "completion_sequence": [step["name"] for step in trajectory],
        "execution_counts": execution_counts,
        "trajectory": trajectory,
        "final_values": final_values,
    }
