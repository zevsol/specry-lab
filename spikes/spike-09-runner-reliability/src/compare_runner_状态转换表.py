import importlib
import json
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "runner-状态转换表-comparison.json"
runner_state_transition = importlib.import_module("runner_状态转换表")


def _reject(request, diagnostic):
    return {
        "accepted": False,
        "run_id": request["run_id"],
        "from_state": request["from_state"],
        "event": request["event"],
        "to_state": request["from_state"],
        "diagnostics": [diagnostic],
    }


def collect_all(request):
    return runner_state_transition.transition(request)


def fail_fast(request):
    run_id = request["run_id"]
    from_state = request["from_state"]
    event = request["event"]

    if not isinstance(run_id, str) or not run_id:
        return _reject(
            request,
            {
                "code": "RUNNER_INVALID_RUN_ID",
                "path": "input.run_id",
                "message": "run_id must be a non-empty string",
            },
        )
    if from_state not in runner_state_transition._STATES:
        return _reject(
            request,
            {
                "code": "RUNNER_UNKNOWN_STATE",
                "path": "input.from_state",
                "message": (
                    f"unknown state {from_state!r}; expected one of: "
                    + ", ".join(runner_state_transition._STATES)
                ),
            },
        )
    if event not in runner_state_transition._EVENTS:
        return _reject(
            request,
            {
                "code": "RUNNER_UNKNOWN_EVENT",
                "path": "input.event",
                "message": (
                    f"unknown event {event!r}; expected one of: "
                    + ", ".join(runner_state_transition._EVENTS)
                ),
            },
        )
    if (from_state, event) not in runner_state_transition._TRANSITIONS:
        return _reject(
            request,
            {
                "code": "RUNNER_INVALID_TRANSITION",
                "path": "input.event",
                "message": f"event {event!r} is not allowed from state {from_state!r}",
            },
        )

    return runner_state_transition.transition(request)


def compare():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    return {
        "fixture_id": fixture["fixture_id"],
        "strategies": {
            "collect_all": "validate every field and sort diagnostics by path, code, message",
            "fail_fast": "stop at the first error in run_id, from_state, event, transition order",
        },
        "cases": [
            {
                "case_id": case["case_id"],
                "input": case["input"],
                "collect_all": collect_all(case["input"]),
                "fail_fast": fail_fast(case["input"]),
            }
            for case in fixture["cases"]
        ],
    }


if __name__ == "__main__":
    print(json.dumps(compare(), ensure_ascii=False, indent=2, sort_keys=True))
