from dataclasses import dataclass

from 重复_mapping_key_的拒绝与定位 import Diagnostic, load_document


@dataclass(frozen=True)
class ComposedDiagnostic:
    code: str
    path: str
    message: str
    source: str
    line: int | None = None
    column: int | None = None


@dataclass(frozen=True)
class ProjectionResult:
    valid: bool
    projection: dict[str, object] | None
    diagnostics: tuple[ComposedDiagnostic, ...]


def load_and_project(yaml_text: str, source: str) -> ProjectionResult:
    loaded = load_document(yaml_text, source)
    if loaded.diagnostics:
        return ProjectionResult(
            valid=False,
            projection=None,
            diagnostics=tuple(_copy_diagnostic(item) for item in loaded.diagnostics),
        )

    document = loaded.document
    data_ids = {record["id"] for record in document["data_nodes"]}
    diagnostics = []
    for operation_index, operation in enumerate(document["operations"]):
        for field in ("input_ids", "output_ids"):
            for reference_index, reference_id in enumerate(operation.get(field, [])):
                if reference_id not in data_ids:
                    diagnostics.append(
                        ComposedDiagnostic(
                            code="missing-reference",
                            path=(
                                f"operations[{operation_index}].{field}"
                                f"[{reference_index}]"
                            ),
                            message=(
                                f"missing data node ID {reference_id!r} "
                                f"referenced by {operation['id']!r}"
                            ),
                            source=source,
                        )
                    )

    if diagnostics:
        diagnostics.sort(key=lambda item: (item.path, item.code, item.message))
        return ProjectionResult(
            valid=False,
            projection=None,
            diagnostics=tuple(diagnostics),
        )

    operations = sorted(document["operations"], key=lambda record: record["id"])
    nodes = sorted(
        [
            {"id": record["id"], "kind": "data"}
            for record in document["data_nodes"]
        ]
        + [
            {"id": record["id"], "kind": "operation"}
            for record in operations
        ],
        key=lambda node: node["id"],
    )
    edges = []
    for operation in operations:
        operation_id = operation["id"]
        for data_id in operation.get("input_ids", []):
            edges.append(
                {"source": data_id, "target": operation_id, "kind": "input"}
            )
        for data_id in operation.get("output_ids", []):
            edges.append(
                {"source": operation_id, "target": data_id, "kind": "output"}
            )
    edges.sort(key=lambda edge: (edge["source"], edge["target"], edge["kind"]))

    return ProjectionResult(
        valid=True,
        projection={"data_flow": {"nodes": nodes, "edges": edges}},
        diagnostics=(),
    )


def _copy_diagnostic(diagnostic: Diagnostic) -> ComposedDiagnostic:
    return ComposedDiagnostic(
        code=diagnostic.code,
        path=diagnostic.path,
        message=diagnostic.message,
        source=diagnostic.source,
        line=diagnostic.line,
        column=diagnostic.column,
    )
