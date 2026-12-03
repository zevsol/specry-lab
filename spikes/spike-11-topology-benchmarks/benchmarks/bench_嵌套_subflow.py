import json
import sys
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 嵌套_subflow import run_nested_subflow


SCALE_LADDER = (1, 10, 100)
ROOT_VALUE = 1


def build_graph(subflow_depth: int) -> dict:
    def build_subflow(level: int) -> dict:
        entry_name = f"entry_{level:04d}"
        if level + 1 == subflow_depth:
            output_node = {"name": f"output_{level:04d}"}
        else:
            output_node = {
                "name": f"child_{level + 1:04d}",
                "subflow": build_subflow(level + 1),
            }

        output_name = output_node["name"]
        return {
            "entry": entry_name,
            "output": output_name,
            "nodes": [{"name": entry_name}, output_node],
            "edges": [{"source": entry_name, "target": output_name}],
        }

    return {
        "nodes": [
            {"name": "root", "value": ROOT_VALUE},
            {"name": "child_0000", "subflow": build_subflow(0)},
            {"name": "after"},
        ],
        "edges": [
            {"source": "root", "target": "child_0000"},
            {"source": "child_0000", "target": "after"},
        ],
    }


def _declared_counts(graph: dict) -> tuple[int, int, int]:
    node_count = len(graph["nodes"])
    edge_count = len(graph["edges"])
    subflow_count = 0

    for node in graph["nodes"]:
        if "subflow" not in node:
            continue
        subflow_count += 1
        nested_counts = _declared_counts(node["subflow"])
        node_count += nested_counts[0]
        edge_count += nested_counts[1]
        subflow_count += nested_counts[2]

    return node_count, edge_count, subflow_count


def _execution_counts(result: dict) -> tuple[int, int, int]:
    executed_node_count = len(result["trajectory"])
    executed_subflow_count = 0
    input_read_count = sum(
        len(step["inputs"]) for step in result["trajectory"]
    )

    for step in result["trajectory"]:
        if "subflow" not in step:
            continue
        executed_subflow_count += 1
        nested_counts = _execution_counts(step["subflow"])
        executed_node_count += nested_counts[0]
        executed_subflow_count += nested_counts[1]
        input_read_count += nested_counts[2]

    return executed_node_count, executed_subflow_count, input_read_count


def run_scale(subflow_depth: int) -> dict:
    graph = build_graph(subflow_depth)
    result = run_nested_subflow(graph)
    declared_counts = _declared_counts(graph)
    execution_counts = _execution_counts(result)

    return {
        "subflow_depth": subflow_depth,
        "declared_node_count": declared_counts[0],
        "declared_edge_count": declared_counts[1],
        "declared_subflow_count": declared_counts[2],
        "ok": result.get("ok", True),
        "executed_node_count": execution_counts[0],
        "executed_subflow_count": execution_counts[1],
        "input_read_count": execution_counts[2],
        "final_output": result["final_values"]["after"],
    }


def build_benchmark_report() -> dict:
    return {
        "schema_version": 1,
        "benchmark": "nested_subflow",
        "workload": {
            "kind": "synthetic_nested_unary_chain",
            "root_value": ROOT_VALUE,
            "scale_dimension": "subflow_depth",
            "scale_ladder": list(SCALE_LADDER),
        },
        "metric_kind": "deterministic_counts",
        "results": [run_scale(depth) for depth in SCALE_LADDER],
    }


if __name__ == "__main__":
    print(json.dumps(build_benchmark_report(), ensure_ascii=False, indent=2))
