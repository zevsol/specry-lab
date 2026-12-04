import copy
from importlib.metadata import version
import json
from pathlib import Path
import sys

from jsonschema import Draft202012Validator

from topic_04_cross_field import validate_document as validate_handwritten


SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
FIXTURE_DIR = SPIKE_DIR / "fixtures"
SCHEMA_PATH = (
    REPOSITORY_ROOT
    / "spikes"
    / "spike-03-decomposer-contract"
    / "decomposer-contract.schema.json"
)
CORPUS_PATH = FIXTURE_DIR / "mutations" / "topic-04.json"


def _load_json(path):
    with path.open(encoding="utf-8") as input_file:
        return json.load(input_file)


def _pointer(parts):
    return "".join(
        "/" + str(part).replace("~", "~0").replace("/", "~1") for part in parts
    )


def _fixture_case(case_id, filename):
    return {
        "id": case_id,
        "source": (FIXTURE_DIR / filename).relative_to(REPOSITORY_ROOT).as_posix(),
        "document": _load_json(FIXTURE_DIR / filename),
    }


def load_cases():
    cases = [_fixture_case("base-valid", "引用目标存在性-valid.json")]
    corpus = _load_json(CORPUS_PATH)
    for index, mutation in enumerate(corpus["mutations"]):
        cases.append(
            {
                "id": mutation["id"],
                "source": (
                    f"{CORPUS_PATH.relative_to(REPOSITORY_ROOT).as_posix()}"
                    f"#/mutations/{index}"
                ),
                "kind": mutation["kind"],
                "declared_path": mutation["path"],
                "document": mutation["document"],
            }
        )
    cases.extend(
        _fixture_case(case_id, filename)
        for case_id, filename in (
            ("target-missing-invalid", "引用目标存在性-invalid.json"),
            ("boundary-null", "引用目标存在性-boundary-null.json"),
            ("boundary-empty", "引用目标存在性-boundary-empty.json"),
            ("boundary-unicode", "引用目标存在性-boundary-unicode.json"),
            ("cross-field-valid", "topic-04-cross-field-valid.json"),
            ("cross-field-invalid", "topic-04-cross-field-invalid.json"),
        )
    )
    return cases


def _schema_diagnostics(errors):
    ordered_errors = sorted(
        errors,
        key=lambda error: (
            _pointer(error.absolute_path),
            _pointer(error.absolute_schema_path),
            str(error.validator),
            error.message,
        ),
    )
    return [
        {
            "keyword": error.validator,
            "path": _pointer(error.absolute_path),
            "schema_path": _pointer(error.absolute_schema_path),
            "message": error.message,
        }
        for error in ordered_errors
    ]


def _compare_case(case, schema_validator):
    schema_input = copy.deepcopy(case["document"])
    handwritten_input = copy.deepcopy(case["document"])
    schema_before = copy.deepcopy(schema_input)
    handwritten_before = copy.deepcopy(handwritten_input)

    schema_diagnostics = _schema_diagnostics(
        schema_validator.iter_errors(schema_input)
    )
    handwritten_error = None
    try:
        handwritten_diagnostics = validate_handwritten(handwritten_input)
    except Exception as error:
        handwritten_diagnostics = []
        handwritten_valid = None
        handwritten_error = {"type": type(error).__name__, "message": str(error)}
    else:
        handwritten_valid = not handwritten_diagnostics
    schema_valid = not schema_diagnostics

    result = {
        "id": case["id"],
        "source": case["source"],
        "schema": {
            "valid": schema_valid,
            "diagnostics": schema_diagnostics,
            "input_unchanged": schema_input == schema_before,
        },
        "handwritten": {
            "valid": handwritten_valid,
            "diagnostics": handwritten_diagnostics,
            "input_unchanged": handwritten_input == handwritten_before,
        },
        "acceptance_parity": (
            handwritten_valid is not None and schema_valid == handwritten_valid
        ),
    }
    if handwritten_error is not None:
        result["handwritten"]["error"] = handwritten_error
    for key in ("kind", "declared_path"):
        if key in case:
            result[key] = case[key]
    return result


def build_report():
    schema = _load_json(SCHEMA_PATH)
    Draft202012Validator.check_schema(schema)
    schema_validator = Draft202012Validator(schema)
    cases = [_compare_case(case, schema_validator) for case in load_cases()]
    both_valid = [
        case["id"]
        for case in cases
        if case["schema"]["valid"] and case["handwritten"]["valid"] is True
    ]
    both_invalid = [
        case["id"]
        for case in cases
        if not case["schema"]["valid"] and case["handwritten"]["valid"] is False
    ]
    schema_only_invalid = [
        case["id"]
        for case in cases
        if not case["schema"]["valid"] and case["handwritten"]["valid"] is True
    ]
    handwritten_only_invalid = [
        case["id"]
        for case in cases
        if case["schema"]["valid"] and case["handwritten"]["valid"] is False
    ]
    handwritten_errors = [
        case["id"] for case in cases if case["handwritten"]["valid"] is None
    ]
    return {
        "format": "spike-08-topic-04-schema-parity-v1",
        "schema_engine": {
            "name": "jsonschema.Draft202012Validator",
            "version": version("jsonschema"),
            "schema_path": SCHEMA_PATH.relative_to(REPOSITORY_ROOT).as_posix(),
        },
        "cases": cases,
        "summary": {
            "case_count": len(cases),
            "acceptance_match_count": sum(
                case["acceptance_parity"] for case in cases
            ),
            "both_valid": both_valid,
            "both_invalid": both_invalid,
            "schema_only_invalid": schema_only_invalid,
            "handwritten_only_invalid": handwritten_only_invalid,
            "handwritten_errors": handwritten_errors,
        },
    }


def main():
    json.dump(build_report(), sys.stdout, ensure_ascii=False, indent=2, sort_keys=True)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
