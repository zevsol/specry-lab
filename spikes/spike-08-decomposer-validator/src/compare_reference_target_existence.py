import copy
import json
from pathlib import Path

from 引用目标存在性 import (
    _REFERENCE_RULES,
    _location,
    validate_document as validate_stage_scoped_targets,
)


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_NAMES = (
    "引用目标存在性-valid.json",
    "引用目标存在性-invalid.json",
    "引用目标存在性-boundary-null.json",
    "引用目标存在性-boundary-empty.json",
    "引用目标存在性-boundary-unicode.json",
)
COLLECTIONS = ("ideas", "architecture", "flows", "tasks")


def validate_document_wide_targets(document):
    target_ids = {
        record["id"]
        for collection_name in COLLECTIONS
        for record in document.get(collection_name, [])
        if isinstance(record.get("id"), str) and record["id"]
    }

    diagnostics = []
    for collection_name, field, _, label, reference_label in _REFERENCE_RULES:
        for record_index, record in enumerate(document.get(collection_name, [])):
            record_path = f"/{collection_name}/{record_index}"
            location = _location(record, record_path)
            for reference_index, reference in enumerate(record.get(field, [])):
                reference_path = f"{record_path}/{field}/{reference_index}"
                if not isinstance(reference, str) or not reference:
                    diagnostics.append(
                        {
                            "code": "invalid_reference",
                            "path": reference_path,
                            "message": (
                                f"{label} {location} 的{reference_label}"
                                "必须是非空字符串 ID。"
                            ),
                        }
                    )
                    continue
                if reference in target_ids:
                    continue
                diagnostics.append(
                    {
                        "code": "dangling_reference",
                        "path": reference_path,
                        "message": (
                            f"{label} {location} 的{reference_label} "
                            f"'{reference}' 不存在。"
                        ),
                    }
                )

    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics


def fixed_cases():
    cases = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            cases.append((f"fixtures/{fixture_name}", json.load(fixture_file)))

    valid_document = cases[0][1]

    cross_stage = copy.deepcopy(valid_document)
    cross_stage["architecture"][0]["ideaRefs"] = [
        cross_stage["flows"][0]["id"]
    ]
    cases.append(("inline:cross-stage-target", cross_stage))

    mixed = copy.deepcopy(valid_document)
    mixed["tasks"][0]["flowRefs"] = [
        mixed["ideas"][0]["id"],
        "flow.synthetic.missing",
    ]
    cases.append(("inline:mixed-cross-stage-and-missing", mixed))

    return cases


def compare_strategies():
    rows = []
    strategies = (
        ("stage_scoped_targets", validate_stage_scoped_targets),
        ("document_wide_targets", validate_document_wide_targets),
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
