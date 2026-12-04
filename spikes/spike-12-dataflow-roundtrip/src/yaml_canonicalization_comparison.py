"""Compare order-preserving and sorted-key YAML emission on fixed inputs."""

import json
from pathlib import Path

import yaml

from yaml_canonicalization import canonicalize

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "yaml-canonicalization-comparison.json"


def preserve_order(source: str) -> str:
    document = yaml.safe_load(source)
    return yaml.safe_dump(
        document,
        allow_unicode=True,
        sort_keys=False,
        line_break="\n",
    )


def compare_source(source: str) -> dict:
    source_data = yaml.safe_load(source)
    strategies = {
        "preserve_order": preserve_order,
        "sorted_keys": canonicalize,
    }
    results = {}
    for name, strategy in strategies.items():
        output = strategy(source)
        results[name] = {
            "output": output,
            "data_equal": yaml.safe_load(output) == source_data,
            "idempotent": strategy(output) == output,
        }
    return {"source": source, "strategies": results}


def build_report() -> dict:
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    cases = []
    for case in fixture["cases"]:
        cases.append({"name": case["name"], **compare_source(case["source"])})
    return {
        "fixture": "spikes/spike-12-dataflow-roundtrip/fixtures/yaml-canonicalization-comparison.json",
        "cases": cases,
    }


def main() -> None:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
