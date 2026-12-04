import json
import sys
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from topic_01_schedule import schedule
from 线性_pipeline import generate_random_linear_graph


SCALE_LADDER = (10, 100, 1000)
SEED = 20261203
POLICY = "fifo"


def run_scale(node_count: int) -> dict:
    graph = generate_random_linear_graph(seed=SEED, node_count=node_count)
    observation = schedule(graph, POLICY)
    termination = observation["termination"]

    return {
        "node_count": len(graph["nodes"]),
        "edge_count": len(graph["edges"]),
        "completed_count": termination["completed_count"],
        "failure_count": termination["remaining_count"],
        "termination_reason": termination["reason"],
    }


def build_benchmark_report() -> dict:
    return {
        "schema_version": 1,
        "benchmark": "topic_01_linear_schedule_scale",
        "workload": {
            "kind": "synthetic_random_linear_graph",
            "seed": SEED,
            "policy": POLICY,
            "scale_ladder": list(SCALE_LADDER),
        },
        "metric_kind": "deterministic_counts",
        "results": [run_scale(node_count) for node_count in SCALE_LADDER],
    }


if __name__ == "__main__":
    print(json.dumps(build_benchmark_report(), ensure_ascii=False, indent=2))
