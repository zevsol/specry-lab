import random


MISSING_NODE_CODE = "NESTED_SUBFLOW_MISSING_NODE"


def generate_random_nested_subflow_graph(seed: int, branch_count: int) -> dict:
    if branch_count < 1:
        raise ValueError("branch_count 必须大于等于 1")

    rng = random.Random(seed)
    branch_names = [f"branch_{index:03d}" for index in range(branch_count)]
    rng.shuffle(branch_names)
    root_value = rng.getrandbits(32)

    inner_nodes = [{"name": "entry"}]
    inner_nodes.extend({"name": name} for name in branch_names)
    inner_nodes.append({"name": "join"})
    inner_edges = [
        {"source": "entry", "target": name} for name in branch_names
    ]
    inner_edges.extend(
        {"source": name, "target": "join"} for name in branch_names
    )
    rng.shuffle(inner_nodes)
    rng.shuffle(inner_edges)

    nodes = [
        {"name": "root", "value": root_value},
        {
            "name": "child",
            "subflow": {
                "entry": "entry",
                "output": "join",
                "nodes": inner_nodes,
                "edges": inner_edges,
            },
        },
        {"name": "after"},
    ]
    edges = [
        {"source": "root", "target": "child"},
        {"source": "child", "target": "after"},
    ]
    rng.shuffle(nodes)
    rng.shuffle(edges)

    return {"seed": seed, "nodes": nodes, "edges": edges}


def _diagnose_missing_subflow_nodes(graph: dict) -> list[dict]:
    located_diagnostics = []

    def visit(nodes: list[dict], nodes_path: str, location_prefix: tuple):
        for node_index, node in enumerate(nodes):
            if "subflow" not in node:
                continue

            subflow = node["subflow"]
            subflow_path = f"{nodes_path}[{node_index}].subflow"
            declared_names = {inner["name"] for inner in subflow["nodes"]}
            node_location = location_prefix + (node_index,)

            for reference_index, reference in enumerate(("entry", "output")):
                name = subflow[reference]
                if name not in declared_names:
                    path = f"{subflow_path}.{reference}"
                    message = (
                        f"{path} 引用了未声明的内部节点 {name}；"
                        f"subflow.{reference} 必须引用 subflow.nodes 中已声明的节点"
                    )
                    located_diagnostics.append(
                        (
                            node_location + (reference_index,),
                            {
                                "code": MISSING_NODE_CODE,
                                "path": path,
                                "message": message,
                            },
                        )
                    )

            visit(
                subflow["nodes"],
                f"{subflow_path}.nodes",
                node_location + (2,),
            )

    visit(graph["nodes"], "nodes", ())
    located_diagnostics.sort(
        key=lambda item: (item[0], item[1]["code"])
    )
    return [diagnostic for _, diagnostic in located_diagnostics]


def _run_flow(graph: dict, entry_name: str | None = None, entry_value: int = 0) -> dict:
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
        step = {
            "index": len(trajectory),
            "name": name,
            "inputs": inputs,
        }

        if name == entry_name:
            output = entry_value
        elif "subflow" in node:
            subflow = node["subflow"]
            nested_result = _run_flow(
                subflow,
                entry_name=subflow["entry"],
                entry_value=sum(inputs.values()),
            )
            output = nested_result["final_values"][subflow["output"]]
            step["subflow"] = nested_result
        elif "value" in node:
            output = node["value"]
        else:
            output = sum(inputs.values())

        final_values[name] = output
        step["output"] = output
        trajectory.append(step)

        for target in successors[name]:
            remaining_predecessors[target] -= 1
            if remaining_predecessors[target] == 0:
                ready.append(target)

    return {
        "completion_sequence": [step["name"] for step in trajectory],
        "trajectory": trajectory,
        "final_values": final_values,
    }


def run_nested_subflow(graph: dict) -> dict:
    diagnostics = _diagnose_missing_subflow_nodes(graph)
    if diagnostics:
        return {
            "ok": False,
            "error": diagnostics[0]["message"],
            "diagnostics": diagnostics,
        }

    return _run_flow(graph)
