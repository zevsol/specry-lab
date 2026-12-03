def run_batch(request):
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
