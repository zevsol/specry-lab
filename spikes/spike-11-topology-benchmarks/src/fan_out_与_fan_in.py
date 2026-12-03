import random


MISSING_NODE_CODE = "FAN_OUT_FAN_IN_MISSING_NODE"


def generate_random_fan_out_fan_in_graph(seed: int, branch_count: int) -> dict:
    if branch_count < 1:
        raise ValueError("branch_count 必须大于等于 1")

    rng = random.Random(seed)
    branch_names = [f"branch_{index:03d}" for index in range(branch_count)]
    rng.shuffle(branch_names)
    root_value = rng.getrandbits(32)

    nodes = [{"name": "root", "value": root_value}]
    nodes.extend({"name": name} for name in branch_names)
    nodes.append({"name": "join"})
    edges = [
        {"source": "root", "target": name} for name in branch_names
    ]
    edges.extend(
        {"source": name, "target": "join"} for name in branch_names
    )
    rng.shuffle(nodes)
    rng.shuffle(edges)

    return {"seed": seed, "nodes": nodes, "edges": edges}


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


def run_fan_out_fan_in(graph: dict) -> dict:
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
        "trajectory": trajectory,
        "final_values": final_values,
    }
