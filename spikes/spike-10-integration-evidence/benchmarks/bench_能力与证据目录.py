import importlib
import json
from pathlib import Path
import sys


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
catalog = importlib.import_module("能力与证据目录")

SCALE_LADDER = (1, 10, 100, 1000)


def make_synthetic_document(capability_count):
    capabilities = [
        {
            "capability_id": f"synthetic.catalog.{index:04d}",
            "source_path": (
                "spikes/spike-10-integration-evidence/benchmarks/"
                "bench_能力与证据目录.py"
            ),
            "input_contract": "固定规模阶梯生成的本地合成目录项",
            "output_contract": "按 capability_id 排序的目录及空诊断",
            "evidence_status": "proposed",
        }
        for index in range(capability_count)
    ]
    capabilities.reverse()
    return {"capabilities": capabilities}


def benchmark_scale(scale):
    document = make_synthetic_document(scale)
    input_ids = [
        capability["capability_id"] for capability in document["capabilities"]
    ]
    result = catalog.build_catalog(document)
    output_ids = [
        capability["capability_id"] for capability in result["capabilities"]
    ]
    return {
        "scale": scale,
        "input_capability_count": len(input_ids),
        "output_capability_count": len(output_ids),
        "diagnostic_count": len(result["diagnostics"]),
        "input_is_reverse_sorted": input_ids == sorted(input_ids, reverse=True),
        "output_is_sorted": output_ids == sorted(output_ids),
        "first_output_capability_id": output_ids[0] if output_ids else None,
        "last_output_capability_id": output_ids[-1] if output_ids else None,
    }


def run_benchmark():
    return {
        "benchmark": "能力与证据目录",
        "metric": "counts",
        "synthetic_data": True,
        "scale_ladder": list(SCALE_LADDER),
        "results": [benchmark_scale(scale) for scale in SCALE_LADDER],
    }


def main():
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
