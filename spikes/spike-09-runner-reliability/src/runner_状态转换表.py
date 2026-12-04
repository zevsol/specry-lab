_TRANSITIONS = {
    ("queued", "dispatch"): ("running", False),
    ("running", "succeed"): ("succeeded", True),
    ("running", "fail"): ("failed", True),
    ("running", "cancel"): ("cancelled", True),
    ("running", "timeout"): ("timed_out", True),
}
_EVENTS = ("cancel", "dispatch", "fail", "succeed", "timeout")
_STATES = ("cancelled", "failed", "queued", "running", "succeeded", "timed_out")


def transition(request):
    run_id = request["run_id"]
    from_state = request["from_state"]
    event = request["event"]
    diagnostics = []

    if not isinstance(run_id, str) or not run_id:
        diagnostics.append(
            {
                "code": "RUNNER_INVALID_RUN_ID",
                "path": "input.run_id",
                "message": "run_id must be a non-empty string",
            }
        )
    if from_state not in _STATES:
        diagnostics.append(
            {
                "code": "RUNNER_UNKNOWN_STATE",
                "path": "input.from_state",
                "message": (
                    f"unknown state {from_state!r}; expected one of: "
                    + ", ".join(_STATES)
                ),
            }
        )
    if event not in _EVENTS:
        diagnostics.append(
            {
                "code": "RUNNER_UNKNOWN_EVENT",
                "path": "input.event",
                "message": (
                    f"unknown event {event!r}; expected one of: "
                    + ", ".join(_EVENTS)
                ),
            }
        )

    if not diagnostics and (from_state, event) not in _TRANSITIONS:
        diagnostics.append(
            {
                "code": "RUNNER_INVALID_TRANSITION",
                "path": "input.event",
                "message": f"event {event!r} is not allowed from state {from_state!r}",
            }
        )

    if diagnostics:
        diagnostics.sort(
            key=lambda diagnostic: (
                diagnostic["path"],
                diagnostic["code"],
                diagnostic["message"],
            )
        )
        return {
            "accepted": False,
            "run_id": request["run_id"],
            "from_state": from_state,
            "event": event,
            "to_state": from_state,
            "diagnostics": diagnostics,
        }

    to_state, is_terminal = _TRANSITIONS[(from_state, event)]
    return {
        "accepted": True,
        "run_id": request["run_id"],
        "from_state": from_state,
        "event": event,
        "to_state": to_state,
        "is_terminal": is_terminal,
    }
