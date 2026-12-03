import json
import sys
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import run_pipeline


SCALE_LADDER = (1, 10, 100)
RAW_INPUT = "x"
STAGE_SUFFIX = "."


def build_stages(stage_count: int) -> list[dict]:
    stages = []
    input_key = "raw"

    for index in range(stage_count):
        output_key = f"value_{index:04d}"
        stages.append(
            {
                "name": f"stage_{index:04d}",
                "inputs": [input_key],
                "outputs": [output_key],
                "operation": {
                    "type": "append",
                    "suffix": STAGE_SUFFIX,
                },
            }
        )
        input_key = output_key

    return stages


def run_scale(stage_count: int) -> dict:
    stages = build_stages(stage_count)
    result = run_pipeline(RAW_INPUT, stages)
    trajectory = result["trajectory"]
    final_output_key = stages[-1]["outputs"][0]

    return {
        "stage_count": stage_count,
        "dependency_count": stage_count - 1,
        "ok": result["ok"],
        "executed_stage_count": len(trajectory),
        "input_read_count": sum(len(step["inputs"]) for step in trajectory),
        "output_write_count": sum(len(step["outputs"]) for step in trajectory),
        "final_output_character_count": len(
            result["final_state"][final_output_key]
        ),
    }


def build_benchmark_report() -> dict:
    return {
        "schema_version": 1,
        "benchmark": "linear_pipeline",
        "workload": {
            "kind": "synthetic_append",
            "raw": RAW_INPUT,
            "stage_suffix": STAGE_SUFFIX,
            "scale_ladder": list(SCALE_LADDER),
        },
        "metric_kind": "deterministic_counts",
        "results": [run_scale(stage_count) for stage_count in SCALE_LADDER],
    }


if __name__ == "__main__":
    print(json.dumps(build_benchmark_report(), ensure_ascii=False, indent=2))
