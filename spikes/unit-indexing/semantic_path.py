"""范围及原始名称片段组成的可替换语义路径实验策略。"""

from dataclasses import dataclass
from typing import Iterable, Tuple

from fixture import MockUnit


@dataclass(frozen=True)
class SemanticPathAssignment:
    unit: MockUnit
    scope_path: str
    name_fragment: str
    identifier: str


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
