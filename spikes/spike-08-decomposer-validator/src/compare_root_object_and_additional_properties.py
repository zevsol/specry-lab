import copy
import json
from pathlib import Path

from root_object_与_additional_properties import validate_document


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "root-object-与-additional-properties-valid.json",
    "root-object-与-additional-properties-invalid.json",
    "root-object-与-additional-properties-boundary-empty.json",
    "root-object-与-additional-properties-boundary-unicode.json",
)


def ignore_additional_properties(document):
    if not isinstance(document, dict):
        return validate_document(document)
    return []


def compare_strategies():
    cases = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            cases.append((fixture_name, json.load(fixture_file)))
    cases.append(("inline:array-root", []))

    rows = []
    strategies = (
        ("reject_additional_properties", validate_document),
        ("ignore_additional_properties", ignore_additional_properties),
    )
    for case_name, document in cases:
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
