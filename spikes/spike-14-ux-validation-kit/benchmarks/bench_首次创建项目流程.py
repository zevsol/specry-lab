import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 首次创建项目流程 import validate_document

SCALE_LADDER = (1, 10, 100)
REPETITIONS = 5


def synthetic_document(idea_count):
    return {
        "ideas": [
            {
                "id": f"idea.synthetic.benchmark.{index:06d}",
                "statement": f"本地合成基准想法 {index}，只校验草稿，不创建项目。",
            }
            for index in range(idea_count)
        ],
        "architecture": [],
        "flows": [],
        "tasks": [],
    }


def build_report(scale_ladder=SCALE_LADDER, repetitions=REPETITIONS):
    results = []
    for idea_count in scale_ladder:
        document = synthetic_document(idea_count)
        durations_ns = []
        for _ in range(repetitions):
            started_ns = perf_counter_ns()
            diagnostics = validate_document(document)
            durations_ns.append(perf_counter_ns() - started_ns)
        results.append(
            {
                "idea_count": idea_count,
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
        "topic": "首次创建项目流程",
        "operation": "validate_document",
        "input": "deterministic valid synthetic drafts",
        "scale_axis": "ideas",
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
