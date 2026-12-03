import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_01_identity_continuity import replay_identity_continuity  # noqa: E402

DEFAULT_SCALES = (10, 100, 1000)
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
BASE_FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def make_synthetic_fixture(index):
    fixture = copy.deepcopy(BASE_FIXTURE)
    suffix = f"{index:06d}"
    unit_id = f"topic-01-scale-{suffix}"

    def display_name(value):
        return f"{value} {suffix}"

    fixture["fixture_id"] = f"topic-01-scale-{suffix}"
    fixture["unit"].update(
        id=unit_id,
        identifier=hashlib.sha256(unit_id.encode("utf-8")).hexdigest()[:12],
        initial_display_name=display_name(fixture["unit"]["initial_display_name"]),
    )
    for operation in fixture["operations"]:
        operation["unit_id"] = unit_id
        if operation["kind"] == "rename":
            operation["from_display_name"] = display_name(
                operation["from_display_name"]
            )
            operation["to_display_name"] = display_name(operation["to_display_name"])
        elif operation["kind"] == "import":
            operation["source_unit_id"] = unit_id
            operation["target_unit_id"] = unit_id
            operation["target_display_name"] = display_name(
                operation["target_display_name"]
            )
    return fixture


def _record_lookup(counts, targets, expected_identifier):
    counts["lookup_query_count"] += 1
    if not targets:
        counts["lookup_miss_count"] += 1
    elif len(targets) == 1:
        counts["lookup_unique_hit_count"] += 1
    else:
        counts["lookup_ambiguous_count"] += 1
    if targets == (expected_identifier,):
        counts["lookup_expected_target_count"] += 1
    else:
        counts["lookup_unexpected_target_count"] += 1


def measure_scale(unit_count):
    counts = {
        "unit_count": unit_count,
        "completed_migration_unit_count": 0,
        "migration_operation_count": 0,
        "rename_operation_count": 0,
        "move_operation_count": 0,
        "import_operation_count": 0,
        "reference_update_count": 0,
        "identity_stable_unit_count": 0,
        "identity_unstable_unit_count": 0,
        "alias_lookup_query_count": 0,
        "reference_lookup_query_count": 0,
        "lookup_query_count": 0,
        "lookup_unique_hit_count": 0,
        "lookup_expected_target_count": 0,
        "lookup_miss_count": 0,
        "lookup_ambiguous_count": 0,
        "lookup_unexpected_target_count": 0,
    }
    identifiers = set()

    for index in range(unit_count):
        fixture = make_synthetic_fixture(index)
        suffix = f"{index:06d}"
        reference_ids = (f"readme-{suffix}", f"roadmap-{suffix}")
        result = replay_identity_continuity(fixture, reference_ids=reference_ids)
        identifier = result["identifier"]
        identifiers.add(identifier)
        steps = result["steps"]

        if len(steps) == len(fixture["operations"]):
            counts["completed_migration_unit_count"] += 1
        identity_is_stable = (
            identifier == fixture["unit"]["identifier"]
            and all(step["identifier"] == identifier for step in steps)
        )
        stability_key = (
            "identity_stable_unit_count"
            if identity_is_stable
            else "identity_unstable_unit_count"
        )
        counts[stability_key] += 1

        previous_references = {
            reference_id: fixture["unit"]["initial_display_name"]
            for reference_id in reference_ids
        }
        for step in steps:
            counts["migration_operation_count"] += 1
            counts[f"{step['kind']}_operation_count"] += 1

            for targets in step["alias_targets"].values():
                counts["alias_lookup_query_count"] += 1
                _record_lookup(counts, targets, identifier)

            current_references = {}
            for reference_id, reference in step["references"].items():
                counts["reference_lookup_query_count"] += 1
                _record_lookup(counts, reference["targets"], identifier)
                current_references[reference_id] = reference["alias"]
            counts["reference_update_count"] += sum(
                current_references[reference_id]
                != previous_references[reference_id]
                for reference_id in reference_ids
            )
            previous_references = current_references

    counts["unique_identifier_count"] = len(identifiers)
    counts["identifier_collision_count"] = unit_count - len(identifiers)
    return counts


def benchmark(scales=DEFAULT_SCALES):
    scales = tuple(scales)
    if not scales:
        raise ValueError("at least one scale is required")
    if any(
        isinstance(scale, bool) or not isinstance(scale, int) or scale < 1
        for scale in scales
    ):
        raise ValueError("scales must be positive integers")

    return {
        "schema_version": 1,
        "benchmark_id": "topic-01-scale",
        "data_source": "deterministic_local_synthetic",
        "source_fixture": str(FIXTURE_PATH.relative_to(REPO_ROOT)),
        "lookup_scope": "all_aliases_and_two_references_after_each_operation",
        "migration_scope": "independent_single_unit_indexes",
        "scale_results": [measure_scale(scale) for scale in scales],
    }


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("scale must be a positive integer")
    return number


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", nargs="+", type=positive_int, default=DEFAULT_SCALES)
    args = parser.parse_args()
    print(json.dumps(benchmark(args.sizes), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
