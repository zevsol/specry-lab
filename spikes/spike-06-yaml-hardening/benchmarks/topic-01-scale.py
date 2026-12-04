import json
import sys
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_projection_references import load_and_project


SCALE_LADDER = (10, 100, 1000)
SOURCE = "<benchmark-topic-01-projection>"


def synthetic_yaml(record_count: int) -> str:
    data_count = (record_count + 1) // 2
    operation_count = record_count // 2
    lines = ["data_nodes:"]
    for index in range(data_count):
        lines.append(f"  - id: data.{index:04d}")
    lines.append("operations:")
    for index in range(operation_count):
        lines.extend(
            (
                f"  - id: op.{index:04d}",
                f"    input_ids: [data.{index:04d}]",
                "    output_ids: []",
            )
        )
    return "\n".join(lines) + "\n"


def run_scale(record_count: int) -> dict[str, object]:
    yaml_text = synthetic_yaml(record_count)
    result = load_and_project(yaml_text, SOURCE)
    data_flow = result.projection["data_flow"]

    return {
        "benchmark": "topic-01-projection-counts",
        "record_count": record_count,
        "data_node_record_count": (record_count + 1) // 2,
        "operation_record_count": record_count // 2,
        "input_bytes": len(yaml_text.encode("utf-8")),
        "valid": result.valid,
        "diagnostic_count": len(result.diagnostics),
        "projection_node_count": len(data_flow["nodes"]),
        "projection_edge_count": len(data_flow["edges"]),
    }


def run_ladder() -> list[dict[str, object]]:
    return [run_scale(scale) for scale in SCALE_LADDER]


def main() -> None:
    for observation in run_ladder():
        print(json.dumps(observation, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
