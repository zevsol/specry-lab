"""稳定 ID 不变量的可替换实验接口。"""

from dataclasses import asdict, dataclass
from pathlib import Path
import sys

_UNIT_INDEXING_DIR = Path(__file__).resolve().parents[2] / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from fixture import MockUnit  # noqa: E402
from opaque_alias import OpaqueAliasIndex, assign_opaque_ids  # noqa: E402


@dataclass(frozen=True)
class StableIdDiagnostic:
    code: str
    location: str
    message: str


class StableIdInvariantError(ValueError):
    def __init__(self, diagnostics):
        self.diagnostics = diagnostics
        super().__init__("\n".join(
            f"{diagnostic.code} at {diagnostic.location}: {diagnostic.message}"
            for diagnostic in diagnostics
        ))


def _diagnose_stable_ids(fixture):
    diagnostics = []
    id_length = fixture["id_length"]
    if not 1 <= id_length <= 64:
        diagnostics.append(StableIdDiagnostic(
            code="STABLE_ID_LENGTH_OUT_OF_RANGE",
            location="id_length",
            message="id_length must be between 1 and 64",
        ))

    snapshot_ids = {}
    for snapshot_name in ("before", "after"):
        location = f"snapshots.{snapshot_name}.id"
        unit_id = fixture["snapshots"][snapshot_name]["id"]
        snapshot_ids[snapshot_name] = unit_id
        if unit_id == "":
            diagnostics.append(StableIdDiagnostic(
                code="STABLE_ID_EMPTY",
                location=location,
                message="unit id must be a non-empty string",
            ))

    before_id = snapshot_ids["before"]
    after_id = snapshot_ids["after"]
    if before_id != after_id:
        diagnostics.append(StableIdDiagnostic(
            code="STABLE_ID_MISMATCH",
            location="snapshots.after.id",
            message=(
                "expected snapshots.after.id to equal snapshots.before.id "
                f"({before_id!r}), got {after_id!r}"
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


def run_stable_id_invariant(fixture):
    diagnostics = _diagnose_stable_ids(fixture)
    if diagnostics:
        raise StableIdInvariantError(diagnostics)

    id_length = fixture["id_length"]
    before = _make_unit(fixture["snapshots"]["before"])
    after = _make_unit(fixture["snapshots"]["after"])
    before_assignment = assign_opaque_ids((before,), id_length=id_length)[0]
    after_assignment = assign_opaque_ids((after,), id_length=id_length)[0]

    index = OpaqueAliasIndex((after_assignment,))
    expected = fixture["expected"]
    queries = {
        alias: list(index.query(alias))
        for alias in expected["after_index"]["queries"]
    }
    collisions = [asdict(collision) for collision in index.find_collisions()]

    removal = expected["after_alias_removal"]
    index.remove_alias(after_assignment.identifier, removal["removed_alias"])

    return {
        "before_identifier": before_assignment.identifier,
        "after_identifier": after_assignment.identifier,
        "after_index": {
            "queries": queries,
            "collisions": collisions,
        },
        "after_alias_removal": {
            "removed_alias": removal["removed_alias"],
            "query": removal["query"],
            "identifiers": list(index.query(removal["query"])),
            "assignment_identifier": after_assignment.identifier,
        },
    }
