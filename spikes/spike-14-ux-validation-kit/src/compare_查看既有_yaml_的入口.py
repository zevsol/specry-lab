import copy
from dataclasses import asdict
import json
from pathlib import Path

from 查看既有_yaml_的入口 import validate_project

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "查看既有-yaml-的入口-valid.json",
    "查看既有-yaml-的入口-invalid.json",
    "查看既有-yaml-的入口-boundary-empty-reference.json",
    "查看既有-yaml-的入口-boundary-slice-lines.json",
    "查看既有-yaml-的入口-comparison-multiple-errors.json",
)


def compare_document(document):
    original = copy.deepcopy(document)
    all_input = copy.deepcopy(document)
    first_input = copy.deepcopy(document)
    all_diagnostics = validate_project(all_input)
    first_diagnostics = validate_project(first_input)[:1]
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
            "all_diagnostics": "validate_project(document)",
            "first_diagnostic": "validate_project(document)[:1]",
        },
        "cases": cases,
    }


def main():
    print(
        json.dumps(
            compare_fixtures(),
            ensure_ascii=False,
            indent=2,
            default=asdict,
        )
    )


if __name__ == "__main__":
    main()
