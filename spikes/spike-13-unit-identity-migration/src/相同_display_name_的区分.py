"""相同 display name 区分的可替换实验接口。"""

from pathlib import Path
import sys

_UNIT_INDEXING_DIR = Path(__file__).resolve().parents[2] / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from fixture import MockUnit  # noqa: E402
from opaque_alias import OpaqueAliasIndex, assign_opaque_ids  # noqa: E402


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
    units = tuple(_make_unit(snapshot) for snapshot in fixture["units"])
    assignments = assign_opaque_ids(units, id_length=fixture["id_length"])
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
