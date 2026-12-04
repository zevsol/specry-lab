from copy import deepcopy
from pathlib import Path
import sys

_UNIT_INDEXING_DIR = Path(__file__).resolve().parents[2] / "unit-indexing"
sys.path.insert(0, str(_UNIT_INDEXING_DIR))

from opaque_alias import make_opaque_id, normalize_alias  # noqa: E402


def _snapshot(state):
    unit = deepcopy(state["unit"])
    targets_by_alias = {}
    if unit is not None:
        identifier = make_opaque_id(unit["id"])
        unit["identifier"] = identifier
        targets_by_alias = {
            normalize_alias(alias): [identifier]
            for alias in unit["aliases"]
        }

    references = {}
    for reference_id in sorted(state["references"]):
        reference = state["references"][reference_id]
        references[reference_id] = {
            "unit_id": reference["unit_id"],
            "alias": reference["alias"],
            "targets": targets_by_alias.get(
                normalize_alias(reference["alias"]),
                [],
            ),
        }
    return {"unit": unit, "references": references}


def replay_end_to_end(fixture):
    state = deepcopy(fixture["initial_state"])
    initial = _snapshot(state)
    journal = []
    steps = []

    for operation in fixture["operations"]:
        kind = operation["kind"]
        if kind == "undo":
            applied_sequence, previous_state = journal.pop()
            if applied_sequence != operation["undoes_sequence"]:
                raise ValueError("undo must name the latest applied sequence")
            state = previous_state
        else:
            journal.append((operation["sequence"], deepcopy(state)))

            if kind == "import":
                source = fixture["source"]
                source_unit = source["unit"]
                if (
                    operation["source_project"] != source["project"]
                    or operation["source_unit_id"] != source_unit["id"]
                ):
                    raise ValueError("import source does not match the fixture")
                if state["unit"] is not None:
                    raise ValueError("import target already contains a unit")
                state["unit"] = {
                    "id": operation["target_unit_id"],
                    "project": operation["target_project"],
                    "display_name": source_unit["display_name"],
                    "scope": source_unit["scope"],
                    "aliases": [
                        source_unit["display_name"],
                        *source_unit["aliases"],
                    ],
                }
            elif kind == "migrate":
                unit = state["unit"]
                if (
                    unit["id"] != operation["unit_id"]
                    or unit["display_name"] != operation["from_display_name"]
                    or unit["scope"] != operation["from_scope"]
                ):
                    raise ValueError("migration source state does not match")
                unit["display_name"] = operation["to_display_name"]
                unit["scope"] = operation["to_scope"]
                if operation["to_display_name"] not in unit["aliases"]:
                    unit["aliases"].append(operation["to_display_name"])
            elif kind == "reference_update":
                selected = [
                    state["references"][reference_id]
                    for reference_id in operation["reference_ids"]
                ]
                if any(
                    reference["unit_id"] != operation["unit_id"]
                    or reference["alias"] != operation["from_alias"]
                    for reference in selected
                ):
                    raise ValueError("reference update source state does not match")
                for reference in selected:
                    reference["alias"] = operation["to_alias"]
            else:
                raise ValueError(f"unknown operation kind: {kind}")

        step = {
            "sequence": operation["sequence"],
            "kind": kind,
            "state": _snapshot(state),
        }
        if kind == "undo":
            step["undoes_sequence"] = operation["undoes_sequence"]
        steps.append(step)

    return {
        "initial": initial,
        "steps": steps,
        "final": _snapshot(state),
    }
