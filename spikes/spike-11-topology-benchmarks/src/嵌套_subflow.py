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
    return _run_flow(graph)
