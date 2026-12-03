def process_requests(request):
    saved = {}
    results = []
    execution_count = 0

    for item in request["requests"]:
        key = item["idempotency_key"]
        if key in saved:
            original_request, response = saved[key]
            if item != original_request:
                raise ValueError("idempotency key reused with a different request")
            disposition = "replayed"
        else:
            response = {
                "ok": True,
                "result": {
                    "request_id": item["request_id"],
                    "run_id": item["run_id"],
                    "idempotency_key": key,
                    "attempt": item["attempt"],
                    "outcome": item["planned_outcome"],
                },
            }
            saved[key] = (item, response)
            disposition = "executed"
            execution_count += 1

        results.append({"disposition": disposition, "response": response})

    return {
        "fixture_id": request["fixture_id"],
        "results": results,
        "execution_count": execution_count,
    }
