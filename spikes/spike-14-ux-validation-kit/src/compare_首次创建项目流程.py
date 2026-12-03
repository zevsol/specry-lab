import copy
import json
from pathlib import Path

from 首次创建项目流程 import validate_document

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "首次创建项目流程-valid.json",
    "首次创建项目流程-invalid.json",
    "首次创建项目流程-boundary-empty-id.json",
    "首次创建项目流程-boundary-unicode.json",
    "首次创建项目流程-comparison-multiple-errors.json",
)


def compare_document(document):
    original = copy.deepcopy(document)
    all_input = copy.deepcopy(document)
    first_input = copy.deepcopy(document)
    all_diagnostics = validate_document(all_input)
    first_diagnostics = validate_document(first_input)[:1]
    return {
        "all_diagnostics": {
            "count": len(all_diagnostics),
            "diagnostics": all_diagnostics,
            "input_unchanged": all_input == original,
        },
        "first_diagnostic": {
            "count": len(first_diagnostics),
            "diagnostics": first_diagnostics,
            "input_unchanged": first_input == original,
        },
    }


def compare_fixtures():
    cases = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as stream:
            document = json.load(stream)
        cases.append(
            {
                "fixture": f"fixtures/{fixture_name}",
                **compare_document(document),
            }
        )
    return {
        "strategies": {
            "all_diagnostics": "validate_document(document)",
            "first_diagnostic": "validate_document(document)[:1]",
        },
        "cases": cases,
    }


def main():
    print(json.dumps(compare_fixtures(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
