_TRANSITIONS = {
    ("queued", "dispatch"): ("running", False),
    ("running", "succeed"): ("succeeded", True),
    ("running", "fail"): ("failed", True),
    ("running", "cancel"): ("cancelled", True),
    ("running", "timeout"): ("timed_out", True),
}


def transition(request):
    from_state = request["from_state"]
    event = request["event"]
    to_state, is_terminal = _TRANSITIONS[(from_state, event)]
    return {
        "accepted": True,
        "run_id": request["run_id"],
        "from_state": from_state,
        "event": event,
        "to_state": to_state,
        "is_terminal": is_terminal,
    }
