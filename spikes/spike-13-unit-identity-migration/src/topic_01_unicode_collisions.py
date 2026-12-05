import json
from pathlib import Path
import sys
import unicodedata

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = (
    SPIKE_DIR / "fixtures" / "mutations" / "topic-01-unicode-collisions.json"
)
_UNIT_INDEXING_DIR = SPIKE_DIR.parent / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from fixture import MockUnit  # noqa: E402
from opaque_alias import OpaqueAliasIndex, assign_opaque_ids  # noqa: E402


def _profile_value(value, normalization):
    if normalization is None:
        return value
    return unicodedata.normalize(normalization, value)


def evaluate_unicode_collisions(fixture, profile):
    normalization = fixture["profiles"][profile]
    results = []

    for case in fixture["cases"]:
        snapshots = sorted(case["units"], key=lambda snapshot: snapshot["id"])
        units = tuple(
            MockUnit(
                id=snapshot["id"],
                scenario="test",
                candidate_type="custom-type",
                display_name=_profile_value(
                    snapshot["display_name"], normalization
                ),
                scope="inbox",
                aliases=tuple(
                    _profile_value(alias, normalization)
                    for alias in snapshot["aliases"]
                ),
                related_ids=(),
            )
            for snapshot in snapshots
        )
        assignments = assign_opaque_ids(units)
        index = OpaqueAliasIndex(assignments)
        unit_ids = {
            assignment.identifier: assignment.unit.id
            for assignment in assignments
        }
        collisions = sorted(
            index.find_collisions(),
            key=lambda collision: collision.normalized_alias,
        )
        results.append({
            "case_id": case["case_id"],
            "alias_counts": {
                assignment.unit.id: len(index.aliases_for(assignment.identifier))
                for assignment in assignments
            },
            "collisions": [
                {
                    "normalized_alias": collision.normalized_alias,
                    "unit_ids": sorted(collision.unit_ids),
                }
                for collision in collisions
            ],
            "queries": {
                query: sorted(
                    unit_ids[identifier]
                    for identifier in index.query(
                        _profile_value(query, normalization)
                    )
                )
                for query in case["queries"]
            },
        })

    return results


def render_results(fixture):
    return json.dumps(
        {
            "fixture_id": fixture["fixture_id"],
            "normalization": "NFKC + casefold",
            "unicode_version": unicodedata.unidata_version,
            "profiles": {
                profile: evaluate_unicode_collisions(fixture, profile)
                for profile in fixture["profiles"]
            },
        },
        ensure_ascii=False,
        indent=2,
        sort_keys=True,
    ) + "\n"


def main():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    sys.stdout.write(render_results(fixture))


if __name__ == "__main__":
    main()
