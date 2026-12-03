from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from yaml.nodes import MappingNode, Node, SequenceNode


DEFAULT_MAX_SLICE_LINES = 50


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    source: str | None = None
    line: int | None = None
    column: int | None = None

    def __str__(self) -> str:
        location = self.source or "<input>"
        if self.line is not None:
            location += f":{self.line}:{self.column}"
        return f"{location}: {self.path}: {self.code}: {self.message}"


@dataclass(frozen=True)
class LoadResult:
    document: Any
    diagnostics: tuple[Diagnostic, ...]

    @property
    def valid(self) -> bool:
        return not self.diagnostics


def load_project(
    path: str | Path,
    *,
    max_slice_lines: int = DEFAULT_MAX_SLICE_LINES,
) -> LoadResult:
    source = Path(path)
    loader = yaml.SafeLoader(source.read_text(encoding="utf-8"))
    try:
        node = loader.get_single_node()
        if node is None:
            document = None
            locations = {}
        else:
            document = loader.construct_document(node)
            locations = {}
            _index_locations(node, "$", locations, set())
    except yaml.MarkedYAMLError as error:
        mark = error.problem_mark or error.context_mark
        diagnostic = Diagnostic(
            code="invalid-yaml",
            path="$",
            message=error.problem or str(error),
            source=str(source),
            line=mark.line + 1 if mark else None,
            column=mark.column + 1 if mark else None,
        )
        return LoadResult(None, (diagnostic,))
    except yaml.YAMLError as error:
        return LoadResult(
            None,
            (Diagnostic("invalid-yaml", "$", str(error), str(source)),),
        )
    finally:
        loader.dispose()

    return LoadResult(
        document,
        _validate_project(document, str(source), locations, max_slice_lines),
    )


def validate_project(
    document: Any,
    *,
    max_slice_lines: int = DEFAULT_MAX_SLICE_LINES,
) -> tuple[Diagnostic, ...]:
    return _validate_project(document, None, {}, max_slice_lines)


def _validate_project(
    document: Any,
    source: str | None,
    locations: dict[str, tuple[int, int]],
    max_slice_lines: int,
) -> tuple[Diagnostic, ...]:
    if type(max_slice_lines) is not int or max_slice_lines < 0:
        raise ValueError("max_slice_lines must be a non-negative integer")

    if not isinstance(document, dict):
        return (
            _diagnostic(
                "invalid-schema",
                "$",
                "top level must be a mapping",
                source,
                locations,
            ),
        )

    diagnostics: list[Diagnostic] = []
    collections: dict[str, list[Any]] = {}
    for name in ("operations", "data_nodes", "slices"):
        records = document.get(name)
        if not isinstance(records, list):
            diagnostics.append(
                _diagnostic(
                    "invalid-schema",
                    name,
                    f"{name} must be a list",
                    source,
                    locations,
                    location_path=name if name in document else "$",
                )
            )
            collections[name] = []
        else:
            collections[name] = records

    defined_ids = {name: set() for name in collections}
    first_definitions: dict[str, str] = {}

    for name, records in collections.items():
        for index, record in enumerate(records):
            record_path = f"{name}[{index}]"
            if not isinstance(record, dict):
                diagnostics.append(
                    _diagnostic(
                        "invalid-schema",
                        record_path,
                        "record must be a mapping",
                        source,
                        locations,
                    )
                )
                continue

            id_path = f"{record_path}.id"
            record_id = record.get("id")
            if record_id is None or (
                isinstance(record_id, str) and not record_id.strip()
            ):
                diagnostics.append(
                    _diagnostic(
                        "missing-id",
                        id_path,
                        f"record {record_path} requires a non-empty string ID",
                        source,
                        locations,
                        location_path=id_path if "id" in record else record_path,
                    )
                )
                continue
            if not isinstance(record_id, str):
                diagnostics.append(
                    _diagnostic(
                        "invalid-id",
                        id_path,
                        "ID must be a string",
                        source,
                        locations,
                    )
                )
                continue

            defined_ids[name].add(record_id)
            if record_id in first_definitions:
                first_path = first_definitions[record_id]
                diagnostics.append(
                    _diagnostic(
                        "duplicate-id",
                        id_path,
                        f"duplicate ID {record_id!r}; first defined at {first_path}",
                        source,
                        locations,
                    )
                )
            else:
                first_definitions[record_id] = id_path

    for index, record in enumerate(collections["operations"]):
        if not isinstance(record, dict):
            continue
        if "parent_id" in record and record["parent_id"] is not None:
            diagnostics.extend(
                _validate_reference(
                    record,
                    record["parent_id"],
                    f"operations[{index}].parent_id",
                    "operations",
                    "operation",
                    defined_ids,
                    source,
                    locations,
                )
            )
        for field in ("input_ids", "output_ids"):
            diagnostics.extend(
                _validate_reference_list(
                    record,
                    field,
                    f"operations[{index}]",
                    "data_nodes",
                    "data node",
                    defined_ids,
                    source,
                    locations,
                )
            )

    for index, record in enumerate(collections["slices"]):
        if isinstance(record, dict):
            diagnostics.extend(
                _validate_reference_list(
                    record,
                    "operation_ids",
                    f"slices[{index}]",
                    "operations",
                    "operation",
                    defined_ids,
                    source,
                    locations,
                )
            )
            diagnostics.extend(
                _validate_slice_size(
                    record,
                    f"slices[{index}]",
                    max_slice_lines,
                    source,
                    locations,
                )
            )

    return tuple(diagnostics)


