def process_cancellation(request):
    run_id = request["run_id"]
    deadline = request["deadline"]
    cancel_at = request["cancel_at"]
    cleanup = request["cleanup"]
    diagnostics = []
    deadline_is_integer = isinstance(deadline, int) and not isinstance(
        deadline, bool
    )
    cancel_at_is_integer = isinstance(cancel_at, int) and not isinstance(
        cancel_at, bool
    )

    if not isinstance(run_id, str) or not run_id:
        diagnostics.append(
            {
                "code": "DEADLINE_CANCELLATION_INVALID_RUN_ID",
                "path": "input.run_id",
                "message": "run_id must be a non-empty string",
            }
        )
    if not deadline_is_integer:
        diagnostics.append(
            {
                "code": "DEADLINE_CANCELLATION_INVALID_DEADLINE",
                "path": "input.deadline",
                "message": "deadline must be an integer",
            }
        )
    if not cancel_at_is_integer:
        diagnostics.append(
            {
                "code": "DEADLINE_CANCELLATION_INVALID_CANCEL_AT",
                "path": "input.cancel_at",
                "message": "cancel_at must be an integer",
            }
        )
    if (
        deadline_is_integer
        and cancel_at_is_integer
        and not 0 <= cancel_at < deadline
    ):
        diagnostics.append(
            {
                "code": "DEADLINE_CANCELLATION_CANCEL_NOT_BEFORE_DEADLINE",
                "path": "input.cancel_at",
                "message": (
                    "cancel_at must satisfy 0 <= cancel_at < deadline; "
                    f"got cancel_at={cancel_at}, deadline={deadline}"
                ),
            }
        )
    if cleanup != "terminated":
        diagnostics.append(
            {
                "code": "DEADLINE_CANCELLATION_UNKNOWN_CLEANUP",
                "path": "input.cleanup",
                "message": f"unknown cleanup {cleanup!r}; expected: terminated",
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
            "run_id": run_id,
            "outcome": None,
            "terminal_history": [],
            "cancellation": None,
            "diagnostics": diagnostics,
        }

    return {
        "run_id": run_id,
        "outcome": "cancelled",
        "terminal_history": ["cancelled"],
        "cancellation": {
            "requested_at": cancel_at,
            "target": "child",
            "action": "terminate",
            "cleanup": cleanup,
        },
    }
