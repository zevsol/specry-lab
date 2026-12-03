from 幂等请求键 import process_requests


def handle_request(request):
    result = process_requests(request)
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
