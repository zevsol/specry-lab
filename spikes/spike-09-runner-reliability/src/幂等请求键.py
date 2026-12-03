_MAX_IDEMPOTENCY_KEY_LENGTH = 128


def process_requests(request):
    saved = {}
    results = []
    diagnostics = []
    execution_count = 0

    for index, item in enumerate(request["requests"]):
        key = item["idempotency_key"]
        path = f"input.requests[{index}].idempotency_key"
        if not isinstance(key, str) or not key:
            diagnostics.append(
                {
                    "code": "IDEMPOTENCY_KEY_INVALID",
                    "path": path,
                    "message": "idempotency_key must be a non-empty string",
                }
            )
            continue
        if len(key) > _MAX_IDEMPOTENCY_KEY_LENGTH:
            diagnostics.append(
                {
                    "code": "IDEMPOTENCY_KEY_TOO_LONG",
                    "path": path,
                    "message": (
                        "idempotency_key must contain at most "
                        f"{_MAX_IDEMPOTENCY_KEY_LENGTH} characters"
                    ),
                }
            )
            continue
        if key in saved:
            original_index, original_request, response = saved[key]
            if item != original_request:
                field = next(
                    field
                    for field in sorted(set(item) | set(original_request))
                    if item.get(field) != original_request.get(field)
                )
                diagnostics.append(
                    {
                        "code": "IDEMPOTENCY_KEY_CONFLICT",
                        "path": f"input.requests[{index}].{field}",
                        "message": (
                            f"{field} differs for idempotency key {key!r}; "
                            f"first occurrence at input.requests[{original_index}]"
                        ),
                    }
                )
                continue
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
            saved[key] = (index, item, response)
            disposition = "executed"
            execution_count += 1

        results.append({"disposition": disposition, "response": response})

    if diagnostics:
        diagnostics.sort(
            key=lambda diagnostic: (
                diagnostic["path"],
                diagnostic["code"],
                diagnostic["message"],
            )
        )
        return {
            "fixture_id": request["fixture_id"],
            "results": [],
            "execution_count": 0,
            "diagnostics": diagnostics,
        }

    return {
        "fixture_id": request["fixture_id"],
        "results": results,
        "execution_count": execution_count,
    }
