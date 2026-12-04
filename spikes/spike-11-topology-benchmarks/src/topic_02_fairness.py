import json
import random
from pathlib import Path

from topic_01_fairness import measure_fairness
from topic_01_schedule import POLICIES, schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-02-fairness.json"


def build_classed_graph(seed, class_specs):
    rng = random.Random(seed)
    components = [dict(spec) for spec in class_specs]
    rng.shuffle(components)

    nodes = []
    edges = []
    component_order = []
    branch_order = {}
    for component in components:
        task_class = component["task_class"]
        component_id = f"{task_class}_00"
        component_order.append(component_id)
        branch_indices = list(range(component["branch_count"]))
        rng.shuffle(branch_indices)
        branch_order[component_id] = branch_indices

        root = f"{component_id}_root"
        join = f"{component_id}_join"
        nodes.append({"name": root, "task_class": task_class})
        for branch_index in branch_indices:
            previous = root
            for position in range(component["branch_depth"]):
                name = (
                    f"{component_id}_branch_{branch_index:02d}_{position:02d}"
                )
                nodes.append({"name": name, "task_class": task_class})
                edges.append({"source": previous, "target": name})
                previous = name
            edges.append({"source": previous, "target": join})
        nodes.append({"name": join, "task_class": task_class})

    return {
        "seed": seed,
        "component_order": component_order,
        "branch_order": branch_order,
        "nodes": nodes,
        "edges": edges,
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
        "component_order": graph["component_order"],
        "branch_order": graph["branch_order"],
        "workload": graph,
        "policies": policies,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
