from runner_状态转换表 import transition


def handle_request(request):
    result = transition(request)
    response = {"ok": result["accepted"], "result": result}
    if not result["accepted"]:
        response["error"] = {
            "code": result["diagnostics"][0]["code"],
            "issues": result["diagnostics"],
        }
    return response


def invalid_json_response():
    return {
        "ok": False,
        "error": {
            "code": "invalid_json",
            "issues": [
                {
                    "path": "$",
                    "code": "invalid_json",
                    "message": "Expected one valid JSON value.",
                }
            ],
        },
    }
