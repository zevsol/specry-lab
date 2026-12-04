from pathlib import Path
import sys

_UNIT_INDEXING_DIR = Path(__file__).resolve().parents[2] / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from fixture import MockUnit  # noqa: E402
from opaque_alias import OpaqueAliasIndex, assign_opaque_ids  # noqa: E402


def replay_identity_continuity(fixture, *, reference_ids):
    unit = fixture["unit"]
    assignment = assign_opaque_ids((MockUnit(
        id=unit["id"],
        scenario="test",
        candidate_type="custom-type",
        display_name=unit["initial_display_name"],
        scope=unit["initial_scope"],
        aliases=(),
        related_ids=(),
    ),))[0]
    index = OpaqueAliasIndex((assignment,))
    identifier = assignment.identifier
    display_name = unit["initial_display_name"]
    scope = unit["initial_scope"]
    references = {
        reference_id: display_name
        for reference_id in reference_ids
    }
    steps = []

    for operation in fixture["operations"]:
        kind = operation["kind"]
        if kind == "rename":
            previous_display_name = display_name
            display_name = operation["to_display_name"]
            index.add_alias(identifier, display_name)
            references = {
                reference_id: (
                    display_name if alias == previous_display_name else alias
                )
                for reference_id, alias in references.items()
            }
        elif kind == "move":
            scope = operation["to_scope"]
        elif kind == "import":
            index.add_alias(identifier, operation["target_display_name"])

        aliases = index.aliases_for(identifier)
        steps.append({
            "sequence": operation["sequence"],
            "kind": kind,
            "identifier": identifier,
            "display_name": display_name,
            "scope": scope,
            "aliases": aliases,
            "alias_targets": {
                alias: index.query(alias)
                for alias in aliases
            },
            "references": {
                reference_id: {
                    "alias": alias,
                    "targets": index.query(alias),
                }
                for reference_id, alias in references.items()
            },
        })

    return {
        "unit_id": assignment.unit.id,
        "identifier": identifier,
        "steps": steps,
    }


def _make_conflict_unit(snapshot):
    return MockUnit(
        id=snapshot["id"],
        scenario="test",
        candidate_type="custom-type",
        display_name=snapshot["display_name"],
        scope="inbox",
        aliases=tuple(snapshot["aliases"]),
        related_ids=(),
    )


def _conflict_unit_aliases(snapshot):
    return (snapshot["display_name"], *snapshot["aliases"])


def _evaluate_identity_conflict_case(case):
    active = {snapshot["id"] for snapshot in case["units"]}
    tombstoned = {snapshot["id"] for snapshot in case["tombstones"]}
    snapshots = {
        snapshot["id"]: snapshot
        for snapshot in (*case["units"], *case["tombstones"])
    }
    assignments = assign_opaque_ids(
        _make_conflict_unit(snapshot) for snapshot in snapshots.values()
    )
    index = OpaqueAliasIndex(assignments)
    identifiers = {
        assignment.unit.id: assignment.identifier
        for assignment in assignments
    }
    unit_ids = {
        identifier: unit_id
        for unit_id, identifier in identifiers.items()
    }

    for unit_id in tombstoned:
        for alias in _conflict_unit_aliases(snapshots[unit_id]):
            index.remove_alias(identifiers[unit_id], alias)

    def make_result(outcome, diagnostics):
        ordered_diagnostics = sorted(
            diagnostics,
            key=lambda diagnostic: (
                diagnostic["location"],
                diagnostic["code"],
                diagnostic["message"],
            ),
        )
        opaque_queries = {
            alias: sorted(index.query(alias))
            for alias in case["queries"]
        }
        collisions = sorted(
            index.find_collisions(),
            key=lambda collision: collision.normalized_alias,
        )
        return {
            "case_id": case["case_id"],
            "outcome": outcome,
            "diagnostics": ordered_diagnostics,
            "active_unit_ids": sorted(active),
            "tombstone_unit_ids": sorted(tombstoned),
            "active_aliases": {
                unit_id: list(index.aliases_for(identifiers[unit_id]))
                for unit_id in sorted(active)
            },
            "identifiers": dict(sorted(identifiers.items())),
            "opaque_queries": opaque_queries,
            "queries": {
                alias: sorted(
                    unit_ids[identifier]
                    for identifier in query_identifiers
                )
                for alias, query_identifiers in opaque_queries.items()
            },
            "collisions": [
                {
                    "normalized_alias": collision.normalized_alias,
                    "unit_ids": sorted(collision.unit_ids),
                }
                for collision in collisions
            ],
        }

    kind = case["kind"]
    if kind == "merge":
        survivor_id = case["survivor_unit_id"]
        retiring_id = case["retiring_unit_id"]
        retiring_identifier = identifiers[retiring_id]
        aliases = index.aliases_for(retiring_identifier)
        diagnostics = []
        for alias in aliases:
            for identifier in index.query(alias):
                other_unit_id = unit_ids[identifier]
                if other_unit_id in {survivor_id, retiring_id}:
                    continue
                diagnostics.append({
                    "code": "MERGE_ALIAS_COLLISION",
                    "location": f"units.{retiring_id}.aliases.{alias}",
                    "message": (
                        f"alias {alias!r} would merge into survivor while still "
                        f"resolving to active unit {other_unit_id!r}"
                    ),
                })
        if diagnostics:
            return make_result("rejected", diagnostics)

        for alias in aliases:
            index.add_alias(identifiers[survivor_id], alias)
        for alias in aliases:
            index.remove_alias(retiring_identifier, alias)
        active.remove(retiring_id)
        tombstoned.add(retiring_id)
        return make_result("merged", ())

    if kind == "tombstone_restore":
        restore_id = case["restore_unit_id"]
        restore_identifier = identifiers[restore_id]
        aliases = _conflict_unit_aliases(snapshots[restore_id])
        diagnostics = []
        for alias in aliases:
            for identifier in index.query(alias):
                other_unit_id = unit_ids[identifier]
                diagnostics.append({
                    "code": "TOMBSTONE_RESTORE_ALIAS_COLLISION",
                    "location": f"tombstones.{restore_id}.aliases.{alias}",
                    "message": (
                        f"alias {alias!r} is already registered to active unit "
                        f"{other_unit_id!r}"
                    ),
                })
        if diagnostics:
            return make_result("rejected", diagnostics)

        for alias in aliases:
            index.add_alias(restore_identifier, alias)
        tombstoned.remove(restore_id)
        active.add(restore_id)
        return make_result("restored", ())

    if kind == "claim_historical_alias":
        claimant_id = case["claimant_unit_id"]
        claimant_identifier = identifiers[claimant_id]
        alias = case["claimed_alias"]
        existing_targets = index.query(alias)
        diagnostics = [
            {
                "code": "HISTORICAL_ALIAS_COLLISION",
                "location": f"units.{claimant_id}.claimed_alias",
                "message": (
                    f"historical alias {alias!r} is already retained by unit "
                    f"{unit_ids[identifier]!r}"
                ),
            }
            for identifier in existing_targets
            if unit_ids[identifier] != claimant_id
        ]
        if diagnostics:
            return make_result("rejected", diagnostics)
        if existing_targets:
            return make_result("unchanged", ())

        index.add_alias(claimant_identifier, alias)
        return make_result("claimed", ())

    raise ValueError(f"unknown conflict case kind: {kind}")


def evaluate_identity_conflicts(fixture):
    return [
        _evaluate_identity_conflict_case(case)
        for case in fixture["cases"]
    ]
