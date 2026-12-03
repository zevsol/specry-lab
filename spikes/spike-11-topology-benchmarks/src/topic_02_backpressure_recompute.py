import json
from pathlib import Path

from topic_01_backpressure_recompute import run_scenario


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-02-backpressure-recompute.json"


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    observation = run_scenario(
        fixture["graph"],
        fixture["recompute_target"],
        fixture["recompute_count"],
        fixture["pending_capacity"],
    )
    return {
        "fixture": fixture["fixture"],
        "workload": fixture["graph"],
        "pending_capacity": fixture["pending_capacity"],
        "recompute_target": fixture["recompute_target"],
        "recompute_count": fixture["recompute_count"],
        **observation,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
