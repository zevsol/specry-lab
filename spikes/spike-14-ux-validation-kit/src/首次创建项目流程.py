_COLLECTION_NAMES = ("ideas", "architecture", "flows", "tasks")
_IDEA_FIELDS = ("id", "statement")


def _diagnostic(code, path, message):
    return {"code": code, "path": path, "message": message}


def _is_text(value):
    return isinstance(value, str) and bool(value)


def _idea_location(idea, path):
    if _is_text(idea.get("id")):
        return f"'{idea['id']}'"
    return path


def validate_document(document):
    diagnostics = []
    if not isinstance(document, dict):
        return [_diagnostic("invalid_document", "", "首次项目草稿根值必须是对象。")]

    for name in _COLLECTION_NAMES:
        if name not in document:
            diagnostics.append(
                _diagnostic(
                    "missing_required_field",
                    f"/{name}",
                    f"根对象缺少必填数组 '{name}'。",
                )
            )
        elif not isinstance(document[name], list):
            diagnostics.append(
                _diagnostic(
                    "invalid_collection",
                    f"/{name}",
                    f"根字段 '{name}' 必须是数组。",
                )
            )

    for name in sorted(document.keys() - _COLLECTION_NAMES):
        diagnostics.append(
            _diagnostic(
                "unexpected_field",
                f"/{name}",
                f"根对象不允许额外字段 '{name}'。",
            )
        )

    ideas = document.get("ideas")
    if not isinstance(ideas, list):
        return diagnostics
    if not ideas:
        diagnostics.append(
            _diagnostic(
                "invalid_collection",
                "/ideas",
                "根字段 'ideas' 至少需要一项。",
            )
        )

    for index, idea in enumerate(ideas):
        path = f"/ideas/{index}"
        if not isinstance(idea, dict):
            diagnostics.append(
                _diagnostic("invalid_record", path, f"想法 {path} 必须是对象。")
            )
            continue

        location = _idea_location(idea, path)
        if "id" not in idea:
            diagnostics.append(
                _diagnostic(
                    "missing_id",
                    f"{path}/id",
                    f"想法 {path} 缺少必填字段 'id'。",
                )
            )
        elif not _is_text(idea["id"]):
            diagnostics.append(
                _diagnostic(
                    "invalid_id",
                    f"{path}/id",
                    f"想法 {path} 的 'id' 必须是非空字符串。",
                )
            )

        if "statement" not in idea:
            diagnostics.append(
                _diagnostic(
                    "missing_required_field",
                    f"{path}/statement",
                    f"想法 {location} 缺少必填字段 'statement'。",
                )
            )
        elif not _is_text(idea["statement"]):
            diagnostics.append(
                _diagnostic(
                    "invalid_text",
                    f"{path}/statement",
                    f"想法 {location} 的 'statement' 必须是非空字符串。",
                )
            )

        for name in sorted(idea.keys() - _IDEA_FIELDS):
            diagnostics.append(
                _diagnostic(
                    "unexpected_field",
                    f"{path}/{name}",
                    f"想法 {location} 不允许额外字段 '{name}'。",
                )
            )

    return diagnostics
