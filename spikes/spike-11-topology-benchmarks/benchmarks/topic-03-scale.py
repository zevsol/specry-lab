import json
import sys
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_03_schedule import schedule_nested
from 嵌套_subflow import generate_random_nested_subflow_graph


SCALE_LADDER = (10, 100, 1000)
SEED = 20261203
POLICY = "fifo"
OUTER_NODE_COUNT = 3
INNER_OVERHEAD_NODE_COUNT = 2


def _declared_counts(graph: dict) -> tuple[int, int]:
    node_count = len(graph["nodes"])
    edge_count = len(graph["edges"])

    for node in graph["nodes"]:
        if "subflow" in node:
            nested_nodes, nested_edges = _declared_counts(node["subflow"])
            node_count += nested_nodes
            edge_count += nested_edges

    return node_count, edge_count


def _execution_counts(observation: dict) -> tuple[int, int, bool]:
    termination = observation["termination"]
    completed_count = termination["completed_count"]
    failure_count = termination["remaining_count"]
    completed = termination["reason"] == "completed"

    for subflow in observation["subflows"].values():
        nested_completed, nested_failures, nested_done = _execution_counts(subflow)
        completed_count += nested_completed
        failure_count += nested_failures
        completed = completed and nested_done

    return completed_count, failure_count, completed


def run_scale(node_count: int) -> dict:
    branch_count = (
        node_count - OUTER_NODE_COUNT - INNER_OVERHEAD_NODE_COUNT
    )
    graph = generate_random_nested_subflow_graph(
        seed=SEED, branch_count=branch_count
    )
    observation = schedule_nested(graph, POLICY)
    node_total, edge_total = _declared_counts(graph)
    completed_total, failure_total, completed = _execution_counts(observation)

    return {
        "node_count": node_total,
        "edge_count": edge_total,
        "completed_count": completed_total,
        "failure_count": failure_total,
        "termination_reason": "completed" if completed else "resource_limit",
    }


def build_benchmark_report() -> dict:
    return {
        "schema_version": 1,
        "benchmark": "topic_03_nested_subflow_schedule_scale",
        "workload": {
            "kind": "synthetic_random_nested_subflow_graph",
            "seed": SEED,
            "policy": POLICY,
            "scale_ladder": list(SCALE_LADDER),
        },
        "metric_kind": "deterministic_counts",
        "results": [run_scale(node_count) for node_count in SCALE_LADDER],
    }


if __name__ == "__main__":
    print(json.dumps(build_benchmark_report(), ensure_ascii=False, indent=2))
