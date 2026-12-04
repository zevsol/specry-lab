import copy
from collections import Counter
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 嵌套必填字段 import validate_document

SCALE_LADDER = (1, 10, 100, 1000)
SCENARIOS = ("valid", "missing_nested_assertion_expected")


def build_document(unit_count, missing_nested_assertion_expected=False):
    document = {"ideas": [], "architecture": [], "flows": [], "tasks": []}
    for index in range(unit_count):
        suffix = f"{index:04d}"
        idea_id = f"idea.synthetic.nested-scale-{suffix}"
        architecture_id = f"architecture.synthetic.nested-scale-{suffix}"
        flow_id = f"flow.synthetic.nested-scale-{suffix}"
        task_id = f"task.synthetic.nested-scale-{suffix}"
        assertion = {"description": "Run a synthetic local check."}
        if not missing_nested_assertion_expected:
            assertion["expected"] = "The synthetic check passes."

        document["ideas"].append(
            {"id": idea_id, "statement": "Synthetic scale idea."}
        )
        document["architecture"].append(
            {
                "id": architecture_id,
                "ideaRefs": [idea_id],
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
                "assertions": [assertion],
            }
        )
    return document


def benchmark_scale(unit_count, missing_nested_assertion_expected=False):
    document = build_document(unit_count, missing_nested_assertion_expected)
    original = copy.deepcopy(document)
    diagnostics = validate_document(document)
    paths = [diagnostic["path"] for diagnostic in diagnostics]

    return {
        "scenario": SCENARIOS[int(missing_nested_assertion_expected)],
        "unit_count": unit_count,
        "record_counts": {
            name: len(document[name])
            for name in ("ideas", "architecture", "flows", "tasks")
        },
        "nested_assertion_count": sum(
            len(task["assertions"]) for task in document["tasks"]
        ),
        "diagnostic_count": len(diagnostics),
        "diagnostic_counts": dict(
            sorted(Counter(item["code"] for item in diagnostics).items())
        ),
        "first_diagnostic_path": paths[0] if paths else None,
        "last_diagnostic_path": paths[-1] if paths else None,
        "diagnostics_sorted_by_path": paths == sorted(paths),
        "input_unchanged": document == original,
    }


def run_benchmark():
    return [
        benchmark_scale(unit_count, missing_nested_assertion_expected)
        for unit_count in SCALE_LADDER
        for missing_nested_assertion_expected in (False, True)
    ]


def main():
    for row in run_benchmark():
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
