import json
import sys
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import run_fan_out_fan_in


SCALE_LADDER = (1, 10, 100)
ROOT_VALUE = 1


def build_graph(branch_count: int) -> dict:
    branch_names = [f"branch_{index:04d}" for index in range(branch_count)]
    nodes = [{"name": "root", "value": ROOT_VALUE}]
    nodes.extend({"name": name} for name in branch_names)
    nodes.append({"name": "join"})

    edges = [
        {"source": "root", "target": name}
        for name in branch_names
    ]
    edges.extend(
        {"source": name, "target": "join"}
        for name in branch_names
    )
    return {"nodes": nodes, "edges": edges}


def run_scale(branch_count: int) -> dict:
    graph = build_graph(branch_count)
    result = run_fan_out_fan_in(graph)
    trajectory = result["trajectory"]

    return {
        "branch_count": branch_count,
        "node_count": len(graph["nodes"]),
        "edge_count": len(graph["edges"]),
        "root_fan_out_count": sum(
            edge["source"] == "root" for edge in graph["edges"]
        ),
        "join_fan_in_count": sum(
            edge["target"] == "join" for edge in graph["edges"]
        ),
        "ok": result.get("ok", True),
        "executed_node_count": len(trajectory),
        "input_read_count": sum(len(step["inputs"]) for step in trajectory),
        "join_output": result["final_values"]["join"],
    }


def build_benchmark_report() -> dict:
    return {
        "schema_version": 1,
        "benchmark": "fan_out_fan_in",
        "workload": {
            "kind": "synthetic_root_branches_join",
            "root_value": ROOT_VALUE,
            "scale_ladder": list(SCALE_LADDER),
        },
        "metric_kind": "deterministic_counts",
        "results": [run_scale(branch_count) for branch_count in SCALE_LADDER],
    }


if __name__ == "__main__":
    print(json.dumps(build_benchmark_report(), ensure_ascii=False, indent=2))
