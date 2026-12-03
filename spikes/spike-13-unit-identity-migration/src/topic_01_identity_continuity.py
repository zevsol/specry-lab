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
