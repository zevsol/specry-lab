from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable, TypeAlias


@dataclass(frozen=True)
class RuleResult:
    rule_id: str
    explanation: str


@dataclass(frozen=True)
class Diagnostic:
    rule_id: str
    path: str
    explanation: str


Rule: TypeAlias = Callable[[PurePosixPath], Iterable[RuleResult]]


def scan(root: Path, rules: Iterable[Rule]) -> list[Diagnostic]:
    enabled_rules = tuple(rules)
    paths = sorted(
        (
            PurePosixPath(path.relative_to(root).as_posix())
            for path in root.rglob("*")
        ),
        key=lambda path: path.as_posix(),
    )
    diagnostics = [
        Diagnostic(result.rule_id, path.as_posix(), result.explanation)
        for path in paths
        for rule in enabled_rules
        for result in rule(path)
    ]
    return sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic.path,
            diagnostic.rule_id,
            diagnostic.explanation,
        ),
    )
