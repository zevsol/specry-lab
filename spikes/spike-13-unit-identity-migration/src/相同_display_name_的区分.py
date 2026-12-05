"""相同 display name 区分的可替换实验接口。"""

from dataclasses import dataclass
from pathlib import Path
import sys

_UNIT_INDEXING_DIR = Path(__file__).resolve().parents[2] / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from fixture import MockUnit  # noqa: E402
from opaque_alias import OpaqueAliasIndex, assign_opaque_ids  # noqa: E402


@dataclass(frozen=True)
class DisplayNameDiagnostic:
    code: str
    location: str
    message: str


class DisplayNameDistinctionError(ValueError):
    def __init__(self, diagnostics):
        self.diagnostics = diagnostics
        super().__init__("\n".join(
            f"{diagnostic.code} at {diagnostic.location}: {diagnostic.message}"
            for diagnostic in diagnostics
        ))


def _diagnose_boundaries(fixture):
    diagnostics = []
    if not 1 <= fixture["id_length"] <= 64:
        diagnostics.append(DisplayNameDiagnostic(
            code="DISPLAY_NAME_ID_LENGTH_OUT_OF_RANGE",
            location="id_length",
            message="id_length must be between 1 and 64",
        ))

    for index, snapshot in enumerate(fixture["units"]):
        if snapshot["display_name"] == "":
            diagnostics.append(DisplayNameDiagnostic(
                code="DISPLAY_NAME_EMPTY",
                location=f"units[{index}].display_name",
                message="display name must be a non-empty string",
            ))

    return tuple(sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic.location,
            diagnostic.code,
            diagnostic.message,
        ),
    ))


def _diagnose_duplicate_identifiers(assignments):
    first_locations = {}
    diagnostics = []
    for index, assignment in enumerate(assignments):
        identifier = assignment.identifier
        location = f"units[{index}].id"
        if identifier not in first_locations:
            first_locations[identifier] = location
            continue
        diagnostics.append(DisplayNameDiagnostic(
            code="DISPLAY_NAME_DUPLICATE_IDENTIFIER",
            location=location,
            message=(
                f"duplicate derived identifier {identifier!r} for unit id "
                f"{assignment.unit.id!r}; first defined at "
                f"{first_locations[identifier]}"
            ),
        ))

    return tuple(sorted(
        diagnostics,
        key=lambda diagnostic: (
            diagnostic.location,
            diagnostic.code,
            diagnostic.message,
        ),
    ))


def _make_unit(snapshot):
    return MockUnit(
        id=snapshot["id"],
        scenario=snapshot["scenario"],
        candidate_type=snapshot["candidate_type"],
        display_name=snapshot["display_name"],
        scope=snapshot["scope"],
        aliases=tuple(snapshot["aliases"]),
        related_ids=tuple(snapshot["related_ids"]),
    )


def run_display_name_distinction(fixture):
    diagnostics = _diagnose_boundaries(fixture)
    if diagnostics:
        raise DisplayNameDistinctionError(diagnostics)

    units = tuple(_make_unit(snapshot) for snapshot in fixture["units"])
    assignments = assign_opaque_ids(units, id_length=fixture["id_length"])
    diagnostics = _diagnose_duplicate_identifiers(assignments)
    if diagnostics:
        raise DisplayNameDistinctionError(diagnostics)
    index = OpaqueAliasIndex(assignments)

    queries = {
        alias: list(index.query(alias))
        for alias in fixture["expected"]["index"]["queries"]
    }
    collisions = [
        {
            "normalized_alias": collision.normalized_alias,
            "unit_ids": list(collision.unit_ids),
            "identifiers": list(collision.identifiers),
            "raw_aliases": list(collision.raw_aliases),
        }
        for collision in index.find_collisions()
    ]

    return {
        "assignments": [
            {
                "unit_id": assignment.unit.id,
                "identifier": assignment.identifier,
            }
            for assignment in assignments
        ],
        "index": {
            "queries": queries,
            "collisions": collisions,
        },
    }
