"""范围路径加局部顺序号的可替换实验策略。"""

from dataclasses import dataclass
from typing import Dict, Iterable, Tuple

from fixture import MockUnit


@dataclass(frozen=True)
class HierarchicalAssignment:
    unit: MockUnit
    scope_path: str
    sequence: int
    identifier: str


@dataclass(frozen=True)
class HierarchicalReassignment:
    unit_id: str
    previous_identifier: str
    current_identifier: str


@dataclass(frozen=True)
class HierarchicalReferenceCollision:
    identifier: str
    previous_unit_id: str
    current_unit_id: str


@dataclass(frozen=True)
class HierarchicalImpact:
    reassignments: Tuple[HierarchicalReassignment, ...]
    reference_collisions: Tuple[HierarchicalReferenceCollision, ...]


def assign_hierarchical_numbers(
    units: Iterable[MockUnit],
    *,
    separator: str = "#",
    sequence_width: int = 3,
) -> Tuple[HierarchicalAssignment, ...]:
    if not separator:
        raise ValueError("separator must not be empty")
    if sequence_width < 1:
        raise ValueError("sequence_width must be positive")

    next_sequences: Dict[str, int] = {}
    assignments = []
    for unit in units:
        sequence = next_sequences.get(unit.scope, 0) + 1
        next_sequences[unit.scope] = sequence
        assignments.append(
            HierarchicalAssignment(
                unit=unit,
                scope_path=unit.scope,
                sequence=sequence,
                identifier=f"{unit.scope}{separator}{sequence:0{sequence_width}d}",
            )
        )
    return tuple(assignments)


def compare_hierarchical_assignments(
    before: Iterable[HierarchicalAssignment],
    after: Iterable[HierarchicalAssignment],
) -> HierarchicalImpact:
    """比较对象重排，以及相同编号跨快照指向不同对象的旧引用碰撞。"""
    before = tuple(before)
    before_by_unit = {
        assignment.unit.id: assignment.identifier for assignment in before
    }
    before_by_identifier = {
        assignment.identifier: assignment.unit.id for assignment in before
    }
    after = tuple(after)

    reassignments = tuple(
        HierarchicalReassignment(
            unit_id=assignment.unit.id,
            previous_identifier=before_by_unit[assignment.unit.id],
            current_identifier=assignment.identifier,
        )
        for assignment in after
        if assignment.unit.id in before_by_unit
        and before_by_unit[assignment.unit.id] != assignment.identifier
    )
    reference_collisions = tuple(
        HierarchicalReferenceCollision(
            identifier=assignment.identifier,
            previous_unit_id=before_by_identifier[assignment.identifier],
            current_unit_id=assignment.unit.id,
        )
        for assignment in after
        if assignment.identifier in before_by_identifier
        and before_by_identifier[assignment.identifier] != assignment.unit.id
    )
    return HierarchicalImpact(
        reassignments=reassignments,
        reference_collisions=reference_collisions,
    )
