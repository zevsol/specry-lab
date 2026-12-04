"""Replaceable Phase-0 prototype for multi-document separator semantics."""

from dataclasses import dataclass, field

import yaml
from yaml.events import DocumentStartEvent


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    source: str
    line: int
    column: int

    def __str__(self) -> str:
        return (
            f"{self.source}:{self.line}:{self.column}: "
            f"{self.path}: {self.code}: {self.message}"
        )


@dataclass
class LoadResult:
    valid: bool | None = None
    document: object = None
    diagnostics: list[Diagnostic] = field(default_factory=list)


def _invalid_yaml_diagnostic(
    error: yaml.YAMLError, source: str
) -> Diagnostic:
    mark = getattr(error, "problem_mark", None)
    return Diagnostic(
        code="invalid-yaml",
        path="",
        message="YAML input could not be loaded safely",
        source=source,
        line=mark.line + 1 if mark is not None else 1,
        column=mark.column + 1 if mark is not None else 1,
    )


def load_document(yaml_text: str, source: str) -> LoadResult:
    try:
        document_starts = [
            event
            for event in yaml.parse(yaml_text, Loader=yaml.SafeLoader)
            if isinstance(event, DocumentStartEvent)
        ]
        if len(document_starts) > 1:
            diagnostics = []
            for index, event in enumerate(document_starts[1:], start=1):
                mark = event.start_mark
                diagnostics.append(
                    Diagnostic(
                        code="multiple-documents",
                        path=f"documents[{index}]",
                        message=(
                            "additional document is not allowed; "
                            "expected a single document"
                        ),
                        source=source,
                        line=mark.line + 1,
                        column=mark.column + 1,
                    )
                )
            diagnostics.sort(
                key=lambda item: (
                    item.line,
                    item.column,
                    item.path,
                    item.code,
                    item.message,
                )
            )
            return LoadResult(valid=False, diagnostics=diagnostics)
        return LoadResult(valid=True, document=yaml.safe_load(yaml_text))
    except yaml.YAMLError as error:
        return LoadResult(
            valid=False,
            diagnostics=[_invalid_yaml_diagnostic(error, source)],
        )
