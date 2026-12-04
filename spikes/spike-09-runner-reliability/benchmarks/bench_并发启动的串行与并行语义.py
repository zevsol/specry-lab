import argparse
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "并发启动的串行与并行语义-valid.json"
sys.path.insert(0, str(SPIKE_DIR / "src"))
concurrent_start = importlib.import_module("并发启动的串行与并行语义")

DEFAULT_SCALES = (10, 100, 1000)
DEFAULT_REPETITIONS = 3
_MODES = ("serial", "parallel")


def _build_requests(template_requests, scale):
    requests = []
    for index in range(scale):
        template = template_requests[index % len(template_requests)]
        requests.append(
            {
                "run_id": f"SYNTH-START-{index:06d}-{template['run_id']}",
                "duration_ticks": template["duration_ticks"],
            }
        )
    return requests


def _summarize(result, requests, elapsed_ns):
    runs = result["runs"]
    started_at = [run["started_at"] for run in runs]
    finished_at = [run["finished_at"] for run in runs]
    return {
        "elapsed_ns": elapsed_ns,
        "succeeded": sum(run["outcome"] == "succeeded" for run in runs),
        "diagnostics": len(result.get("diagnostics", ())),
        "max_in_flight": result["max_in_flight"],
        "distinct_start_ticks": len(set(started_at)),
        "total_duration_ticks": sum(
            request["duration_ticks"] for request in requests
        ),
        "logical_makespan_ticks": (
            max(finished_at) - min(started_at) if runs else 0
        ),
        "input_order_preserved": [run["run_id"] for run in runs]
        == [request["run_id"] for request in requests],
    }


def _measure_scale(template_requests, scale, repetitions):
    requests = _build_requests(template_requests, scale)
    iterations = []

    for iteration in range(1, repetitions + 1):
        modes = {}
        for mode in _MODES:
            request = {
                "batch_id": f"SYNTH-START-SCALE-{scale}",
                "mode": mode,
                "requests": requests,
            }
            started_ns = time.perf_counter_ns()
            result = concurrent_start.run_batch(request)
            elapsed_ns = time.perf_counter_ns() - started_ns
            modes[mode] = _summarize(result, requests, elapsed_ns)
        iterations.append({"iteration": iteration, "modes": modes})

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
    inputs = {case["input"]["mode"]: case["input"] for case in fixture["cases"]}
    template_requests = inputs["serial"]["requests"]
    if inputs["parallel"]["requests"] != template_requests:
        raise ValueError("fixture serial and parallel requests must match")

    return {
        "benchmark_id": "concurrent-start-serial-parallel-scale-ladder-001",
        "subject": "并发启动的串行与并行语义",
        "fixture": {
            "path": str(FIXTURE_PATH.relative_to(SPIKE_DIR.parent.parent)),
            "fixture_id": fixture["fixture_id"],
            "sha256": hashlib.sha256(fixture_bytes).hexdigest(),
        },
        "measurement": {
            "clock": "time.perf_counter_ns",
            "scope": "in-process run_batch calls only; excludes fixture loading, request generation, and JSON serialization",
            "request_pattern": "valid fixture durations repeated in order with unique indexed run_id values; both modes receive the same request list",
            "logical_time": "duration_ticks and logical_makespan_ticks are discrete synthetic values, not wall-clock durations",
            "repetitions_per_scale": repetitions,
        },
        "scales": [
            _measure_scale(template_requests, scale, repetitions)
            for scale in scales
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
