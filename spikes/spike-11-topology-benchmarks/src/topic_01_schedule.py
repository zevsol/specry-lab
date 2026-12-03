import json
from pathlib import Path

from 线性_pipeline import generate_random_linear_graph


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-01-schedule.json"
POLICIES = ("fifo", "critical_path")


def _adjacency(nodes, edges):
    successors = {node["name"]: [] for node in nodes}
    predecessor_counts = {node["name"]: 0 for node in nodes}
    for edge in edges:
        successors[edge["source"]].append(edge["target"])
        predecessor_counts[edge["target"]] += 1
    return successors, predecessor_counts


def _critical_path_ranks(nodes, successors, node_cost):
    ranks = {}
    for node in reversed(nodes):
        name = node["name"]
        ranks[name] = node_cost + max(
            (ranks[target] for target in successors[name]), default=0
        )
    return ranks


def schedule(graph, policy, node_cost=1):
    if policy not in POLICIES:
        raise ValueError(f"未知调度 policy: {policy}")

    nodes = graph["nodes"]
    successors, predecessor_counts = _adjacency(nodes, graph["edges"])
    ranks = _critical_path_ranks(nodes, successors, node_cost)
    ready = []
    next_ticket = 0

    for node in nodes:
        name = node["name"]
        if predecessor_counts[name] == 0:
            ready.append((next_ticket, name))
            next_ticket += 1

    steps = []
    while ready:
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

    return {
        "completion_sequence": [step["completed"] for step in steps],
        "steps": steps,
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
