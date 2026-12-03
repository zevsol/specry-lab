import copy
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys
from time import perf_counter_ns

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_cross_field import validate_document

SCALE_LADDER = (10, 100, 1000)
REPETITIONS = 5
SCENARIOS = ("valid", "dangling_idea_reference_per_unit")


def build_document(unit_count, dangling_idea_references=False):
    document = {"ideas": [], "architecture": [], "flows": [], "tasks": []}
    for index in range(unit_count):
        suffix = f"{index:04d}"
        idea_id = f"idea.synthetic.scale-{suffix}"
        architecture_id = f"decision.synthetic.scale-{suffix}"
        flow_id = f"flow.synthetic.scale-{suffix}"
        task_id = f"task.synthetic.scale-{suffix}"
        source_idea_id = (
            f"idea.synthetic.scale-missing-{suffix}"
            if dangling_idea_references
            else idea_id
        )
        document["ideas"].append(
            {"id": idea_id, "statement": "Synthetic scale idea."}
        )
        document["architecture"].append(
            {
                "id": architecture_id,
                "ideaRefs": [source_idea_id],
                "kind": "decision",
                "status": "confirmed",
                "statement": "Synthetic scale architecture decision.",
            }
        )
        document["flows"].append(
            {
                "id": flow_id,
                "architectureRefs": [architecture_id],
                "description": "Synthetic scale flow.",
            }
        )
        document["tasks"].append(
            {
                "id": task_id,
                "flowRefs": [flow_id],
                "description": "Synthetic scale task.",
                "dependsOn": (
                    [f"task.synthetic.scale-{index - 1:04d}"] if index else []
                ),
                "skillRefs": [],
                "platformRefs": [],
                "assertions": [
                    {
                        "description": "Synthetic scale assertion.",
                        "expected": "Synthetic scale result.",
                    }
                ],
            }
        )
    return document


def benchmark_scale(unit_count, dangling_idea_references=False):
    document = build_document(unit_count, dangling_idea_references)
    original = copy.deepcopy(document)
    durations_ns = []
    for _ in range(REPETITIONS):
        started_ns = perf_counter_ns()
        diagnostics = validate_document(document)
        durations_ns.append(perf_counter_ns() - started_ns)

    return {
        "scenario": SCENARIOS[int(dangling_idea_references)],
        "unit_count": unit_count,
        "record_counts": {
            name: len(document[name])
            for name in ("ideas", "architecture", "flows", "tasks")
        },
        "durations_ns": durations_ns,
        "median_duration_ns": median(durations_ns),
        "diagnostic_count": len(diagnostics),
        "diagnostic_counts": dict(
            sorted(Counter(item["code"] for item in diagnostics).items())
        ),
        "input_unchanged": document == original,
    }


def run_benchmark():
    return {
        "format": "spike-08-topic-01-scale-v1",
        "unit_definition": (
            "one idea, one architecture decision, one flow, and one task "
            "connected by local synthetic references"
        ),
        "scale_ladder": list(SCALE_LADDER),
        "timing": {
            "clock": "time.perf_counter_ns",
            "repetitions_per_case": REPETITIONS,
            "scope": (
                "topic_01_cross_field.validate_document only; input construction, "
                "deepcopy, and JSON output are excluded"
            ),
        },
        "cases": [
            benchmark_scale(unit_count, dangling_idea_references)
            for unit_count in SCALE_LADDER
            for dangling_idea_references in (False, True)
        ],
    }


def main():
    json.dump(run_benchmark(), sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
