"""Replaceable Phase-0 prototype with explicitly unimplemented behavior."""

from dataclasses import dataclass, field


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


def load_document(yaml_text: str, source: str) -> LoadResult:
    """Return an empty result while separator semantics are unimplemented."""
    return LoadResult()
