"""Explicitly unimplemented Phase-0 stub for alias traversal limits."""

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


def load_document(
    yaml_text: str,
    source: str,
    *,
    max_alias_depth: int,
    max_alias_expansions: int,
) -> LoadResult:
    """Remain unimplemented while expected behavior tests fail by assertion."""
    return LoadResult()
