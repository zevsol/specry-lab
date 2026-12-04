from dataclasses import dataclass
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
    return LoadResult(
        document=None,
        diagnostics=(
            Diagnostic(
                code="not_implemented",
                path="$",
                message="查看既有 YAML 的入口尚未实现。",
                source=str(Path(path)),
            ),
        ),
    )
