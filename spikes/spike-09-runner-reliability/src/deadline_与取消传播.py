def process_cancellation(request):
    return {
        "run_id": request["run_id"],
        "outcome": "cancelled",
        "terminal_history": ["cancelled"],
        "cancellation": {
            "requested_at": request["cancel_at"],
            "target": "child",
            "action": "terminate",
            "cleanup": request["cleanup"],
        },
    }
