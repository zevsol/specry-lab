import json
import random
from pathlib import Path

from topic_01_schedule import POLICIES, schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-01-fairness.json"


def build_classed_graph(seed, class_specs):
    chains = [
        {
            "task_class": spec["task_class"],
            "chain_index": chain_index,
            "length": spec["chain_length"],
        }
        for spec in class_specs
        for chain_index in range(spec["chain_count"])
    ]
    random.Random(seed).shuffle(chains)

    nodes = []
    edges = []
    chain_order = []
    for chain in chains:
        chain_id = f"{chain['task_class']}_{chain['chain_index']:02d}"
        chain_order.append(chain_id)
        previous = None
        for position in range(chain["length"]):
            name = f"{chain_id}_{position:02d}"
            nodes.append({"name": name, "task_class": chain["task_class"]})
            if previous is not None:
                edges.append({"source": previous, "target": name})
            previous = name

    return {
        "seed": seed,
        "chain_order": chain_order,
        "nodes": nodes,
        "edges": edges,
    }


def measure_fairness(graph, scheduled, class_order):
    node_specs = {node["name"]: node for node in graph["nodes"]}
    predecessors = {node["name"]: [] for node in graph["nodes"]}
    for edge in graph["edges"]:
        predecessors[edge["target"]].append(edge["source"])

    sequence = scheduled["completion_sequence"]
    completion_indices = {
        name: completion_index for completion_index, name in enumerate(sequence)
    }
    node_observations = []
    for name in sequence:
        ready_step = max(
            (
                completion_indices[predecessor] + 1
                for predecessor in predecessors[name]
            ),
            default=0,
        )
        completion_index = completion_indices[name]
        node_observations.append(
            {
                "node": name,
                "task_class": node_specs[name]["task_class"],
                "completion_index": completion_index,
                "ready_step": ready_step,
                "wait_steps": completion_index - ready_step,
            }
        )

    by_class = {}
    mean_waits = []
    for task_class in class_order:
        class_nodes = [
            node for node in node_observations
            if node["task_class"] == task_class
        ]
        node_count = len(class_nodes)
        mean_wait = sum(node["wait_steps"] for node in class_nodes) / node_count
        mean_waits.append(mean_wait)
        by_class[task_class] = {
            "node_count": node_count,
            "mean_completion_index": sum(
                node["completion_index"] for node in class_nodes
            ) / node_count,
            "mean_wait_steps": mean_wait,
            "max_wait_steps": max(node["wait_steps"] for node in class_nodes),
        }

    mean_slowdowns = [mean_wait + 1 for mean_wait in mean_waits]
    jain_index = sum(mean_slowdowns) ** 2 / (
        len(mean_slowdowns)
        * sum(value ** 2 for value in mean_slowdowns)
    )
    return {
        "completion_sequence": sequence.copy(),
        "node_observations": node_observations,
        "metrics": {
            "by_class": by_class,
            "jain_mean_slowdown": jain_index,
            "mean_wait_range_steps": max(mean_waits) - min(mean_waits),
        },
    }


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    graph = build_classed_graph(fixture["seed"], fixture["class_specs"])
    class_order = [spec["task_class"] for spec in fixture["class_specs"]]
    policies = {}
    for policy in POLICIES:
        scheduled = schedule(graph, policy, fixture["node_cost"])
        policies[policy] = measure_fairness(graph, scheduled, class_order)

    return {
        "fixture": fixture["fixture"],
        "seed": fixture["seed"],
        "node_cost": fixture["node_cost"],
        "class_specs": fixture["class_specs"],
        "chain_order": graph["chain_order"],
        "workload": graph,
        "policies": policies,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
