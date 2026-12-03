import argparse
from dataclasses import asdict, replace
import json
from typing import Sequence, Tuple

import fixture
import hierarchical
import metrics
import opaque_alias
import semantic_path


STRATEGY_NAMES = ("hierarchical", "semantic_path", "opaque_alias")
_MISSING_QUERY = "__missing__"


def _query_terms(units: Sequence[fixture.MockUnit]) -> Tuple[str, ...]:
    terms = {_MISSING_QUERY}
    for unit in units:
        terms.add(unit.display_name)
        terms.update(unit.aliases)
    return tuple(sorted(terms))


def _scan_queries(assignments, queries):
    observations = []
    details = []
    for query in queries:
        normalized_query = semantic_path.normalize_semantic_value(query)
        matches = tuple(
            assignment
            for assignment in assignments
            if normalized_query
            in {
                semantic_path.normalize_semantic_value(value)
                for value in (assignment.unit.display_name, *assignment.unit.aliases)
            }
        )
        candidate_unit_ids = tuple(assignment.unit.id for assignment in matches)
        observations.append(
            metrics.QueryObservation(
                candidates=candidate_unit_ids,
                candidate_scans=len(assignments),
            )
        )
        details.append(
            {
                "query": query,
                "candidate_unit_ids": candidate_unit_ids,
                "candidate_scans": len(assignments),
            }
        )
    return observations, details


def _opaque_queries(index, assignments, queries):
    units_by_identifier = {
        assignment.identifier: assignment.unit.id for assignment in assignments
    }
    observations = []
    details = []
    for query in queries:
        identifiers = index.query(query)
        candidate_unit_ids = tuple(
            units_by_identifier[identifier] for identifier in identifiers
        )
        observations.append(
            metrics.QueryObservation(
                candidates=candidate_unit_ids,
                candidate_scans=len(identifiers),
            )
        )
        details.append(
            {
                "query": query,
                "candidate_unit_ids": candidate_unit_ids,
                "candidate_scans": len(identifiers),
            }
        )
    return observations, details


def _assignment_results(assignments):
    return [
        {"unit_id": assignment.unit.id, "identifier": assignment.identifier}
        for assignment in assignments
    ]


def _uniqueness_results(assignments):
    return asdict(
        metrics.measure_uniqueness(
            semantic_path.normalize_semantic_value(assignment.identifier)
            for assignment in assignments
        )
    )


def _changed_units(units):
    if not units:
        return ()
    renamed = replace(
        units[0], display_name=f"{units[0].display_name} Renamed"
    )
    changed = (renamed, *units[1:])
    return changed[1:] + changed[:1]


def _run_hierarchical(units, changed_units, queries):
    assignments = hierarchical.assign_hierarchical_numbers(units)
    changed_assignments = hierarchical.assign_hierarchical_numbers(changed_units)
    observations, query_results = _scan_queries(assignments, queries)
    impact = hierarchical.compare_hierarchical_assignments(
        assignments, changed_assignments
    )
    return {
        "assignments": _assignment_results(assignments),
        "uniqueness": _uniqueness_results(assignments),
        "retrieval": asdict(metrics.measure_retrieval(observations)),
        "queries": query_results,
        "rename_impact": {
            "reassignments": [asdict(item) for item in impact.reassignments],
            "reference_collisions": [
                asdict(item) for item in impact.reference_collisions
            ],
        },
    }


def _run_semantic_path(units, changed_units, queries):
    assignments = semantic_path.assign_semantic_paths(units)
    changed_assignments = semantic_path.assign_semantic_paths(changed_units)
    observations, query_results = _scan_queries(assignments, queries)
    impact = semantic_path.compare_semantic_assignments(
        assignments, changed_assignments
    )
    return {
        "assignments": _assignment_results(assignments),
        "uniqueness": _uniqueness_results(assignments),
        "normalized_collisions": [
            asdict(item)
            for item in semantic_path.find_semantic_path_collisions(assignments)
        ],
        "retrieval": asdict(metrics.measure_retrieval(observations)),
        "queries": query_results,
        "rename_impact": {
            "renames": [asdict(item) for item in impact.renames],
            "unresolved_references": impact.unresolved_references,
        },
    }


