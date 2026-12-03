"""稳定不透明 ID 与可修改别名索引的可替换实验策略。"""

from dataclasses import dataclass
import hashlib
import unicodedata
from typing import Dict, Iterable, List, Tuple

from fixture import MockUnit


def normalize_alias(value: str) -> str:
    return unicodedata.normalize("NFKC", value).casefold()


def make_opaque_id(unit_id: str, *, length: int = 12) -> str:
    if not unit_id:
        raise ValueError("unit_id must not be empty")
    if not 1 <= length <= 64:
        raise ValueError("length must be between 1 and 64")
    return hashlib.sha256(unit_id.encode("utf-8")).hexdigest()[:length]


@dataclass(frozen=True)
class OpaqueAliasAssignment:
    unit: MockUnit
    identifier: str


@dataclass(frozen=True)
class OpaqueAliasCollision:
    normalized_alias: str
    unit_ids: Tuple[str, ...]
    identifiers: Tuple[str, ...]
    raw_aliases: Tuple[str, ...]


def assign_opaque_ids(
    units: Iterable[MockUnit],
    *,
    id_length: int = 12,
) -> Tuple[OpaqueAliasAssignment, ...]:
    return tuple(
        OpaqueAliasAssignment(
            unit=unit,
            identifier=make_opaque_id(unit.id, length=id_length),
        )
        for unit in units
    )


class OpaqueAliasIndex:
    def __init__(self, assignments: Iterable[OpaqueAliasAssignment]):
        assignments = tuple(assignments)
        self._assignments: Dict[str, OpaqueAliasAssignment] = {}
        self._aliases: Dict[str, List[str]] = {}
        self._alias_to_ids: Dict[str, List[str]] = {}

        for assignment in assignments:
            if assignment.identifier in self._assignments:
                raise ValueError("duplicate opaque identifier")
            self._assignments[assignment.identifier] = assignment
            self._aliases[assignment.identifier] = []

        for assignment in assignments:
            self.add_alias(assignment.identifier, assignment.unit.display_name)
            for alias in assignment.unit.aliases:
                self.add_alias(assignment.identifier, alias)

    def add_alias(self, identifier: str, alias: str) -> None:
        self._require_identifier(identifier)
        if not alias:
            raise ValueError("alias must not be empty")

        normalized = normalize_alias(alias)
        if normalized in {
            normalize_alias(existing) for existing in self._aliases[identifier]
        }:
            return

        self._aliases[identifier].append(alias)
        self._alias_to_ids.setdefault(normalized, []).append(identifier)

    def remove_alias(self, identifier: str, alias: str) -> None:
        self._require_identifier(identifier)
        normalized = normalize_alias(alias)
        remaining = [
            existing
            for existing in self._aliases[identifier]
            if normalize_alias(existing) != normalized
        ]
        if len(remaining) == len(self._aliases[identifier]):
            return

        self._aliases[identifier] = remaining
        identifiers = self._alias_to_ids[normalized]
        identifiers.remove(identifier)
        if not identifiers:
            del self._alias_to_ids[normalized]

    def aliases_for(self, identifier: str) -> Tuple[str, ...]:
        self._require_identifier(identifier)
        return tuple(self._aliases[identifier])

    def find_collisions(self) -> Tuple[OpaqueAliasCollision, ...]:
        collisions = []
        for normalized_alias, identifiers in self._alias_to_ids.items():
            if len(identifiers) < 2:
                continue
            raw_aliases = tuple(
                next(
                    alias
                    for alias in self._aliases[identifier]
                    if normalize_alias(alias) == normalized_alias
                )
                for identifier in identifiers
            )
            collisions.append(
                OpaqueAliasCollision(
                    normalized_alias=normalized_alias,
                    unit_ids=tuple(
                        self._assignments[identifier].unit.id
                        for identifier in identifiers
                    ),
                    identifiers=tuple(identifiers),
                    raw_aliases=raw_aliases,
                )
            )
        return tuple(collisions)

    def query(self, alias: str) -> Tuple[str, ...]:
        return tuple(self._alias_to_ids.get(normalize_alias(alias), ()))

    def _require_identifier(self, identifier: str) -> None:
        if identifier not in self._assignments:
            raise KeyError(identifier)
