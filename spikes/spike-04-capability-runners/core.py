JsonObject = dict[str, object]


def normalize_text(request: JsonObject) -> JsonObject:
    if not isinstance(request, dict):
        return _invalid_input("$", "invalid_type", "Expected an object.")
    if "text" not in request:
        return _invalid_input("$.text", "required", "Expected text to be provided.")

    text = request["text"]
    if not isinstance(text, str):
        return _invalid_input("$.text", "invalid_type", "Expected text to be a string.")

    normalized_text = " ".join(text.split())
    return {
        "ok": True,
        "result": {
            "normalized_text": normalized_text,
            "character_count": len(normalized_text),
        },
    }


def _invalid_input(path: str, code: str, message: str) -> JsonObject:
    return {
        "ok": False,
        "error": {
            "code": "invalid_input",
            "issues": [{"path": path, "code": code, "message": message}],
        },
    }
