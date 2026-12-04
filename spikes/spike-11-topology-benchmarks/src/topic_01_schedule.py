import json
from pathlib import Path

from 线性_pipeline import generate_random_linear_graph


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-01-schedule.json"
POLICIES = ("fifo", "critical_path")
CYCLE_ERROR_CODE = "TOPOLOGY_CYCLE"


def build_boundary_graph(case):
    kind = case["kind"]
    size = case["size"]
    if kind == "high_fan_in":
        names = [f"source_{index:02d}" for index in range(size)] + ["join"]
        edges = [
            {"source": name, "target": "join"} for name in names[:-1]
        ]
    elif kind == "wide":
        names = [f"wide_{index:02d}" for index in range(size)]
        edges = []
    elif kind == "deep":
        names = [f"deep_{index:03d}" for index in range(size)]
        edges = [
            {"source": names[index - 1], "target": names[index]}
            for index in range(1, size)
        ]
    else:
        raise ValueError(f"未知边界图 kind: {kind}")

    return {
        "nodes": [{"name": name} for name in names],
        "edges": edges,
    }


def _adjacency(nodes, edges):
    successors = {node["name"]: [] for node in nodes}
    predecessor_counts = {node["name"]: 0 for node in nodes}
    for edge in edges:
        successors[edge["source"]].append(edge["target"])
        predecessor_counts[edge["target"]] += 1
    return successors, predecessor_counts


def _topological_order(successors, predecessor_counts):
    remaining_counts = predecessor_counts.copy()
    ready = [
        name for name, count in remaining_counts.items() if count == 0
    ]
    order = []

    while ready:
        completed = ready.pop(0)
        order.append(completed)
        for target in successors[completed]:
            remaining_counts[target] -= 1
            if remaining_counts[target] == 0:
                ready.append(target)

    if len(order) != len(successors):
        unfinished = [
            name for name, count in remaining_counts.items() if count > 0
        ]
        raise ValueError(
            f"{CYCLE_ERROR_CODE}: 调度拒绝环路；无法完成节点: "
            + ", ".join(unfinished)
        )

    return order


def _critical_path_ranks(topological_order, successors, node_cost):
    ranks = {}
    for name in reversed(topological_order):
        ranks[name] = node_cost + max(
            (ranks[target] for target in successors[name]), default=0
        )
    return ranks


def schedule(graph, policy, node_cost=1, max_steps=None):
    if policy not in POLICIES:
        raise ValueError(f"未知调度 policy: {policy}")
    if max_steps is not None and (
        isinstance(max_steps, bool)
        or not isinstance(max_steps, int)
        or max_steps < 0
    ):
        raise ValueError("max_steps 必须是非负整数或 None")

    nodes = graph["nodes"]
    successors, predecessor_counts = _adjacency(nodes, graph["edges"])
    topological_order = _topological_order(successors, predecessor_counts)
    ranks = _critical_path_ranks(topological_order, successors, node_cost)
    ready = []
    next_ticket = 0

    for node in nodes:
        name = node["name"]
        if predecessor_counts[name] == 0:
            ready.append((next_ticket, name))
            next_ticket += 1

    steps = []
    while ready and (max_steps is None or len(steps) < max_steps):
        ready_before = [name for _, name in ready]
        if policy == "fifo":
            _, completed = ready.pop(0)
        else:
            selected = min(
                ready,
                key=lambda item: (-ranks[item[1]], item[0]),
            )
            ready.remove(selected)
            _, completed = selected

        steps.append(
            {
                "completion_index": len(steps),
                "completed": completed,
                "ready_before": ready_before,
                "critical_path_rank": ranks[completed],
            }
        )

        for target in successors[completed]:
            predecessor_counts[target] -= 1
            if predecessor_counts[target] == 0:
                ready.append((next_ticket, target))
                next_ticket += 1

    completed_names = {step["completed"] for step in steps}
    remaining = [
        node["name"] for node in nodes if node["name"] not in completed_names
    ]
    return {
        "completion_sequence": [step["completed"] for step in steps],
        "steps": steps,
        "termination": {
            "reason": "completed" if not remaining else "resource_limit",
            "max_steps": max_steps,
            "completed_count": len(steps),
            "remaining_count": len(remaining),
            "remaining": remaining,
        },
    }


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    graph = generate_random_linear_graph(
        seed=fixture["seed"], node_count=fixture["node_count"]
    )
    schedules = {
        policy: schedule(graph, policy, fixture["node_cost"])
        for policy in POLICIES
    }
    sequences = [
        observation["completion_sequence"] for observation in schedules.values()
    ]

    return {
        "fixture": fixture["fixture"],
        "workload": {
            "seed": graph["seed"],
            "node_count": len(graph["nodes"]),
            "node_cost": fixture["node_cost"],
            "raw": graph["raw"],
            "nodes": graph["nodes"],
            "edges": graph["edges"],
        },
        "schedules": schedules,
        "same_completion_sequence": sequences[0] == sequences[1],
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
