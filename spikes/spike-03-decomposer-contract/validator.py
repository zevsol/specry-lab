"""Experimental, read-only validator for the synthetic decomposer contract."""

_COLLECTION_LABELS = {
    "ideas": "想法",
    "architecture": "架构记录",
    "flows": "流程",
    "tasks": "任务",
}


def _diagnostic(code, path, message):
    return {"code": code, "path": path, "message": message}


def _is_text(value):
    return isinstance(value, str) and bool(value)


def _location(record, path):
    if _is_text(record.get("id")):
        return f"'{record['id']}'"
    return path


def _require_text(record, field, path, label, diagnostics):
    location = _location(record, path)
    field_path = f"{path}/{field}"
    if field not in record:
        diagnostics.append(
            _diagnostic(
                "missing_required_field",
                field_path,
                f"{label} {location} 缺少必填字段 '{field}'。",
            )
        )
    elif not _is_text(record[field]):
        diagnostics.append(
            _diagnostic(
                "invalid_text",
                field_path,
                f"{label} {location} 的 '{field}' 必须是非空字符串。",
            )
        )


def _validate_references(
    record,
    field,
    path,
    label,
    diagnostics,
    target_ids=None,
    reference_label="引用",
    required=True,
):
    location = _location(record, path)
    field_path = f"{path}/{field}"
    if field not in record:
        if required:
            diagnostics.append(
                _diagnostic(
                    "missing_required_field",
                    field_path,
                    f"{label} {location} 缺少必填字段 '{field}'。",
                )
            )
        return
    references = record[field]
    if not isinstance(references, list):
        diagnostics.append(
            _diagnostic(
                "invalid_references",
                field_path,
                f"{label} {location} 的 '{field}' 必须是字符串 ID 数组。",
            )
        )
        return
    if required and not references:
        diagnostics.append(
            _diagnostic(
                "missing_references",
                field_path,
                f"{label} {location} 的 '{field}' 至少需要一个引用。",
            )
        )
    seen = set()
    for index, reference in enumerate(references):
        reference_path = f"{field_path}/{index}"
        if not _is_text(reference):
            diagnostics.append(
                _diagnostic(
                    "invalid_reference",
                    reference_path,
                    f"{label} {location} 的{reference_label}必须是非空字符串 ID。",
                )
            )
            continue
        if reference in seen:
            diagnostics.append(
                _diagnostic(
                    "duplicate_reference",
                    reference_path,
                    f"{label} {location} 的{reference_label} '{reference}' 重复。",
                )
            )
        seen.add(reference)
        if target_ids is not None and reference not in target_ids:
            diagnostics.append(
                _diagnostic(
                    "dangling_reference",
                    reference_path,
                    f"{label} {location} 的{reference_label} '{reference}' 不存在。",
                )
            )


