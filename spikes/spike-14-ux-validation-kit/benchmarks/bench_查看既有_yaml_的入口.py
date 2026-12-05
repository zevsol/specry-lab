import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 查看既有_yaml_的入口 import validate_project

SCALE_LADDER = (1, 10, 100)
REPETITIONS = 5


def synthetic_document(operation_count):
    operations = []
    data_nodes = []
    slices = []
    for index in range(operation_count):
        suffix = f"{index:06d}"
        operation_id = f"op.synthetic.benchmark.{suffix}"
        input_id = f"data.synthetic.benchmark.input.{suffix}"
        output_id = f"data.synthetic.benchmark.output.{suffix}"
        operations.append(
            {
                "id": operation_id,
                "parent_id": None,
                "input_ids": [input_id],
                "output_ids": [output_id],
            }
        )
        data_nodes.extend(({"id": input_id}, {"id": output_id}))
        slices.append(
            {
                "id": f"slice.synthetic.benchmark.{suffix}",
                "operation_ids": [operation_id],
                "line_count": 1,
            }
        )
    return {
        "operations": operations,
        "data_nodes": data_nodes,
        "slices": slices,
    }


def build_report(scale_ladder=SCALE_LADDER, repetitions=REPETITIONS):
    results = []
    for operation_count in scale_ladder:
        document = synthetic_document(operation_count)
        durations_ns = []
        for _ in range(repetitions):
            started_ns = perf_counter_ns()
            diagnostics = validate_project(document)
            durations_ns.append(perf_counter_ns() - started_ns)
        results.append(
            {
                "operation_count": operation_count,
                "data_node_count": len(document["data_nodes"]),
                "slice_count": len(document["slices"]),
                "diagnostic_count": len(diagnostics),
                "duration_ns": {
                    "samples": durations_ns,
                    "min": min(durations_ns),
                    "median": median(durations_ns),
                    "max": max(durations_ns),
                },
            }
        )
    return {
        "schema_version": 1,
        "topic": "查看既有 YAML 的入口",
        "operation": "validate_project",
        "input": "deterministic valid synthetic JSON-compatible project documents",
        "scale_axis": "operations",
        "scale_ladder": list(scale_ladder),
        "repetitions": repetitions,
        "timer": "perf_counter_ns",
        "performance_target": None,
        "results": results,
    }


def main():
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
