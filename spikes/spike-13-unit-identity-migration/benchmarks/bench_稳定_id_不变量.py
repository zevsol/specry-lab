import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys
import time

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 稳定_id_不变量 import run_stable_id_invariant  # noqa: E402

DEFAULT_SCALES = (10, 100, 1000)
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "稳定-id-不变量-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    BASE_FIXTURE = json.load(fixture_file)


def make_synthetic_fixture(index):
    fixture = copy.deepcopy(BASE_FIXTURE)
    suffix = f"{index:06d}"
    unit_id = f"synthetic-unit-{suffix}"
    before_name = f"Search {suffix}"
    after_name = f"Lookup {suffix}"
    identifier = hashlib.sha256(unit_id.encode("utf-8")).hexdigest()[
        :fixture["id_length"]
    ]

    fixture["fixture_id"] = f"稳定-id-不变量-benchmark-{suffix}"
    before = fixture["snapshots"]["before"]
    before.update(
        id=unit_id,
        display_name=before_name,
        aliases=[unit_id],
    )
    after = fixture["snapshots"]["after"]
    after.update(
        id=unit_id,
        display_name=after_name,
        scope=f"archive-{index % 3}",
        aliases=[before_name, unit_id],
    )
    fixture["expected"] = {
        "before_identifier": identifier,
        "after_identifier": identifier,
        "after_index": {
            "queries": {
                before_name: [identifier],
                after_name: [identifier],
                unit_id: [identifier],
            },
            "collisions": [],
        },
        "after_alias_removal": {
            "removed_alias": before_name,
            "query": before_name,
            "identifiers": [],
            "assignment_identifier": identifier,
        },
    }
    return fixture


def measure_scale(unit_count):
    fixtures = [make_synthetic_fixture(index) for index in range(unit_count)]
    started = time.perf_counter()
    observations = [
        (fixture, run_stable_id_invariant(fixture))
        for fixture in fixtures
    ]
    identifiers = {
        result["after_identifier"]
        for _, result in observations
    }
    stable_count = sum(
        result["before_identifier"] == result["after_identifier"]
        for _, result in observations
    )
    removal_stable_count = sum(
        result["after_alias_removal"]["assignment_identifier"]
        == result["after_identifier"]
        for _, result in observations
    )
    exact_expected_count = sum(
        result == fixture["expected"]
        for fixture, result in observations
    )
    elapsed_seconds = time.perf_counter() - started

    return {
        "unit_count": unit_count,
        "snapshot_pair_count": len(observations),
        "stable_identifier_count": stable_count,
        "unstable_identifier_count": unit_count - stable_count,
        "unique_identifier_count": len(identifiers),
        "identifier_collision_count": unit_count - len(identifiers),
        "post_alias_removal_stable_identifier_count": removal_stable_count,
        "exact_expected_result_count": exact_expected_count,
        "elapsed_seconds": elapsed_seconds,
    }


def benchmark(scales=DEFAULT_SCALES):
    scales = tuple(scales)
    if not scales:
        raise ValueError("at least one scale is required")
    if any(scale < 1 for scale in scales):
        raise ValueError("scales must be positive integers")

    return {
        "schema_version": 1,
        "benchmark_id": "稳定-id-不变量",
        "data_source": "deterministic_local_synthetic",
        "id_length": BASE_FIXTURE["id_length"],
        "timing_scope": "prototype_execution_and_invariant_counting",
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