def validate_document(document):
    """Return deterministic diagnostics without mutating the supplied document."""
    diagnostics = []
    if not isinstance(document, dict):
        return [_diagnostic("invalid_document", "", "拆解契约根值必须是对象。")]

    collections = {}
    for name in _COLLECTION_LABELS:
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
        else:
            collections[name] = document[name]

    ids = {name: set() for name in _COLLECTION_LABELS}
    records = {name: [] for name in _COLLECTION_LABELS}
    for name, items in collections.items():
        label = _COLLECTION_LABELS[name]
        for index, record in enumerate(items):
            path = f"/{name}/{index}"
            if not isinstance(record, dict):
                diagnostics.append(
                    _diagnostic(
                        "invalid_record",
                        path,
                        f"{label} {path} 必须是对象。",
                    )
                )
                continue
            records[name].append((index, record, path))
            if "id" not in record:
                diagnostics.append(
                    _diagnostic(
                        "missing_id",
                        f"{path}/id",
                        f"{label} {path} 缺少必填字段 'id'。",
                    )
                )
            elif not _is_text(record["id"]):
                diagnostics.append(
                    _diagnostic(
                        "invalid_id",
                        f"{path}/id",
                        f"{label} {path} 的 'id' 必须是非空字符串。",
                    )
                )
            else:
                ids[name].add(record["id"])

    for _, record, path in records["ideas"]:
        _require_text(record, "statement", path, "想法", diagnostics)

    for _, record, path in records["architecture"]:
        location = _location(record, path)
        _require_text(record, "statement", path, "架构记录", diagnostics)
        _validate_references(
            record,
            "ideaRefs",
            path,
            "架构记录",
            diagnostics,
            ids["ideas"],
            "来源想法",
        )
        for field in ("kind", "status"):
            if field not in record:
                diagnostics.append(
                    _diagnostic(
                        "missing_required_field",
                        f"{path}/{field}",
                        f"架构记录 {location} 缺少必填字段 '{field}'。",
                    )
                )
        kind = record.get("kind")
        status = record.get("status")
        if kind not in {"decision", "assumption", "question"}:
            if "kind" in record:
                diagnostics.append(
                    _diagnostic(
                        "invalid_kind",
                        f"{path}/kind",
                        f"架构记录 {location} 的 'kind' 不受支持。",
                    )
                )
        elif status not in {"confirmed", "pending"}:
            if "status" in record:
                diagnostics.append(
                    _diagnostic(
                        "invalid_status",
                        f"{path}/status",
                        f"架构记录 {location} 的 'status' 不受支持。",
                    )
                )
        elif kind == "decision" and status != "confirmed":
            diagnostics.append(
                _diagnostic(
                    "decision_must_be_confirmed",
                    f"{path}/status",
                    f"决定 {location} 必须标为 'confirmed'，不得保持 '{status}'。",
                )
            )
        elif kind in {"assumption", "question"} and status != "pending":
            subject = "假设" if kind == "assumption" else "问题"
            code = (
                "assumption_must_be_pending"
                if kind == "assumption"
                else "question_must_be_pending"
            )
            diagnostics.append(
                _diagnostic(
                    code,
                    f"{path}/status",
                    f"{subject} {location} 必须保持 'pending'，不得标为 '{status}'。",
                )
            )

    for _, record, path in records["flows"]:
        _require_text(record, "description", path, "流程", diagnostics)
        _validate_references(
            record,
            "architectureRefs",
            path,
            "流程",
            diagnostics,
            ids["architecture"],
            "架构引用",
        )

    for _, record, path in records["tasks"]:
        location = _location(record, path)
        _require_text(record, "description", path, "任务", diagnostics)
        _validate_references(
            record,
            "flowRefs",
            path,
            "任务",
            diagnostics,
            ids["flows"],
            "流程引用",
        )
        _validate_references(
            record,
            "dependsOn",
            path,
            "任务",
            diagnostics,
            ids["tasks"],
            "依赖",
            required=False,
        )
        for field, reference_label in (
            ("skillRefs", "技能引用"),
            ("platformRefs", "平台引用"),
        ):
            _validate_references(
                record,
                field,
                path,
                "任务",
                diagnostics,
                reference_label=reference_label,
                required=False,
            )
        assertions = record.get("assertions")
        if "assertions" not in record or assertions == []:
            diagnostics.append(
                _diagnostic(
                    "missing_acceptance_assertions",
                    f"{path}/assertions",
                    f"任务 {location} 至少需要一项验收断言。",
                )
            )
        elif not isinstance(assertions, list):
            diagnostics.append(
                _diagnostic(
                    "invalid_assertions",
                    f"{path}/assertions",
                    f"任务 {location} 的 'assertions' 必须是数组。",
                )
            )
        else:
            for index, assertion in enumerate(assertions):
                assertion_path = f"{path}/assertions/{index}"
                if not isinstance(assertion, dict):
                    diagnostics.append(
                        _diagnostic(
                            "invalid_assertion",
                            assertion_path,
                            f"任务 {location} 的验收断言 {assertion_path} 必须是对象。",
                        )
                    )
                    continue
                for field in ("description", "expected"):
                    _require_text(
                        assertion,
                        field,
                        assertion_path,
                        f"任务 {location} 的验收断言",
                        diagnostics,
                    )

    return diagnostics
