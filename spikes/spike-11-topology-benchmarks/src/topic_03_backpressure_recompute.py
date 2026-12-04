import json
from pathlib import Path

from topic_01_schedule import schedule


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-03-backpressure-recompute.json"


def run_scenario(
    graph,
    recompute_target,
    recompute_count,
    pending_capacity,
    entry_name=None,
    entry_value=0,
):
    if (
        isinstance(pending_capacity, bool)
        or not isinstance(pending_capacity, int)
        or pending_capacity < 1
    ):
        raise ValueError("pending_capacity 必须是正整数")
    if (
        isinstance(recompute_count, bool)
        or not isinstance(recompute_count, int)
        or recompute_count < 0
    ):
        raise ValueError("recompute_count 必须是非负整数")

    order = schedule(graph, "fifo")["completion_sequence"]
    if recompute_target not in order:
        raise ValueError(f"未知 recompute_target: {recompute_target}")
    if any(edge["source"] == recompute_target for edge in graph["edges"]):
        raise ValueError("recompute_target 必须是汇节点")

    nodes = {node["name"]: node for node in graph["nodes"]}
    predecessors = {name: [] for name in nodes}
    for edge in graph["edges"]:
        predecessors[edge["target"]].append(edge["source"])

    submission_counts = {name: 0 for name in nodes}
    submissions = []
    outputs = []
    flushes = []
    reused_dependencies = []
    values = {}
    subflows = {}
    pending = []
    max_pending = 0

    def flush(reason):
        if not pending:
            return

        batch = list(pending)
        pending.clear()
        for event in batch:
            name = event["node"]
            node = nodes[name]
            if name == entry_name:
                value = entry_value
            elif "subflow" in node:
                subflow = node["subflow"]
                if name in subflows:
                    value = subflows[name]["final_values"][subflow["output"]]
                else:
                    nested = run_scenario(
                        subflow,
                        subflow["output"],
                        0,
                        pending_capacity,
                        entry_name=subflow["entry"],
                        entry_value=sum(
                            values[source] for source in predecessors[name]
                        ),
                    )
                    subflows[name] = nested
                    value = nested["final_values"][subflow["output"]]
            elif "value" in node:
                value = node["value"]
            else:
                value = sum(values[source] for source in predecessors[name])
            values[name] = value
            outputs.append({"wave": event["wave"], "node": name, "value": value})
        flushes.append(
            {"reason": reason, "nodes": [event["node"] for event in batch]}
        )

    def submit(name, wave, reason):
        nonlocal max_pending
        submissions.append({"wave": wave, "node": name, "reason": reason})
        submission_counts[name] += 1
        pending.append({"wave": wave, "node": name})
        max_pending = max(max_pending, len(pending))
        if len(pending) == pending_capacity:
            flush("capacity")

    for name in order:
        pending_names = {event["node"] for event in pending}
        if any(source in pending_names for source in predecessors[name]):
            flush("dependency")
        submit(name, wave=0, reason="initial")
    flush("wave_end")

    for wave in range(1, recompute_count + 1):
        reused_dependencies.append(
            {
                "wave": wave,
                "target": recompute_target,
                "values": {
                    source: values[source]
                    for source in predecessors[recompute_target]
                },
            }
        )
        submit(recompute_target, wave=wave, reason="recompute")
        flush("wave_end")

    return {
        "submission_counts": submission_counts,
        "submissions": submissions,
        "outputs": outputs,
        "output_sequence": [event["node"] for event in outputs],
        "flushes": flushes,
        "reused_dependencies": reused_dependencies,
        "final_values": values,
        "subflows": subflows,
        "max_pending": max_pending,
    }


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    observation = run_scenario(
        fixture["graph"],
        fixture["recompute_target"],
        fixture["recompute_count"],
        fixture["pending_capacity"],
    )
    return {
        "fixture": fixture["fixture"],
        "workload": fixture["graph"],
        "pending_capacity": fixture["pending_capacity"],
        "recompute_target": fixture["recompute_target"],
        "recompute_count": fixture["recompute_count"],
        **observation,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
