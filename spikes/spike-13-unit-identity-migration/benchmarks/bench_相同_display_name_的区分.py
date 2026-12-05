import argparse
import copy
import hashlib
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 相同_display_name_的区分 import run_display_name_distinction  # noqa: E402

DEFAULT_SCALES = (10, 100, 1000)
SHARED_DISPLAY_NAME = "Search"
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
BASE_FIXTURE = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def make_synthetic_fixture(unit_count):
    fixture = copy.deepcopy(BASE_FIXTURE)
    units = []
    for index in range(unit_count):
        snapshot = copy.deepcopy(BASE_FIXTURE["units"][0])
        suffix = f"{index:06d}"
        snapshot.update(
            id=f"display-name-scale-{suffix}",
            display_name=SHARED_DISPLAY_NAME,
            scope=f"scope-{index % 3}",
            aliases=[],
            related_ids=[],
        )
        units.append(snapshot)

    identifiers = [
        hashlib.sha256(unit["id"].encode("utf-8")).hexdigest()[
            :fixture["id_length"]
        ]
        for unit in units
    ]
    collisions = []
    if unit_count >= 2:
        collisions.append({
            "normalized_alias": SHARED_DISPLAY_NAME.casefold(),
            "unit_ids": [unit["id"] for unit in units],
            "identifiers": list(identifiers),
            "raw_aliases": [SHARED_DISPLAY_NAME] * unit_count,
        })

    fixture.update(
        fixture_id=f"相同-display-name-的区分-benchmark-{unit_count:06d}",
        description=(
            f"{unit_count} 个原始 unit ID 不同但 display_name 完全相同的"
            "本地合成规模例。"
        ),
        units=units,
        expected={
            "assignments": [
                {"unit_id": unit["id"], "identifier": identifier}
                for unit, identifier in zip(units, identifiers)
            ],
            "index": {
                "queries": {
                    SHARED_DISPLAY_NAME: list(identifiers),
                    SHARED_DISPLAY_NAME.upper(): list(identifiers),
                    "missing": [],
                },
                "collisions": collisions,
            },
        },
    )
    return fixture


def measure_scale(unit_count):
    fixture = make_synthetic_fixture(unit_count)
    result = run_display_name_distinction(fixture)
    identifiers = [
        assignment["identifier"]
        for assignment in result["assignments"]
    ]
    unique_identifiers = set(identifiers)
    queries = result["index"]["queries"]
    query_candidates = queries[SHARED_DISPLAY_NAME]
    collisions = result["index"]["collisions"]
    exact_expected = int(result == fixture["expected"])

    return {
        "unit_count": unit_count,
        "shared_display_name_unit_count": sum(
            unit["display_name"] == SHARED_DISPLAY_NAME
            for unit in fixture["units"]
        ),
        "distinct_display_name_count": len({
            unit["display_name"] for unit in fixture["units"]
        }),
        "derived_identifier_count": len(identifiers),
        "unique_identifier_count": len(unique_identifiers),
        "identifier_collision_count": len(identifiers) - len(unique_identifiers),
        "query_candidate_count": len(query_candidates),
        "unique_query_candidate_count": len(set(query_candidates)),
        "casefolded_query_candidate_count": len(
            queries[SHARED_DISPLAY_NAME.upper()]
        ),
        "missing_query_candidate_count": len(queries["missing"]),
        "collision_group_count": len(collisions),
        "collision_member_count": sum(
            len(collision["unit_ids"]) for collision in collisions
        ),
        "exact_expected_result_count": exact_expected,
        "unexpected_result_count": 1 - exact_expected,
    }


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
        "benchmark_id": "相同-display-name-的区分",
        "data_source": "deterministic_local_synthetic",
        "source_fixture": str(FIXTURE_PATH.relative_to(REPO_ROOT)),
        "display_name": SHARED_DISPLAY_NAME,
        "id_length": BASE_FIXTURE["id_length"],
        "count_scope": "single_index_per_scale",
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
