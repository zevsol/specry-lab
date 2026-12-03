import json
from pathlib import Path

from topic_01_schedule import schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-01-failures.json"


def run_failure_scenario(graph, behaviors):
    order = schedule(graph, "fifo")["completion_sequence"]
    predecessors = {node["name"]: [] for node in graph["nodes"]}
    for edge in graph["edges"]:
        predecessors[edge["target"]].append(edge["source"])

    attempts = {node["name"]: [] for node in graph["nodes"]}
    final_states = {}
    final_events = []
    ignored_events = []

    def finalize(name, state, attempt, reason):
        final_states[name] = state
        final_events.append(
            {
                "node": name,
                "state": state,
                "attempt": attempt,
                "reason": reason,
            }
        )

    for name in order:
        if any(
            final_states[predecessor] != "succeeded"
            for predecessor in predecessors[name]
        ):
            finalize(name, "skipped", 0, "dependency_not_succeeded")
            continue

        behavior = behaviors[name]
        outcomes = behavior["outcomes"]
        cancellation = behavior.get("cancellation")
        for attempt, outcome in enumerate(outcomes, start=1):
            attempts[name].append({"attempt": attempt, "outcome": outcome})
            events = ["result"]
            if cancellation is not None and cancellation["attempt"] == attempt:
                events = cancellation["order"]

            for event in events:
                if name in final_states:
                    ignored = {
                        "node": name,
                        "attempt": attempt,
                        "event": event,
                    }
                    if event == "result":
                        ignored["outcome"] = outcome
                    ignored_events.append(ignored)
                    continue

                if event == "cancel":
                    finalize(name, "cancelled", attempt, "cancel_accepted")
                elif outcome == "success":
                    finalize(name, "succeeded", attempt, "result_accepted")
                elif attempt == len(outcomes):
                    finalize(name, "failed", attempt, "retry_exhausted")

            if name in final_states:
                break

    return {
        "attempts": attempts,
        "final_states": final_states,
        "final_events": final_events,
        "ignored_events": ignored_events,
    }


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    observation = run_failure_scenario(fixture["graph"], fixture["behaviors"])
    return {
        "fixture": fixture["fixture"],
        "workload": fixture["graph"],
        "behaviors": fixture["behaviors"],
        **observation,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
