import copy
from collections import Counter
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unit_id_全局唯一性 import validate_document

COLLECTIONS = ("ideas", "architecture", "flows", "tasks")
SCALE_LADDER = (1, 10, 100, 1000)
SCENARIOS = ("unique", "cross_collection_duplicate_per_unit")


def build_document(unit_count, duplicate_flow_id_in_tasks=False):
    document = {collection_name: [] for collection_name in COLLECTIONS}
    for index in range(unit_count):
        for collection_name in COLLECTIONS:
            document[collection_name].append(
                {"id": f"{collection_name}.synthetic.scale-{index:04d}"}
            )
        if duplicate_flow_id_in_tasks:
            document["tasks"][-1]["id"] = document["flows"][-1]["id"]
    return document


def benchmark_scale(unit_count, duplicate_flow_id_in_tasks=False):
    document = build_document(unit_count, duplicate_flow_id_in_tasks)
    original = copy.deepcopy(document)
    diagnostics = validate_document(document)
    paths = [diagnostic["path"] for diagnostic in diagnostics]
    ids = [
        record["id"]
        for collection_name in COLLECTIONS
        for record in document[collection_name]
    ]

    return {
        "scenario": SCENARIOS[int(duplicate_flow_id_in_tasks)],
        "unit_count": unit_count,
        "record_counts": {
            collection_name: len(document[collection_name])
            for collection_name in COLLECTIONS
        },
        "unit_definition_count": len(ids),
        "nonempty_string_id_count": sum(
            isinstance(unit_id, str) and bool(unit_id) for unit_id in ids
        ),
        "unique_id_count": len(set(ids)),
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
        benchmark_scale(unit_count, duplicate_flow_id_in_tasks)
        for unit_count in SCALE_LADDER
        for duplicate_flow_id_in_tasks in (False, True)
    ]


def main():
    for row in run_benchmark():
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
