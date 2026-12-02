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
