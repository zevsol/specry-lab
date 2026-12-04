import json
from pathlib import Path

from topic_01_projection_references import ALIAS_DEPTH_LIMIT, DIAGNOSTIC_LIMIT


SPIKE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_PATH = SPIKE_DIR / "fixtures" / "topic-01-boundary-combinations.json"
OUTPUT_NAME = (
    "spikes/spike-06-yaml-hardening/fixtures/"
    "topic-01-boundary-combinations.json"
)
DEFECTS = (
    "duplicate-key",
    "alias-depth",
    "missing-reference",
    "wrong-type",
)


def build_corpus() -> dict[str, object]:
    cases = [
        _build_combination(mask)
        for mask in range(1, 1 << len(DEFECTS))
    ]
    cases.append(_build_diagnostic_overflow())
    return {
        "schema": "spike-06-topic-01-boundary-combinations/v1",
        "alias_depth_limit": ALIAS_DEPTH_LIMIT,
        "diagnostic_limit": DIAGNOSTIC_LIMIT,
        "defect_order": list(DEFECTS),
        "cases": cases,
    }


def _build_combination(mask: int) -> dict[str, object]:
    defects = [
        defect for index, defect in enumerate(DEFECTS) if mask & (1 << index)
    ]
    case_id = "+".join(defects)
    source = f"<topic-01-boundary-{case_id}>"
    lines = []

    if "alias-depth" in defects:
        lines.extend(
            (
                "aliases:",
                "  level_0: &level_0 {value: ok}",
                "  level_1: &level_1",
                "    next: *level_0",
                "  level_2: &level_2",
                "    next: *level_1",
                "  use: *level_2",
            )
        )

    references = (
        "data.missing, data.present"
        if "missing-reference" in defects
        else "data.present"
    )
    outputs = (
        "data.present"
        if "wrong-type" in defects
        else "[]"
    )
    lines.extend(
        (
            "data_nodes:",
            "  - id: data.present",
            "operations:",
            "  - id: op.main",
        )
    )
    if "duplicate-key" in defects:
        lines.append("    id: op.duplicate")
    lines.extend(
        (
            f"    input_ids: [{references}]",
            f"    output_ids: {outputs}",
        )
    )

    if "alias-depth" in defects:
        diagnostics = [
            _diagnostic(
                code="alias-depth-exceeded",
                path="",
                message=(
                    "alias 'level_2' expands to depth 3; limit is "
                    f"{ALIAS_DEPTH_LIMIT}"
                ),
                source=source,
                line=7,
                column=8,
            )
        ]
    elif "duplicate-key" in defects:
        diagnostics = [
            _diagnostic(
                code="duplicate-mapping-key",
                path="operations[0].id",
                message=(
                    "duplicate mapping key 'id' at operations[0].id; "
                    f"first defined at {source}:4:5"
                ),
                source=source,
                line=5,
                column=5,
            )
        ]
    elif "wrong-type" in defects:
        diagnostics = [
            _diagnostic(
                code="invalid-type",
                path="operations[0].output_ids",
                message=(
                    "expected sequence at operations[0].output_ids, got string"
                ),
                source=source,
            )
        ]
    else:
        diagnostics = [
            _diagnostic(
                code="missing-reference",
                path="operations[0].input_ids[0]",
                message=(
                    "missing data node ID 'data.missing' referenced by 'op.main'"
                ),
                source=source,
            )
        ]

    return {
        "id": case_id,
        "defects": defects,
        "source": source,
        "yaml": "\n".join(lines) + "\n",
        "expected": {"valid": False, "diagnostics": diagnostics},
    }


def _build_diagnostic_overflow() -> dict[str, object]:
    source = "<topic-01-boundary-diagnostic-overflow>"
    missing_ids = [f"data.missing_{index}" for index in range(9)]
    diagnostics = [
        _diagnostic(
            code="missing-reference",
            path=f"operations[0].input_ids[{index}]",
            message=(
                f"missing data node ID 'data.missing_{index}' "
                "referenced by 'op.main'"
            ),
            source=source,
        )
        for index in range(DIAGNOSTIC_LIMIT)
    ]
    yaml_text = (
        "data_nodes:\n"
        "  - id: data.present\n"
        "operations:\n"
        "  - id: op.main\n"
        f"    input_ids: [{', '.join(missing_ids)}]\n"
        "    output_ids: []\n"
    )
    return {
        "id": "diagnostic-overflow",
        "defects": ["missing-reference"],
        "source": source,
        "yaml": yaml_text,
        "expected": {"valid": False, "diagnostics": diagnostics},
    }


def _diagnostic(
    code: str,
    path: str,
    message: str,
    source: str,
    line: int | None = None,
    column: int | None = None,
) -> dict[str, object]:
    return {
        "code": code,
        "path": path,
        "message": message,
        "source": source,
        "line": line,
        "column": column,
    }


def render_corpus(corpus: dict[str, object]) -> str:
    return json.dumps(
        corpus, ensure_ascii=False, indent=2, sort_keys=True
    ) + "\n"


def main() -> None:
    rendered = render_corpus(build_corpus())
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="\n") as output_file:
        output_file.write(rendered)
    print(f"wrote {OUTPUT_NAME}: 16 invalid synthetic variants")


if __name__ == "__main__":
    main()
