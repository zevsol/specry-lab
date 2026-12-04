from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

DEFAULT_MAX_SLICE_LINES = 50


@dataclass(frozen=True)
class Diagnostic:
    code: str
    path: str
    message: str
    source: str | None = None
    line: int | None = None
    column: int | None = None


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
    with Path(path).open(encoding="utf-8") as stream:
        document = json.load(stream)
    return LoadResult(document=document, diagnostics=())
