def run_shared_dependency(graph: dict) -> dict:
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
