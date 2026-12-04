"""Compare order-preserving and sorted-key JSON emission on fixed inputs."""

import json
from pathlib import Path

from json_canonicalization import canonicalize

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "json-canonicalization-comparison.json"


def _reject_duplicate_keys(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(f"duplicate object key: {key}")
        document[key] = value
    return document


def _load_json(source: str):
    return json.loads(source, object_pairs_hook=_reject_duplicate_keys)


def preserve_order(source: str) -> str:
    document = _load_json(source)
    return json.dumps(
        document,
        ensure_ascii=False,
        sort_keys=False,
        separators=(",", ":"),
    ) + "\n"


def compare_source(source: str) -> dict:
    source_data = _load_json(source)
    strategies = {
        "preserve_order": preserve_order,
        "sorted_keys": canonicalize,
    }
    results = {}
    for name, strategy in strategies.items():
        output = strategy(source)
        results[name] = {
            "output": output,
            "data_equal": _load_json(output) == source_data,
            "idempotent": strategy(output) == output,
        }
    return {"source": source, "strategies": results}


def build_report() -> dict:
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    cases = []
    for case in fixture["cases"]:
        cases.append({"name": case["name"], **compare_source(case["source"])})
    return {
        "fixture": "spikes/spike-12-dataflow-roundtrip/fixtures/json-canonicalization-comparison.json",
        "cases": cases,
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
