import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import sys


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_01_adapter import handle_request


DEFAULT_SCALES = (10, 100, 1000)
_EVENT_BY_PLANNED_OUTCOME = {
    "succeeded": "succeed",
    "cancelled": "cancel",
    "timed_out": "timeout",
}
_OUTCOMES = ("cancelled", "failed", "rejected", "succeeded", "timed_out")
_FAILURE_OUTCOMES = frozenset(("failed", "rejected", "timed_out"))


def _run_scale(fixture_requests, scale):
    pending = deque(
        (sequence, fixture_requests[(sequence - 1) % len(fixture_requests)])
        for sequence in range(1, scale + 1)
    )
    enqueued = len(pending)
    max_depth = len(pending)
    outcome_counts = Counter()
    failure_results = []

    while pending:
        sequence, request = pending.popleft()
        response = handle_request(
            {
                "run_id": request["run_id"],
                "from_state": "running",
                "event": _EVENT_BY_PLANNED_OUTCOME[request["planned_outcome"]],
            }
        )
        outcome = (
            response["result"]["to_state"] if response["ok"] else "rejected"
        )
        outcome_counts[outcome] += 1
        if outcome in _FAILURE_OUTCOMES:
            failure_results.append(
                {
                    "sequence": sequence,
                    "request_id": request["request_id"],
                    "run_id": request["run_id"],
                    "attempt": request["attempt"],
                    "outcome": outcome,
                    "error_code": (
                        None if response["ok"] else response["error"]["code"]
                    ),
                }
            )

    counts = {outcome: outcome_counts[outcome] for outcome in _OUTCOMES}
    counts["terminal"] = sum(
        outcome_counts[outcome]
        for outcome in ("cancelled", "failed", "succeeded", "timed_out")
    )
    failure_counts = Counter(result["outcome"] for result in failure_results)
    return {
        "request_count": scale,
        "counts": counts,
        "queue": {
            "enqueued": enqueued,
            "dequeued": enqueued - len(pending),
            "max_depth": max_depth,
            "remaining": len(pending),
        },
        "failures": {
            "count": len(failure_results),
            "by_outcome": dict(sorted(failure_counts.items())),
            "results": failure_results,
        },
    }


def build_report(scales=DEFAULT_SCALES):
    scales = tuple(scales)
    if not scales or any(
        isinstance(scale, bool) or not isinstance(scale, int) or scale <= 0
        for scale in scales
    ):
        raise ValueError("scales must contain positive integers")
    if scales != tuple(sorted(set(scales))):
        raise ValueError("scales must be unique and strictly increasing")

    fixture_bytes = FIXTURE_PATH.read_bytes()
    fixture = json.loads(fixture_bytes)
    return {
        "benchmark_id": "topic-01-local-request-scale-001",
        "subject": "topic-01",
        "fixture": {
            "path": str(FIXTURE_PATH.relative_to(SPIKE_DIR.parent.parent)),
            "fixture_id": fixture["fixture_id"],
            "seed": fixture["seed"],
            "sha256": hashlib.sha256(fixture_bytes).hexdigest(),
        },
        "measurement": {
            "execution": "synchronous in-process topic_01_adapter.handle_request calls",
            "request_pattern": (
                "fixture attempts repeated in order; every attempt is independent"
            ),
            "queue": "all attempts enqueued before single-consumer FIFO dispatch",
            "failure_definition": (
                "timed_out, failed, or rejected; cancelled is counted separately"
            ),
            "retry_semantics": (
                "recorded fixture attempts only; no automatic retry or idempotency arbitration"
            ),
        },
        "scales": [
            _run_scale(fixture["requests"], scale) for scale in scales
        ],
    }


def main():
    parser = argparse.ArgumentParser(
        description="Simulate deterministic local topic-01 request scale ladders."
    )
    parser.add_argument("--scales", nargs="+", type=int, default=DEFAULT_SCALES)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        report = build_report(args.scales)
    except ValueError as error:
        parser.error(str(error))

    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output is not None:
        args.output.write_text(rendered, encoding="utf-8")
    sys.stdout.write(rendered)


if __name__ == "__main__":
    main()