def _validate_slice_size(
    record: dict[str, Any],
    record_path: str,
    max_slice_lines: int,
    source: str | None,
    locations: dict[str, tuple[int, int]],
) -> tuple[Diagnostic, ...]:
    if "line_count" not in record:
        return ()

    path = f"{record_path}.line_count"
    line_count = record["line_count"]
    if type(line_count) is not int or line_count < 0:
        return (
            _diagnostic(
                "invalid-schema",
                path,
                "line_count must be a non-negative integer",
                source,
                locations,
            ),
        )
    if line_count <= max_slice_lines:
        return ()

    slice_id = record.get("id")
    owner = f" for slice {slice_id!r}" if isinstance(slice_id, str) else ""
    return (
        _diagnostic(
            "slice-too-large",
            path,
            f"slice has {line_count} lines; maximum is {max_slice_lines}{owner}",
            source,
            locations,
        ),
    )


def _validate_reference_list(
    record: dict[str, Any],
    field: str,
    record_path: str,
    target_collection: str,
    target_label: str,
    defined_ids: dict[str, set[str]],
    source: str | None,
    locations: dict[str, tuple[int, int]],
) -> tuple[Diagnostic, ...]:
    if field not in record:
        return ()

    field_path = f"{record_path}.{field}"
    references = record[field]
    if not isinstance(references, list):
        return (
            _diagnostic(
                "invalid-schema",
                field_path,
                f"{field} must be a list",
                source,
                locations,
            ),
        )

    diagnostics: list[Diagnostic] = []
    for index, reference_id in enumerate(references):
        diagnostics.extend(
            _validate_reference(
                record,
                reference_id,
                f"{field_path}[{index}]",
                target_collection,
                target_label,
                defined_ids,
                source,
                locations,
            )
        )
    return tuple(diagnostics)


def _validate_reference(
    record: dict[str, Any],
    reference_id: Any,
    path: str,
    target_collection: str,
    target_label: str,
    defined_ids: dict[str, set[str]],
    source: str | None,
    locations: dict[str, tuple[int, int]],
) -> tuple[Diagnostic, ...]:
    if not isinstance(reference_id, str) or not reference_id:
        return (
            _diagnostic(
                "invalid-reference",
                path,
                f"{target_label} reference must be a non-empty string ID",
                source,
                locations,
            ),
        )
    if reference_id in defined_ids[target_collection]:
        return ()

    owner_id = record.get("id")
    owner = f" referenced by {owner_id!r}" if isinstance(owner_id, str) else ""
    return (
        _diagnostic(
            "missing-reference",
            path,
            f"missing {target_label} ID {reference_id!r}{owner}",
            source,
            locations,
        ),
    )


def _diagnostic(
    code: str,
    path: str,
    message: str,
    source: str | None,
    locations: dict[str, tuple[int, int]],
    location_path: str | None = None,
) -> Diagnostic:
    line, column = locations.get(location_path or path, (None, None))
    return Diagnostic(code, path, message, source, line, column)


def _index_locations(
    node: Node,
    path: str,
    locations: dict[str, tuple[int, int]],
    seen: set[int],
) -> None:
    if id(node) in seen:
        return
    seen.add(id(node))
    locations[path] = (node.start_mark.line + 1, node.start_mark.column + 1)

    if isinstance(node, MappingNode):
        for key_node, value_node in node.value:
            key = key_node.value
            child_path = key if path == "$" else f"{path}.{key}"
            _index_locations(value_node, child_path, locations, seen)
    elif isinstance(node, SequenceNode):
        for index, child_node in enumerate(node.value):
            child_path = f"[{index}]" if path == "$" else f"{path}[{index}]"
            _index_locations(child_node, child_path, locations, seen)
