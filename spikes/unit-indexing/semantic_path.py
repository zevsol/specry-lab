"""范围及原始名称片段组成的可替换语义路径实验策略。"""

from dataclasses import dataclass
import unicodedata
from typing import Iterable, Tuple

from fixture import MockUnit


def normalize_semantic_value(value: str) -> str:
    return unicodedata.normalize("NFKC", value).casefold()


@dataclass(frozen=True)
class SemanticPathAssignment:
    unit: MockUnit
    scope_path: str
    name_fragment: str
    identifier: str

    @property
    def normalized_scope_path(self) -> str:
        return normalize_semantic_value(self.scope_path)

    @property
    def normalized_name_fragment(self) -> str:
        return normalize_semantic_value(self.name_fragment)

    @property
    def normalized_identifier(self) -> str:
        return normalize_semantic_value(self.identifier)


@dataclass(frozen=True)
class SemanticPathCollision:
    normalized_identifier: str
    unit_ids: Tuple[str, ...]
    raw_identifiers: Tuple[str, ...]


@dataclass(frozen=True)
class SemanticPathRename:
    unit_id: str
    previous_identifier: str
    current_identifier: str


@dataclass(frozen=True)
class SemanticPathImpact:
    renames: Tuple[SemanticPathRename, ...]
    unresolved_references: Tuple[str, ...]


def assign_semantic_paths(
    units: Iterable[MockUnit],
    *,
    separator: str = "/",
) -> Tuple[SemanticPathAssignment, ...]:
    if not separator:
        raise ValueError("separator must not be empty")

    return tuple(
        SemanticPathAssignment(
            unit=unit,
            scope_path=unit.scope,
            name_fragment=unit.display_name,
            identifier=f"{unit.scope}{separator}{unit.display_name}",
        )
        for unit in units
    )


def find_semantic_path_collisions(
    assignments: Iterable[SemanticPathAssignment],
) -> Tuple[SemanticPathCollision, ...]:
    groups = {}
    for assignment in assignments:
        groups.setdefault(assignment.normalized_identifier, []).append(assignment)

    return tuple(
        SemanticPathCollision(
            normalized_identifier=normalized_identifier,
            unit_ids=tuple(assignment.unit.id for assignment in group),
            raw_identifiers=tuple(assignment.identifier for assignment in group),
        )
        for normalized_identifier, group in groups.items()
        if len(group) > 1
    )


def compare_semantic_assignments(
    before: Iterable[SemanticPathAssignment],
    after: Iterable[SemanticPathAssignment],
) -> SemanticPathImpact:
    """比较路径改名，并列出归一化后仍无法解析的旧路径引用。"""
    before_by_unit = {assignment.unit.id: assignment for assignment in before}
    after = tuple(after)
    after_normalized_identifiers = {
        assignment.normalized_identifier for assignment in after
    }
    renames = tuple(
        SemanticPathRename(
            unit_id=assignment.unit.id,
            previous_identifier=before_by_unit[assignment.unit.id].identifier,
            current_identifier=assignment.identifier,
        )
        for assignment in after
        if assignment.unit.id in before_by_unit
        and before_by_unit[assignment.unit.id].identifier != assignment.identifier
    )
    unresolved_references = tuple(
        rename.previous_identifier
        for rename in renames
        if normalize_semantic_value(rename.previous_identifier)
        not in after_normalized_identifiers
    )
    return SemanticPathImpact(
        renames=renames,
        unresolved_references=unresolved_references,
    )
