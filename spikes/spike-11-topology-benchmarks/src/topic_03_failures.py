import json
from pathlib import Path

from topic_01_failures import run_failure_scenario
from topic_01_schedule import schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-03-failures.json"


def _skip_subflow(graph):
    order = schedule(graph, "fifo")["completion_sequence"]
    nodes_by_name = {node["name"]: node for node in graph["nodes"]}
    observation = {
        "attempts": {name: [] for name in order},
        "final_states": {},
        "final_events": [],
        "ignored_events": [],
        "subflows": {},
    }

    for name in order:
        observation["final_states"][name] = "skipped"
        observation["final_events"].append(
            {
                "node": name,
                "state": "skipped",
                "attempt": 0,
                "reason": "parent_not_succeeded",
            }
        )

    for name in order:
        node = nodes_by_name[name]
        if "subflow" in node:
            observation["subflows"][name] = _skip_subflow(node["subflow"])

    return observation


def run_nested_failure_scenario(graph, behaviors):
    observation = run_failure_scenario(graph, behaviors)
    nodes_by_name = {node["name"]: node for node in graph["nodes"]}
    observation["subflows"] = {}

    for event in observation["final_events"]:
        name = event["node"]
        node = nodes_by_name[name]
        if "subflow" not in node:
            continue

        if observation["final_states"][name] == "succeeded":
            observation["subflows"][name] = run_nested_failure_scenario(
                node["subflow"], behaviors[name]["subflow"]
            )
        else:
            observation["subflows"][name] = _skip_subflow(node["subflow"])

    return observation


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    observation = run_nested_failure_scenario(fixture["graph"], fixture["behaviors"])
    return {
        "fixture": fixture["fixture"],
        "workload": fixture["graph"],
        "behaviors": fixture["behaviors"],
        **observation,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
