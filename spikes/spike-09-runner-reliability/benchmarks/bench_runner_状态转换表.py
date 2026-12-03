import argparse
from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "runner-状态转换表-comparison.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))
runner_state_transition = importlib.import_module("runner_状态转换表")

DEFAULT_SCALES = (100, 1000, 10000)
DEFAULT_REPETITIONS = 3


def _build_requests(cases, scale):
    return [dict(cases[index % len(cases)]["input"]) for index in range(scale)]


def _measure_scale(cases, scale, repetitions):
    requests = _build_requests(cases, scale)
    iterations = []

    for iteration in range(1, repetitions + 1):
        started_ns = time.perf_counter_ns()
        results = [runner_state_transition.transition(request) for request in requests]
        elapsed_ns = time.perf_counter_ns() - started_ns
        accepted = sum(result["accepted"] for result in results)
        iterations.append(
            {
                "iteration": iteration,
                "elapsed_ns": elapsed_ns,
                "accepted": accepted,
                "rejected": scale - accepted,
                "accepted_terminal": sum(
                    result.get("is_terminal", False) for result in results
                ),
                "diagnostics": sum(
                    len(result.get("diagnostics", ())) for result in results
                ),
                "to_state_counts": dict(
                    sorted(Counter(result["to_state"] for result in results).items())
                ),
            }
        )

    return {"request_count": scale, "iterations": iterations}


def build_report(scales=DEFAULT_SCALES, repetitions=DEFAULT_REPETITIONS):
    scales = tuple(scales)
    if not scales or any(
        isinstance(scale, bool) or not isinstance(scale, int) or scale <= 0
        for scale in scales
    ):
        raise ValueError("scales must contain positive integers")
    if scales != tuple(sorted(set(scales))):
        raise ValueError("scales must be unique and strictly increasing")
    if (
        isinstance(repetitions, bool)
        or not isinstance(repetitions, int)
        or repetitions <= 0
    ):
        raise ValueError("repetitions must be a positive integer")

    fixture_bytes = FIXTURE_PATH.read_bytes()
    fixture = json.loads(fixture_bytes)
    return {
        "benchmark_id": "runner-state-transition-scale-ladder-001",
        "subject": "runner 状态转换表",
        "fixture": {
            "path": str(FIXTURE_PATH.relative_to(SPIKE_DIR.parent.parent)),
            "fixture_id": fixture["fixture_id"],
            "sha256": hashlib.sha256(fixture_bytes).hexdigest(),
        },
        "measurement": {
            "clock": "time.perf_counter_ns",
            "scope": "in-process transition calls only; excludes fixture loading, request generation, and JSON serialization",
            "request_pattern": "fixture cases repeated in order; every transition call is independent",
            "repetitions_per_scale": repetitions,
        },
        "scales": [
            _measure_scale(fixture["cases"], scale, repetitions) for scale in scales
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scales", nargs="+", type=int, default=DEFAULT_SCALES)
    parser.add_argument("--repetitions", type=int, default=DEFAULT_REPETITIONS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        report = build_report(args.scales, args.repetitions)
    except ValueError as error:
        parser.error(str(error))

    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.write_text(rendered, encoding="utf-8")
    sys.stdout.write(rendered)


if __name__ == "__main__":
    main()
