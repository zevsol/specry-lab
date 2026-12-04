"""Isolated JSON canonicalization prototype."""

import json
from collections.abc import Iterable
from dataclasses import dataclass


_JSON_DECODER = json.JSONDecoder()


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    line: int | None = None
    column: int | None = None

    def __str__(self) -> str:
        location = "<input>"
        if self.line is not None:
            location += f":{self.line}:{self.column}"
        return f"{location}: {self.path}: {self.code}: {self.message}"


class CanonicalizationError(ValueError):
    def __init__(self, diagnostics: Iterable[Diagnostic]):
        self.diagnostics = tuple(sorted(diagnostics, key=_diagnostic_sort_key))
        super().__init__("\n".join(str(diagnostic) for diagnostic in self.diagnostics))


def canonicalize(source: str) -> str:
    try:
        document = json.loads(source)
    except json.JSONDecodeError as error:
        diagnostic = Diagnostic(
            code="invalid-json",
            path="$",
            message="invalid JSON syntax",
            line=error.lineno,
            column=error.colno,
        )
        raise CanonicalizationError((diagnostic,)) from None

    duplicates = _duplicate_key_diagnostics(source)
    if duplicates:
        raise CanonicalizationError(duplicates)

    return json.dumps(
        document,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ) + "\n"


def _duplicate_key_diagnostics(source: str) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    _scan_value(source, _skip_whitespace(source, 0), "$", diagnostics)
    return diagnostics


def _scan_value(
    source: str, index: int, path: str, diagnostics: list[Diagnostic]
) -> int:
    if source[index] == "{":
        return _scan_object(source, index, path, diagnostics)
    if source[index] == "[":
        return _scan_array(source, index, path, diagnostics)
    _, end = _JSON_DECODER.raw_decode(source, index)
    return end


def _scan_object(
    source: str, index: int, path: str, diagnostics: list[Diagnostic]
) -> int:
    index = _skip_whitespace(source, index + 1)
    if source[index] == "}":
        return index + 1

    keys = set()
    while True:
        key_start = index
        key, index = _JSON_DECODER.raw_decode(source, index)
        if key in keys:
            line, column = _line_and_column(source, key_start)
            diagnostics.append(
                Diagnostic(
                    code="duplicate-key",
                    path=path,
                    message=(
                        "duplicate object key "
                        + json.dumps(key, ensure_ascii=False)
                    ),
                    line=line,
                    column=column,
                )
            )
        else:
            keys.add(key)

        index = _skip_whitespace(source, index)
        index = _skip_whitespace(source, index + 1)
        index = _scan_value(
            source, index, f"{path}[{json.dumps(key, ensure_ascii=False)}]", diagnostics
        )
        index = _skip_whitespace(source, index)
        if source[index] == "}":
            return index + 1
        index = _skip_whitespace(source, index + 1)


def _scan_array(
    source: str, index: int, path: str, diagnostics: list[Diagnostic]
) -> int:
    index = _skip_whitespace(source, index + 1)
    if source[index] == "]":
        return index + 1

    item_index = 0
    while True:
        index = _scan_value(source, index, f"{path}[{item_index}]", diagnostics)
        index = _skip_whitespace(source, index)
        if source[index] == "]":
            return index + 1
        index = _skip_whitespace(source, index + 1)
        item_index += 1


def _skip_whitespace(source: str, index: int) -> int:
    while source[index] in " \t\r\n":
        index += 1
    return index


def _line_and_column(source: str, index: int) -> tuple[int, int]:
    line = source.count("\n", 0, index) + 1
    column = index - source.rfind("\n", 0, index)
    return line, column


def _diagnostic_sort_key(diagnostic: Diagnostic) -> tuple:
    return (
        diagnostic.line is None,
        diagnostic.line or 0,
        diagnostic.column is None,
        diagnostic.column or 0,
        diagnostic.code,
        diagnostic.path,
        diagnostic.message,
    )
