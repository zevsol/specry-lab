import json
from pathlib import Path

from fan_out_与_fan_in import generate_random_fan_out_fan_in_graph
from topic_01_schedule import POLICIES, schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-02-schedule.json"


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    graph = generate_random_fan_out_fan_in_graph(
        seed=fixture["seed"], branch_count=fixture["branch_count"]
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
            "branch_count": fixture["branch_count"],
            "node_count": len(graph["nodes"]),
            "edge_count": len(graph["edges"]),
            "node_cost": fixture["node_cost"],
            "nodes": graph["nodes"],
            "edges": graph["edges"],
        },
        "schedules": schedules,
        "same_completion_sequence": sequences[0] == sequences[1],
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
