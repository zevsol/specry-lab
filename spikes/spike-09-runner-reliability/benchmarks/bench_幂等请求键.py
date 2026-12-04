import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "幂等请求键-valid.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))
idempotency_request_key = importlib.import_module("幂等请求键")

DEFAULT_SCALES = (10, 100, 1000)
DEFAULT_REPETITIONS = 3


def _build_requests(template, scale):
    requests = []
    for pair_index in range((scale + 1) // 2):
        suffix = f"{pair_index:06d}"
        item = dict(template)
        item["request_id"] = f"SYNTH-IDEMPOTENCY-REQUEST-{suffix}"
        item["run_id"] = f"SYNTH-IDEMPOTENCY-RUN-{suffix}"
        item["idempotency_key"] = f"synth-idempotency-{suffix}"
        requests.append(item)
        if len(requests) < scale:
            requests.append(dict(item))
    return requests


def _summarize(result, requests, elapsed_ns):
    first_responses = {}
    replay_responses_match = True
    for item, outcome in zip(requests, result["results"]):
        key = item["idempotency_key"]
        if outcome["disposition"] == "executed":
            first_responses[key] = outcome["response"]
        elif outcome["response"] != first_responses[key]:
            replay_responses_match = False

    dispositions = [outcome["disposition"] for outcome in result["results"]]
    return {
        "elapsed_ns": elapsed_ns,
        "execution_count": result["execution_count"],
        "executed": dispositions.count("executed"),
        "replayed": dispositions.count("replayed"),
        "result_count": len(result["results"]),
        "distinct_idempotency_keys": len(
            {item["idempotency_key"] for item in requests}
        ),
        "diagnostics": len(result.get("diagnostics", ())),
        "replay_responses_match_first": replay_responses_match,
    }


def _measure_scale(template, scale, repetitions):
    requests = _build_requests(template, scale)
    iterations = []
    for iteration in range(1, repetitions + 1):
        request = {
            "fixture_id": f"SYNTH-IDEMPOTENCY-SCALE-{scale}",
            "requests": requests,
        }
        started_ns = time.perf_counter_ns()
        result = idempotency_request_key.process_requests(request)
        elapsed_ns = time.perf_counter_ns() - started_ns
        iterations.append(
            {
                "iteration": iteration,
                **_summarize(result, requests, elapsed_ns),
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
    template = fixture["input"]["requests"][0]
    if fixture["input"]["requests"][1] != template:
        raise ValueError("valid fixture must contain an exact replay pair")

    return {
        "benchmark_id": "idempotency-request-key-scale-ladder-001",
        "subject": "幂等请求键",
        "fixture": {
            "path": str(FIXTURE_PATH.relative_to(SPIKE_DIR.parent.parent)),
            "fixture_id": fixture["fixture_id"],
            "sha256": hashlib.sha256(fixture_bytes).hexdigest(),
        },
        "measurement": {
            "clock": "time.perf_counter_ns",
            "scope": "in-process process_requests calls only; excludes fixture loading, request generation, summarization, and JSON serialization",
            "request_pattern": "one exact replay per synthetic key, with unique request_id, run_id, and idempotency_key values per pair; odd scales end with one unpaired request",
            "count_semantics": "executed and replayed are result dispositions; execution_count is returned by the processor; logical counts are deterministic while elapsed_ns varies by run",
            "repetitions_per_scale": repetitions,
        },
        "scales": [
            _measure_scale(template, scale, repetitions) for scale in scales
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
