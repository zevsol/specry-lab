_COLLECTIONS = (
    ("ideas", "想法", ("id", "statement")),
    ("architecture", "架构记录", ("id", "statement", "ideaRefs", "kind", "status")),
    ("flows", "流程", ("id", "description", "architectureRefs")),
    ("tasks", "任务", ("id", "description", "flowRefs")),
)


def _diagnostic(code, path, message):
    return {"code": code, "path": path, "message": message}


def _location(record, path):
    record_id = record.get("id")
    if isinstance(record_id, str) and record_id:
        return f"'{record_id}'"
    return path


def _check_required_fields(record, fields, path, label, diagnostics):
    location = _location(record, path)
    for field in fields:
        if field in record:
            continue
        code = "missing_id" if field == "id" else "missing_required_field"
        diagnostics.append(
            _diagnostic(
                code,
                f"{path}/{field}",
                f"{label} {location} 缺少必填字段 '{field}'。",
            )
        )


def _check_assertions(task, path, diagnostics):
    location = _location(task, path)
    assertions_path = f"{path}/assertions"
    if "assertions" not in task:
        diagnostics.append(
            _diagnostic(
                "missing_acceptance_assertions",
                assertions_path,
                f"任务 {location} 至少需要一项验收断言。",
            )
        )
        return

    assertions = task["assertions"]
    if not isinstance(assertions, list):
        diagnostics.append(
            _diagnostic(
                "invalid_assertions",
                assertions_path,
                f"任务 {location} 的 'assertions' 必须是数组。",
            )
        )
        return

    for index, assertion in enumerate(assertions):
        assertion_path = f"{assertions_path}/{index}"
        if not isinstance(assertion, dict):
            diagnostics.append(
                _diagnostic(
                    "invalid_assertion",
                    assertion_path,
                    f"任务 {location} 的验收断言 {assertion_path} 必须是对象。",
                )
            )
            continue
        fields = ("description", "expected")
        _check_required_fields(
            assertion,
            fields,
            assertion_path,
            f"任务 {location} 的验收断言",
            diagnostics,
        )
        for field in fields:
            if field not in assertion:
                continue
            value = assertion[field]
            if isinstance(value, str) and value:
                continue
            diagnostics.append(
                _diagnostic(
                    "invalid_text",
                    f"{assertion_path}/{field}",
                    (
                        f"任务 {location} 的验收断言 {assertion_path} 的 "
                        f"'{field}' 必须是非空字符串。"
                    ),
                )
            )


def validate_document(document):
    """Return deterministic required-field diagnostics without mutating input."""
    if not isinstance(document, dict):
        return [_diagnostic("invalid_document", "", "拆解契约根值必须是对象。")]

    diagnostics = []
    for name, label, fields in _COLLECTIONS:
        collection_path = f"/{name}"
        if name not in document:
            diagnostics.append(
                _diagnostic(
                    "missing_required_field",
                    collection_path,
                    f"根对象缺少必填数组 '{name}'。",
                )
            )
            continue
        collection = document[name]
        if not isinstance(collection, list):
            diagnostics.append(
                _diagnostic(
                    "invalid_collection",
                    collection_path,
                    f"根字段 '{name}' 必须是数组。",
                )
            )
            continue

        for index, record in enumerate(collection):
            path = f"{collection_path}/{index}"
            if not isinstance(record, dict):
                diagnostics.append(
                    _diagnostic(
                        "invalid_record", path, f"{label} {path} 必须是对象。"
                    )
                )
                continue
            _check_required_fields(record, fields, path, label, diagnostics)
            if name == "tasks":
                _check_assertions(record, path, diagnostics)

    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
