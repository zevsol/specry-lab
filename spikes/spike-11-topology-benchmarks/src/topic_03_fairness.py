import json
import random
from pathlib import Path

from topic_01_fairness import measure_fairness
from topic_01_schedule import POLICIES
from topic_03_schedule import schedule_nested


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-03-fairness.json"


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

        inner_nodes = [{"name": "entry", "task_class": task_class}]
        inner_edges = []
        for branch_index in branch_indices:
            previous = "entry"
            for position in range(component["branch_depth"]):
                name = f"branch_{branch_index:02d}_{position:02d}"
                inner_nodes.append({"name": name, "task_class": task_class})
                inner_edges.append({"source": previous, "target": name})
                previous = name
            inner_edges.append({"source": previous, "target": "join"})
        inner_nodes.append({"name": "join", "task_class": task_class})

        root = f"{component_id}_root"
        child = f"{component_id}_child"
        nodes.append({"name": root, "task_class": task_class})
        nodes.append(
            {
                "name": child,
                "task_class": task_class,
                "subflow": {"nodes": inner_nodes, "edges": inner_edges},
            }
        )
        edges.append({"source": root, "target": child})
        previous = child
        for tail_index in range(component["outer_tail"]):
            name = f"{component_id}_tail_{tail_index:02d}"
            nodes.append({"name": name, "task_class": task_class})
            edges.append({"source": previous, "target": name})
            previous = name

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
        scheduled = schedule_nested(graph, policy, fixture["node_cost"])
        observation = measure_fairness(graph, scheduled, class_order)
        observation["subflows"] = scheduled["subflows"]
        policies[policy] = observation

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
