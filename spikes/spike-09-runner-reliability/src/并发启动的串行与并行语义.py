_MODES = ("parallel", "serial")


def run_batch(request):
    diagnostics = []
    if request["mode"] not in _MODES:
        diagnostics.append(
            {
                "code": "CONCURRENT_START_UNKNOWN_MODE",
                "path": "input.mode",
                "message": (
                    f"unknown mode {request['mode']!r}; expected one of: "
                    + ", ".join(_MODES)
                ),
            }
        )

    first_run_paths = {}
    for index, item in enumerate(request["requests"]):
        run_id = item["run_id"]
        path = f"input.requests[{index}].run_id"
        if not isinstance(run_id, str) or not run_id:
            diagnostics.append(
                {
                    "code": "CONCURRENT_START_INVALID_RUN_ID",
                    "path": path,
                    "message": "run_id must be a non-empty string",
                }
            )
        elif run_id in first_run_paths:
            diagnostics.append(
                {
                    "code": "CONCURRENT_START_DUPLICATE_RUN_ID",
                    "path": path,
                    "message": (
                        f"duplicate run_id {run_id!r}; "
                        f"first occurrence at {first_run_paths[run_id]}"
                    ),
                }
            )
        else:
            first_run_paths[run_id] = path

    if diagnostics:
        diagnostics.sort(
            key=lambda diagnostic: (
                diagnostic["path"],
                diagnostic["code"],
                diagnostic["message"],
            )
        )
        return {
            "batch_id": request["batch_id"],
            "mode": request["mode"],
            "runs": [],
            "max_in_flight": 0,
            "diagnostics": diagnostics,
        }

    runs = []
    next_start = 0

    for item in request["requests"]:
        started_at = next_start if request["mode"] == "serial" else 0
        finished_at = started_at + item["duration_ticks"]
        runs.append(
            {
                "run_id": item["run_id"],
                "started_at": started_at,
                "finished_at": finished_at,
                "outcome": "succeeded",
            }
        )
        if request["mode"] == "serial":
            next_start = finished_at

    return {
        "batch_id": request["batch_id"],
        "mode": request["mode"],
        "runs": runs,
        "max_in_flight": 1 if request["mode"] == "serial" else len(runs),
    }
