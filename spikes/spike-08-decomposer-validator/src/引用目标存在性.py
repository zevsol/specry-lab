_REFERENCE_RULES = (
    ("architecture", "ideaRefs", "ideas", "架构记录", "来源想法"),
    ("flows", "architectureRefs", "architecture", "流程", "架构引用"),
    ("tasks", "flowRefs", "flows", "任务", "流程引用"),
)


def _location(record, path):
    unit_id = record.get("id")
    if isinstance(unit_id, str) and unit_id:
        return f"'{unit_id}'"
    return path


def validate_document(document):
    """Return deterministic reference diagnostics without mutating input."""
    target_ids = {}
    for collection_name in ("ideas", "architecture", "flows"):
        target_ids[collection_name] = {
            record["id"]
            for record in document.get(collection_name, [])
            if isinstance(record.get("id"), str) and record["id"]
        }

    diagnostics = []
    for collection_name, field, target_collection, label, reference_label in _REFERENCE_RULES:
        for record_index, record in enumerate(document.get(collection_name, [])):
            record_path = f"/{collection_name}/{record_index}"
            location = _location(record, record_path)
            for reference_index, reference in enumerate(record.get(field, [])):
                reference_path = f"{record_path}/{field}/{reference_index}"
                if not isinstance(reference, str) or not reference:
                    diagnostics.append(
                        {
                            "code": "invalid_reference",
                            "path": reference_path,
                            "message": (
                                f"{label} {location} 的{reference_label}"
                                "必须是非空字符串 ID。"
                            ),
                        }
                    )
                    continue
                if reference in target_ids[target_collection]:
                    continue
                diagnostics.append(
                    {
                        "code": "dangling_reference",
                        "path": reference_path,
                        "message": (
                            f"{label} {location} 的{reference_label} "
                            f"'{reference}' 不存在。"
                        ),
                    }
                )

    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
