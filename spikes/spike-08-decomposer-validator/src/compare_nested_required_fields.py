import copy
import json
from pathlib import Path

from 嵌套必填字段 import validate_document


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "嵌套必填字段-valid.json",
    "嵌套必填字段-invalid.json",
    "嵌套必填字段-boundary-null.json",
    "嵌套必填字段-boundary-empty.json",
    "嵌套必填字段-boundary-unicode.json",
)
MISSING_FIELD_CODES = frozenset(
    {"missing_id", "missing_required_field", "missing_acceptance_assertions"}
)


def validate_with_parent_paths(document):
    projected = []
    for diagnostic in validate_document(document):
        original_path = diagnostic["path"]
        candidate = dict(diagnostic)
        if diagnostic["code"] in MISSING_FIELD_CODES:
            candidate["path"] = original_path.rpartition("/")[0]
        projected.append((candidate["path"], original_path, candidate))
    projected.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in projected]


def fixed_cases():
    cases = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            cases.append((f"fixtures/{fixture_name}", json.load(fixture_file)))

    valid_document = cases[0][1]

    missing_id = copy.deepcopy(valid_document)
    del missing_id["ideas"][0]["id"]
    cases.append(("inline:missing-idea-id", missing_id))

    missing_assertions = copy.deepcopy(valid_document)
    del missing_assertions["tasks"][0]["assertions"]
    cases.append(("inline:missing-task-assertions", missing_assertions))

    multiple_missing = copy.deepcopy(valid_document)
    del multiple_missing["architecture"][0]["kind"]
    del multiple_missing["ideas"][0]["statement"]
    del multiple_missing["tasks"][0]["assertions"][0]["description"]
    del multiple_missing["tasks"][0]["assertions"][0]["expected"]
    cases.append(("inline:multiple-missing-fields", multiple_missing))

    return cases


def compare_strategies():
    rows = []
    strategies = (
        ("missing_field_path", validate_document),
        ("missing_parent_path", validate_with_parent_paths),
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
