"""Replaceable Phase-0 contract stub; behavior is intentionally unimplemented."""

from dataclasses import dataclass, field


@dataclass
class LoadResult:
    valid: bool | None = None
    document: object = None
    diagnostics: list[object] = field(default_factory=list)


def load_document(yaml_text: str, source: str) -> LoadResult:
    """Return a placeholder until the deterministic behavior is implemented."""
    return LoadResult()
