import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable, Iterable, TypeAlias


IDENTIFIER_FORMAT = "SK-[0-9]{2}"
IDENTIFIER_PATTERN = re.compile(IDENTIFIER_FORMAT)


@dataclass(frozen=True)
class RuleResult:
    rule_id: str
    explanation: str


@dataclass(frozen=True)
class Diagnostic:
    rule_id: str
    path: str
    explanation: str
    outcome: str = "reject"


@dataclass(frozen=True)
class LintEntry:
    path: PurePosixPath
    identifier: str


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


def lint_entries(
    entries: Iterable[LintEntry],
    *,
    max_path_length: int | None = None,
    ambiguous_names: Iterable[str] = (),
) -> list[Diagnostic]:
    materialized = tuple(entries)
    configured_ambiguous_names = frozenset(ambiguous_names)
    diagnostics = [
        Diagnostic(
            "PL001",
            entry.path.as_posix(),
            f"identifier {entry.identifier!r} must fully match {IDENTIFIER_FORMAT}",
        )
        for entry in materialized
        if IDENTIFIER_PATTERN.fullmatch(entry.identifier) is None
    ]

    scoped_entries: dict[tuple[PurePosixPath, str], list[LintEntry]] = {}
    for entry in materialized:
        key = (entry.path.parent, entry.identifier)
        scoped_entries.setdefault(key, []).append(entry)
    for (parent, identifier), duplicates in scoped_entries.items():
        if len(duplicates) < 2:
            continue
        explanation = (
            f"identifier {identifier} is duplicated in parent scope {parent.as_posix()}"
        )
        diagnostics.extend(
            Diagnostic("PL002", entry.path.as_posix(), explanation)
            for entry in duplicates
        )

    if max_path_length is not None:
        for entry in materialized:
            path = entry.path.as_posix()
            actual_length = len(path)
            if actual_length > max_path_length:
                diagnostics.append(
                    Diagnostic(
                        "PL003",
                        path,
                        f"path length {actual_length} exceeds configured maximum "
                        f"{max_path_length} Unicode code points",
                    )
                )

    diagnostics.extend(
        Diagnostic(
            "PL004",
            entry.path.as_posix(),
            f"semantic name {entry.path.name!r} requires manual meaning confirmation",
            outcome="ambiguous",
        )
        for entry in materialized
        if entry.path.name in configured_ambiguous_names
    )

    return sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic.path,
            diagnostic.rule_id,
            diagnostic.explanation,
        ),
    )
