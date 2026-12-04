import json
from pathlib import Path

from topic_01_failures import run_failure_scenario


SPIKE_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_ROOT / "fixtures" / "topic-02-failures.json"


def build_comparison():
    with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
        fixture = json.load(fixture_file)

    observation = run_failure_scenario(fixture["graph"], fixture["behaviors"])
    return {
        "fixture": fixture["fixture"],
        "workload": fixture["graph"],
        "behaviors": fixture["behaviors"],
        **observation,
    }


if __name__ == "__main__":
    print(json.dumps(build_comparison(), ensure_ascii=False, indent=2))
