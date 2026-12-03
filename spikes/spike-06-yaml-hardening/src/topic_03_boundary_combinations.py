import json
from pathlib import Path

from alias_深度与展开上限 import load_document as load_alias_document
from topic_01_projection_references import (
    ComposedDiagnostic,
    ProjectionResult,
    project_document,
    validate_document,
)
from 多文档分隔符语义 import load_document as load_separator_document
from 重复_mapping_key_的拒绝与定位 import load_document as load_duplicate_document


SPIKE_DIR = Path(__file__).resolve().parents[1]
OUTPUT_PATH = SPIKE_DIR / "fixtures" / "topic-03-boundary-combinations.json"
OUTPUT_NAME = (
    "spikes/spike-06-yaml-hardening/fixtures/"
    "topic-03-boundary-combinations.json"
)
ALIAS_DEPTH_LIMIT = 2
ALIAS_EXPANSION_LIMIT = 6
DIAGNOSTIC_LIMIT = 8
DEFECTS = (
    "duplicate-key",
    "alias-depth",
    "missing-reference",
    "wrong-type",
)


def load_and_project(yaml_text: str, source: str) -> ProjectionResult:
    separated = load_separator_document(yaml_text, source)
    if separated.diagnostics:
        return _reject(separated.diagnostics)

    loaded = load_alias_document(
        yaml_text,
        source,
        max_alias_depth=ALIAS_DEPTH_LIMIT,
        max_alias_expansions=ALIAS_EXPANSION_LIMIT,
    )
    if loaded.diagnostics:
        return _reject(loaded.diagnostics)

    duplicate_check = load_duplicate_document(yaml_text, source)
    if duplicate_check.diagnostics:
        return _reject(duplicate_check.diagnostics)

    diagnostics = validate_document(loaded.document, source)
    if diagnostics:
        return _reject(diagnostics)

    return ProjectionResult(
        valid=True,
        projection=project_document(loaded.document),
        diagnostics=(),
    )


def build_corpus() -> dict[str, object]:
    cases = [
        _build_combination(mask)
        for mask in range(1, 1 << len(DEFECTS))
    ]
    cases.append(_build_diagnostic_overflow())
    return {
        "schema": "spike-06-topic-03-boundary-combinations/v1",
        "alias_depth_limit": ALIAS_DEPTH_LIMIT,
        "alias_expansion_limit": ALIAS_EXPANSION_LIMIT,
        "diagnostic_limit": DIAGNOSTIC_LIMIT,
        "defect_order": list(DEFECTS),
        "cases": cases,
    }


def _build_combination(mask: int) -> dict[str, object]:
    defects = [
        defect for index, defect in enumerate(DEFECTS) if mask & (1 << index)
    ]
    case_id = "+".join(defects)
    source = f"<topic-03-boundary-{case_id}>"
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
    outputs = "data.present" if "wrong-type" in defects else "[]"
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
                path="aliases.use",
                message=f"alias depth 3 exceeds limit {ALIAS_DEPTH_LIMIT}",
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
    source = "<topic-03-boundary-diagnostic-overflow>"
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


def _reject(diagnostics) -> ProjectionResult:
    ordered = sorted(
        (_copy_diagnostic(item) for item in diagnostics),
        key=lambda item: (
            item.path,
            item.code,
            item.message,
            item.line if item.line is not None else -1,
            item.column if item.column is not None else -1,
        ),
    )
    return ProjectionResult(
        valid=False,
        projection=None,
        diagnostics=tuple(ordered[:DIAGNOSTIC_LIMIT]),
    )


def _copy_diagnostic(diagnostic) -> ComposedDiagnostic:
    return ComposedDiagnostic(
        code=diagnostic.code,
        path=diagnostic.path,
        message=diagnostic.message,
        source=diagnostic.source,
        line=diagnostic.line,
        column=diagnostic.column,
    )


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
