"""比较稳定 ID 验证的两种可替换诊断处理策略。"""

import json
from pathlib import Path

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures"
    / "稳定-id-不变量-comparison.json"
)


def _diagnostic(code, location, message):
    return {"code": code, "location": location, "message": message}


def _detect_diagnostics(case):
    if not 1 <= case["id_length"] <= 64:
        yield _diagnostic(
            "STABLE_ID_LENGTH_OUT_OF_RANGE",
            "id_length",
            "id_length must be between 1 and 64",
        )

    before_id = case["before_id"]
    after_id = case["after_id"]
    if before_id == "":
        yield _diagnostic(
            "STABLE_ID_EMPTY",
            "snapshots.before.id",
            "unit id must be a non-empty string",
        )
    if after_id == "":
        yield _diagnostic(
            "STABLE_ID_EMPTY",
            "snapshots.after.id",
            "unit id must be a non-empty string",
        )
    if before_id != after_id:
        yield _diagnostic(
            "STABLE_ID_MISMATCH",
            "snapshots.after.id",
            "expected snapshots.after.id to equal snapshots.before.id "
            f"({before_id!r}), got {after_id!r}",
        )


def _strategy_result(diagnostics):
    return {"accepted": not diagnostics, "diagnostics": diagnostics}


def _fail_fast(case):
    first = next(_detect_diagnostics(case), None)
    return _strategy_result([] if first is None else [first])


def _collect_all(case):
    diagnostics = sorted(
        _detect_diagnostics(case),
        key=lambda diagnostic: (
            diagnostic["location"],
            diagnostic["code"],
            diagnostic["message"],
        ),
    )
    return _strategy_result(diagnostics)


def compare(fixture):
    cases = []
    for case in fixture["cases"]:
        cases.append({
            "case_id": case["case_id"],
            "input": {
                "id_length": case["id_length"],
                "before_id": case["before_id"],
                "after_id": case["after_id"],
            },
            "strategies": {
                "fail_fast": _fail_fast(case),
                "collect_all": _collect_all(case),
            },
        })
    return {"fixture_id": fixture["fixture_id"], "cases": cases}


def main():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)
    print(json.dumps(compare(fixture), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
