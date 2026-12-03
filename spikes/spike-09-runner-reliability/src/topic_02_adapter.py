from 并发启动的串行与并行语义 import run_batch


def handle_request(request):
    result = run_batch(request)
    response = {"ok": "diagnostics" not in result, "result": result}
    if not response["ok"]:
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
