"""Isolated YAML canonicalization prototype."""

from collections.abc import Iterable
from dataclasses import dataclass

import yaml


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
        document = yaml.safe_load(source)
    except yaml.MarkedYAMLError as error:
        raise CanonicalizationError((_diagnostic_from_yaml_error(error),)) from None
    except yaml.YAMLError:
        diagnostic = Diagnostic("invalid-yaml", "$", "invalid YAML syntax")
        raise CanonicalizationError((diagnostic,)) from None

    return yaml.safe_dump(
        document,
        allow_unicode=True,
        sort_keys=True,
        line_break="\n",
    )


def _diagnostic_from_yaml_error(error: yaml.MarkedYAMLError) -> Diagnostic:
    mark = error.problem_mark or error.context_mark
    message = "invalid YAML syntax"
    if (
        error.context == "while parsing a flow sequence"
        and error.problem == "expected ',' or ']', but got '<stream end>'"
    ):
        message = "unclosed flow sequence; expected ',' or ']' before end of input"

    return Diagnostic(
        code="invalid-yaml",
        path="$",
        message=message,
        line=mark.line + 1 if mark else None,
        column=mark.column + 1 if mark else None,
    )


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
