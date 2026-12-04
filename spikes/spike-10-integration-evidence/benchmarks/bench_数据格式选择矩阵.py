import importlib
import json
from pathlib import Path
import sys


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
matrix = importlib.import_module("数据格式选择矩阵")

SCALE_LADDER = (1, 10, 100, 1000)


def make_synthetic_document(format_count):
    formats = [
        {
            "format_id": f"synthetic.format.{index:04d}",
            "source_path": (
                "spikes/spike-10-integration-evidence/benchmarks/"
                "bench_数据格式选择矩阵.py"
            ),
            "input_contract": "固定规模阶梯生成的本地合成格式证据项",
            "output_contract": "按 format_id 排序的矩阵及空诊断",
        }
        for index in range(format_count)
    ]
    formats.reverse()
    return {"formats": formats}


def benchmark_scale(scale):
    document = make_synthetic_document(scale)
    input_ids = [format_entry["format_id"] for format_entry in document["formats"]]
    result = matrix.build_matrix(document)
    output_ids = [format_entry["format_id"] for format_entry in result["formats"]]
    return {
        "scale": scale,
        "input_format_count": len(input_ids),
        "output_format_count": len(output_ids),
        "diagnostic_count": len(result["diagnostics"]),
        "input_is_reverse_sorted": input_ids == sorted(input_ids, reverse=True),
        "output_is_sorted": output_ids == sorted(output_ids),
        "first_output_format_id": output_ids[0] if output_ids else None,
        "last_output_format_id": output_ids[-1] if output_ids else None,
    }


def run_benchmark():
    return {
        "benchmark": "数据格式选择矩阵",
        "metric": "counts",
        "synthetic_data": True,
        "scale_ladder": list(SCALE_LADDER),
        "results": [benchmark_scale(scale) for scale in SCALE_LADDER],
    }


def main():
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
