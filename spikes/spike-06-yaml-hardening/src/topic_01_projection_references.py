from dataclasses import dataclass

import yaml
from yaml.events import (
    AliasEvent,
    MappingEndEvent,
    MappingStartEvent,
    ScalarEvent,
    SequenceEndEvent,
    SequenceStartEvent,
)

from 重复_mapping_key_的拒绝与定位 import (
    Diagnostic,
    diagnostic_value,
    input_size_diagnostic,
    load_document,
)


ALIAS_DEPTH_LIMIT = 2
DIAGNOSTIC_LIMIT = 8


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
    size_diagnostic = input_size_diagnostic(yaml_text, source)
    if size_diagnostic is not None:
        return _reject([_copy_diagnostic(size_diagnostic)])

    try:
        alias_diagnostic = _find_alias_depth_diagnostic(yaml_text, source)
    except yaml.YAMLError as error:
        return _reject([_invalid_yaml_diagnostic(error, source)])
    if alias_diagnostic is not None:
        return _reject([alias_diagnostic])

    loaded = load_document(yaml_text, source)
    if loaded.diagnostics:
        return _reject([_copy_diagnostic(item) for item in loaded.diagnostics])

    document = loaded.document
    diagnostics = validate_document(document, source)
    if diagnostics:
        return _reject(diagnostics)

    return ProjectionResult(
        valid=True,
        projection=project_document(document),
        diagnostics=(),
    )


def validate_document(
    document: object, source: str
) -> list[ComposedDiagnostic]:
    diagnostics = _validate_document(document, source)
    if diagnostics:
        return diagnostics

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
                                "missing data node ID "
                                f"{diagnostic_value(reference_id)!r} referenced "
                                f"by {diagnostic_value(operation['id'])!r}"
                            ),
                            source=source,
                        )
                    )

    return diagnostics


def project_document(document: object) -> dict[str, object]:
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

    return {"data_flow": {"nodes": nodes, "edges": edges}}


def _reject(diagnostics: list[ComposedDiagnostic]) -> ProjectionResult:
    ordered = sorted(
        diagnostics,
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


def _invalid_yaml_diagnostic(
    error: yaml.YAMLError, source: str
) -> ComposedDiagnostic:
    mark = getattr(error, "problem_mark", None)
    return ComposedDiagnostic(
        code="invalid-yaml",
        path="",
        message="YAML input could not be loaded safely",
        source=source,
        line=mark.line + 1 if mark is not None else None,
        column=mark.column + 1 if mark is not None else None,
    )


def _find_alias_depth_diagnostic(
    yaml_text: str, source: str
) -> ComposedDiagnostic | None:
    loader = yaml.SafeLoader(yaml_text)
    anchors: dict[str, int] = {}
    containers: list[dict[str, object]] = []
    try:
        while loader.check_event():
            event = loader.get_event()
            if isinstance(event, (MappingStartEvent, SequenceStartEvent)):
                containers.append({"anchor": event.anchor, "depth": 0})
            elif isinstance(event, (MappingEndEvent, SequenceEndEvent)):
                frame = containers.pop()
                if frame["anchor"] is not None:
                    anchors[frame["anchor"]] = frame["depth"]
            elif isinstance(event, ScalarEvent):
                if event.anchor is not None:
                    anchors[event.anchor] = 0
            elif isinstance(event, AliasEvent):
                mark = event.start_mark
                display_anchor = diagnostic_value(event.anchor)
                if any(
                    frame["anchor"] == event.anchor for frame in containers
                ):
                    return ComposedDiagnostic(
                        code="alias-depth-exceeded",
                        path="",
                        message=(
                            f"cyclic alias {display_anchor!r} exceeds depth "
                            f"limit {ALIAS_DEPTH_LIMIT}"
                        ),
                        source=source,
                        line=mark.line + 1,
                        column=mark.column + 1,
                    )

                depth = anchors[event.anchor] + 1
                for frame in containers:
                    frame["depth"] = max(frame["depth"], depth)
                if depth > ALIAS_DEPTH_LIMIT:
                    return ComposedDiagnostic(
                        code="alias-depth-exceeded",
                        path="",
                        message=(
                            f"alias {display_anchor!r} expands to depth {depth}; "
                            f"limit is {ALIAS_DEPTH_LIMIT}"
                        ),
                        source=source,
                        line=mark.line + 1,
                        column=mark.column + 1,
                    )
    finally:
        loader.dispose()
    return None


def _validate_document(
    document: object, source: str
) -> list[ComposedDiagnostic]:
    if not isinstance(document, dict):
        return [_invalid_type("", "mapping", document, source)]

    diagnostics = []
    data_nodes = document.get("data_nodes")
    if not isinstance(data_nodes, list):
        diagnostics.append(
            _invalid_type("data_nodes", "sequence", data_nodes, source)
        )
    else:
        for index, record in enumerate(data_nodes):
            path = f"data_nodes[{index}]"
            if not isinstance(record, dict):
                diagnostics.append(
                    _invalid_type(path, "mapping", record, source)
                )
            elif not isinstance(record.get("id"), str):
                diagnostics.append(
                    _invalid_type(f"{path}.id", "string", record.get("id"), source)
                )

    operations = document.get("operations")
    if not isinstance(operations, list):
        diagnostics.append(
            _invalid_type("operations", "sequence", operations, source)
        )
    else:
        for operation_index, operation in enumerate(operations):
            path = f"operations[{operation_index}]"
            if not isinstance(operation, dict):
                diagnostics.append(
                    _invalid_type(path, "mapping", operation, source)
                )
                continue
            if not isinstance(operation.get("id"), str):
                diagnostics.append(
                    _invalid_type(
                        f"{path}.id", "string", operation.get("id"), source
                    )
                )
            for field in ("input_ids", "output_ids"):
                references = operation.get(field, [])
                field_path = f"{path}.{field}"
                if not isinstance(references, list):
                    diagnostics.append(
                        _invalid_type(field_path, "sequence", references, source)
                    )
                    continue
                for reference_index, reference_id in enumerate(references):
                    if not isinstance(reference_id, str):
                        diagnostics.append(
                            _invalid_type(
                                f"{field_path}[{reference_index}]",
                                "string",
                                reference_id,
                                source,
                            )
                        )

    return diagnostics


def _invalid_type(
    path: str, expected: str, value: object, source: str
) -> ComposedDiagnostic:
    return ComposedDiagnostic(
        code="invalid-type",
        path=path,
        message=(
            f"expected {expected} at {path or '<document>'}, "
            f"got {_type_name(value)}"
        ),
        source=source,
    )


def _type_name(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, dict):
        return "mapping"
    if isinstance(value, list):
        return "sequence"
    if isinstance(value, str):
        return "string"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "float"
    return type(value).__name__


def _copy_diagnostic(diagnostic: Diagnostic) -> ComposedDiagnostic:
    return ComposedDiagnostic(
        code=diagnostic.code,
        path=diagnostic.path,
        message=diagnostic.message,
        source=diagnostic.source,
        line=diagnostic.line,
        column=diagnostic.column,
    )
