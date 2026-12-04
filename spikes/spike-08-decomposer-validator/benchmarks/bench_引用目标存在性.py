import copy
from collections import Counter
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 引用目标存在性 import validate_document

COLLECTIONS = ("ideas", "architecture", "flows", "tasks")
TARGET_COLLECTIONS = ("ideas", "architecture", "flows")
REFERENCE_FIELDS = (
    ("architecture", "ideaRefs"),
    ("flows", "architectureRefs"),
    ("tasks", "flowRefs"),
)
SCALE_LADDER = (1, 10, 100, 1000)
SCENARIOS = ("valid", "missing_target_per_reference")


def build_document(unit_count, missing_target_per_reference=False):
    document = {collection_name: [] for collection_name in COLLECTIONS}
    for index in range(unit_count):
        suffix = f"{index:04d}"
        idea_id = f"idea.synthetic.reference-scale-{suffix}"
        architecture_id = f"architecture.synthetic.reference-scale-{suffix}"
        flow_id = f"flow.synthetic.reference-scale-{suffix}"
        task_id = f"task.synthetic.reference-scale-{suffix}"
        idea_reference = idea_id
        architecture_reference = architecture_id
        flow_reference = flow_id
        if missing_target_per_reference:
            idea_reference = f"idea.synthetic.reference-missing-{suffix}"
            architecture_reference = (
                f"architecture.synthetic.reference-missing-{suffix}"
            )
            flow_reference = f"flow.synthetic.reference-missing-{suffix}"

        document["ideas"].append(
            {"id": idea_id, "statement": "Synthetic scale idea."}
        )
        document["architecture"].append(
            {
                "id": architecture_id,
                "ideaRefs": [idea_reference],
                "kind": "decision",
                "status": "confirmed",
                "statement": "Synthetic scale architecture decision.",
            }
        )
        document["flows"].append(
            {
                "id": flow_id,
                "architectureRefs": [architecture_reference],
                "description": "Synthetic scale flow.",
            }
        )
        document["tasks"].append(
            {
                "id": task_id,
                "flowRefs": [flow_reference],
                "description": "Synthetic scale task.",
                "assertions": [
                    {
                        "description": "Run a synthetic local check.",
                        "expected": "The synthetic check passes.",
                    }
                ],
            }
        )
    return document


def benchmark_scale(unit_count, missing_target_per_reference=False):
    document = build_document(unit_count, missing_target_per_reference)
    original = copy.deepcopy(document)
    diagnostics = validate_document(document)
    paths = [diagnostic["path"] for diagnostic in diagnostics]
    reference_counts = {
        f"{collection_name}.{field}": sum(
            len(record[field]) for record in document[collection_name]
        )
        for collection_name, field in REFERENCE_FIELDS
    }

    return {
        "scenario": SCENARIOS[int(missing_target_per_reference)],
        "unit_count": unit_count,
        "record_counts": {
            collection_name: len(document[collection_name])
            for collection_name in COLLECTIONS
        },
        "target_definition_count": sum(
            len(document[collection_name]) for collection_name in TARGET_COLLECTIONS
        ),
        "reference_counts": reference_counts,
        "reference_count": sum(reference_counts.values()),
        "diagnostic_count": len(diagnostics),
        "diagnostic_counts": dict(
            sorted(Counter(item["code"] for item in diagnostics).items())
        ),
        "first_diagnostic_path": paths[0] if paths else None,
        "diagnostics_sorted_by_path": paths == sorted(paths),
        "input_unchanged": document == original,
    }


def run_benchmark():
    return [
        benchmark_scale(unit_count, missing_target_per_reference)
        for unit_count in SCALE_LADDER
        for missing_target_per_reference in (False, True)
    ]


def main():
    for row in run_benchmark():
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
