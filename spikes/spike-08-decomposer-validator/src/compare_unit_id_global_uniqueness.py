import copy
import json
from pathlib import Path

from unit_id_全局唯一性 import validate_document as validate_global_namespace


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "unit-id-全局唯一性-valid.json",
    "unit-id-全局唯一性-invalid.json",
    "unit-id-全局唯一性-boundary-null.json",
    "unit-id-全局唯一性-boundary-empty.json",
    "unit-id-全局唯一性-boundary-unicode.json",
)
COLLECTIONS = ("ideas", "architecture", "flows", "tasks")


def validate_collection_namespace(document):
    seen_ids = {}
    diagnostics = []

    for collection_name in COLLECTIONS:
        for index, record in enumerate(document.get(collection_name, [])):
            unit_id = record.get("id")
            if not isinstance(unit_id, str) or not unit_id:
                continue
            path = f"/{collection_name}/{index}/id"
            scoped_id = (collection_name, unit_id)
            if scoped_id in seen_ids:
                first_path = seen_ids[scoped_id]
                diagnostics.append(
                    {
                        "code": "duplicate_unit_id",
                        "path": path,
                        "message": (
                            f"unit ID '{unit_id}' 重复，"
                            f"首次定义位于 {first_path}。"
                        ),
                    }
                )
            else:
                seen_ids[scoped_id] = path

    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics


def fixed_cases():
    cases = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            cases.append((f"fixtures/{fixture_name}", json.load(fixture_file)))

    valid_document = cases[0][1]

    within_tasks = copy.deepcopy(valid_document)
    within_tasks["tasks"].append(copy.deepcopy(within_tasks["tasks"][0]))
    cases.append(("inline:duplicate-within-tasks", within_tasks))

    mixed_scopes = copy.deepcopy(valid_document)
    mixed_scopes["architecture"][0]["id"] = mixed_scopes["ideas"][0]["id"]
    mixed_scopes["tasks"].append(copy.deepcopy(mixed_scopes["tasks"][0]))
    cases.append(("inline:mixed-scope-duplicates", mixed_scopes))

    return cases


def compare_strategies():
    rows = []
    strategies = (
        ("global_namespace", validate_global_namespace),
        ("collection_namespace", validate_collection_namespace),
    )
    for case_name, document in fixed_cases():
        row = {"case": case_name}
        for strategy_name, strategy in strategies:
            candidate = copy.deepcopy(document)
            original = copy.deepcopy(candidate)
            diagnostics = strategy(candidate)
            row[strategy_name] = {
                "diagnostics": diagnostics,
                "unchanged": candidate == original,
            }
        rows.append(row)
    return rows


def main():
    for row in compare_strategies():
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
