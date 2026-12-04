import importlib
import json
from pathlib import Path
import sys


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
handoff = importlib.import_module("身份和引用键交接")

SCALE_LADDER = (1, 10, 100, 1000)


def make_synthetic_document(handoff_count):
    handoffs = [
        {
            "handoff_id": f"synthetic.handoff.{index:04d}",
            "source_path": (
                "spikes/spike-10-integration-evidence/benchmarks/"
                "bench_身份和引用键交接.py"
            ),
            "source_id": f"synthetic.source.{index:04d}",
            "reference_key": f"/synthetic/handoffs/{index}/target_id",
            "target_id": f"synthetic.target.{index:04d}",
        }
        for index in range(handoff_count)
    ]
    handoffs.reverse()
    return {"handoffs": handoffs}


def benchmark_scale(scale):
    document = make_synthetic_document(scale)
    input_ids = [entry["handoff_id"] for entry in document["handoffs"]]
    result = handoff.build_handoff_table(document)
    output_ids = [entry["handoff_id"] for entry in result["handoffs"]]
    return {
        "scale": scale,
        "input_handoff_count": len(input_ids),
        "output_handoff_count": len(output_ids),
        "diagnostic_count": len(result["diagnostics"]),
        "distinct_reference_key_count": len(
            {entry["reference_key"] for entry in result["handoffs"]}
        ),
        "input_is_reverse_sorted": input_ids == sorted(input_ids, reverse=True),
        "output_is_sorted": output_ids == sorted(output_ids),
        "first_output_handoff_id": output_ids[0] if output_ids else None,
        "last_output_handoff_id": output_ids[-1] if output_ids else None,
    }


def run_benchmark():
    return {
        "benchmark": "身份和引用键交接",
        "metric": "counts",
        "synthetic_data": True,
        "scale_ladder": list(SCALE_LADDER),
        "results": [benchmark_scale(scale) for scale in SCALE_LADDER],
    }


def main():
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
