"""在共同索引结果上比较 display name 候选处理策略。"""

import json
from pathlib import Path

from 相同_display_name_的区分 import run_display_name_distinction

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-comparison.json"


def _common_candidates(fixture, case):
    units = fixture["unit_sets"][case["unit_set"]]
    query = case["query"]
    index_input = {
        "id_length": fixture["id_length"],
        "units": units,
        "expected": {"index": {"queries": {query: []}}},
    }
    indexed = run_display_name_distinction(index_input)
    assignments = {
        assignment["identifier"]: assignment
        for assignment in indexed["assignments"]
    }
    units_by_id = {unit["id"]: unit for unit in units}

    candidates = []
    for identifier in indexed["index"]["queries"][query]:
        assignment = assignments[identifier]
        unit = units_by_id[assignment["unit_id"]]
        candidates.append({
            "unit_id": assignment["unit_id"],
            "identifier": identifier,
            "scope": unit["scope"],
        })
    return candidates


def _resolve(candidates):
    candidates = list(candidates)
    if not candidates:
        status = "not_found"
    elif len(candidates) == 1:
        status = "unique"
    else:
        status = "ambiguous"
    return {
        "status": status,
        "selected_id": candidates[0]["unit_id"] if status == "unique" else None,
        "candidates": candidates,
    }


def _unscoped(candidates):
    return _resolve(candidates)


def _scoped_unique(candidates, scope):
    if scope is not None:
        candidates = [
            candidate for candidate in candidates
            if candidate["scope"] == scope
        ]
    return _resolve(candidates)


def compare(fixture):
    cases = []
    for case in fixture["cases"]:
        candidates = _common_candidates(fixture, case)
        cases.append({
            "case_id": case["case_id"],
            "input": {
                "unit_set": case["unit_set"],
                "query": case["query"],
                "scope": case["scope"],
            },
            "strategies": {
                "unscoped": _unscoped(candidates),
                "scoped_unique": _scoped_unique(candidates, case["scope"]),
            },
        })
    return {"fixture_id": fixture["fixture_id"], "cases": cases}


def main():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    print(json.dumps(compare(fixture), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
