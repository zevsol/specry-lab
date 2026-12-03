import json
from pathlib import Path

from topic_01_schedule import POLICIES, build_boundary_graph, schedule
from 嵌套_subflow import generate_random_nested_subflow_graph


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-03-schedule.json"


def build_nested_boundary_graph(case):
    return {
        "nodes": [
            {"name": "root"},
            {"name": "child", "subflow": build_boundary_graph(case)},
            {"name": "after"},
        ],
        "edges": [
            {"source": "root", "target": "child"},
            {"source": "child", "target": "after"},
        ],
    }


def _validate_nested_acyclic(graph, policy, node_cost):
    schedule(graph, policy, node_cost, max_steps=0)
    for node in graph["nodes"]:
        if "subflow" in node:
            _validate_nested_acyclic(node["subflow"], policy, node_cost)


def _schedule_nested(graph, policy, node_cost, max_steps):
    observation = schedule(graph, policy, node_cost, max_steps=max_steps)
    nodes_by_name = {node["name"]: node for node in graph["nodes"]}
    subflows = {}

    for step in observation["steps"]:
        name = step["completed"]
        node = nodes_by_name[name]
        if "subflow" in node:
            subflows[name] = _schedule_nested(
                node["subflow"], policy, node_cost, max_steps
            )

    observation["subflows"] = subflows
    return observation


def schedule_nested(graph, policy, node_cost=1, max_steps=None):
    _validate_nested_acyclic(graph, policy, node_cost)
    return _schedule_nested(graph, policy, node_cost, max_steps)


def _completion_tree(observation):
    return {
        "completion_sequence": observation["completion_sequence"],
        "subflows": {
            name: _completion_tree(subflow)
            for name, subflow in observation["subflows"].items()
        },
    }


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    graph = generate_random_nested_subflow_graph(
        seed=fixture["seed"], branch_count=fixture["branch_count"]
    )
    schedules = {
        policy: schedule_nested(graph, policy, fixture["node_cost"])
        for policy in POLICIES
    }
    completion_trees = [_completion_tree(schedules[policy]) for policy in POLICIES]

    return {
        "fixture": fixture["fixture"],
        "workload": {
            "seed": graph["seed"],
            "branch_count": fixture["branch_count"],
            "node_cost": fixture["node_cost"],
            "nodes": graph["nodes"],
            "edges": graph["edges"],
        },
        "schedules": schedules,
        "same_completion_sequence": completion_trees[0] == completion_trees[1],
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