def _run_opaque_alias(units, changed_units, queries):
    assignments = opaque_alias.assign_opaque_ids(units)
    changed_assignments = opaque_alias.assign_opaque_ids(changed_units)
    index = opaque_alias.OpaqueAliasIndex(assignments)
    changed_index = opaque_alias.OpaqueAliasIndex(changed_assignments)
    observations, query_results = _opaque_queries(index, assignments, queries)

    before_by_unit = {
        assignment.unit.id: assignment.identifier for assignment in assignments
    }
    after_by_unit = {
        assignment.unit.id: assignment.identifier for assignment in changed_assignments
    }
    identifier_changes = [
        {
            "unit_id": unit_id,
            "previous_identifier": identifier,
            "current_identifier": after_by_unit[unit_id],
        }
        for unit_id, identifier in before_by_unit.items()
        if unit_id in after_by_unit and after_by_unit[unit_id] != identifier
    ]
    unresolved_identifiers = [
        identifier
        for unit_id, identifier in before_by_unit.items()
        if unit_id not in after_by_unit
    ]
    changed_units_by_identifier = {
        assignment.identifier: assignment.unit.id
        for assignment in changed_assignments
    }
    old_display_query = None
    if units:
        old_display_query = {
            "query": units[0].display_name,
            "candidate_unit_ids": tuple(
                changed_units_by_identifier[identifier]
                for identifier in changed_index.query(units[0].display_name)
            ),
        }

    return {
        "assignments": _assignment_results(assignments),
        "uniqueness": _uniqueness_results(assignments),
        "alias_collisions": [asdict(item) for item in index.find_collisions()],
        "retrieval": asdict(metrics.measure_retrieval(observations)),
        "queries": query_results,
        "rename_impact": {
            "identifier_changes": identifier_changes,
            "unresolved_identifier_references": unresolved_identifiers,
            "old_display_query": old_display_query,
        },
    }


def run_strategies(units: Sequence[fixture.MockUnit]):
    units = tuple(units)
    changed_units = _changed_units(units)
    queries = _query_terms(units)
    return {
        "hierarchical": _run_hierarchical(units, changed_units, queries),
        "semantic_path": _run_semantic_path(units, changed_units, queries),
        "opaque_alias": _run_opaque_alias(units, changed_units, queries),
    }


def run_experiment(
    size: int,
    *,
    seed: int = 0,
    scenarios: Sequence[str] = fixture.SCENARIOS,
    candidate_types: Sequence[str] = fixture.DEFAULT_CANDIDATE_TYPES,
):
    scenario_results = {}
    for scenario in scenarios:
        units = fixture.generate_units(
            size=size,
            scenario=scenario,
            candidate_types=candidate_types,
            seed=seed,
        )
        scenario_results[scenario] = {
            "unit_count": len(units),
            "unit_ids": [unit.id for unit in units],
            "units": [asdict(unit) for unit in units],
            "strategies": run_strategies(units),
        }
    return {
        "parameters": {
            "size": size,
            "seed": seed,
            "scenarios": tuple(scenarios),
            "candidate_types": tuple(candidate_types),
        },
        "scenarios": scenario_results,
    }


def render_json(results) -> str:
    return json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", type=int, required=True)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--scenario", dest="scenarios", action="append", choices=fixture.SCENARIOS)
    parser.add_argument("--candidate-type", dest="candidate_types", action="append")
    args = parser.parse_args(argv)
    try:
        results = run_experiment(
            size=args.size,
            seed=args.seed,
            scenarios=tuple(args.scenarios or fixture.SCENARIOS),
            candidate_types=tuple(
                args.candidate_types or fixture.DEFAULT_CANDIDATE_TYPES
            ),
        )
    except ValueError as error:
        parser.error(str(error))
    print(render_json(results), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
