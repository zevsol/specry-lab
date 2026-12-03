_COLLECTIONS = ("ideas", "architecture", "flows", "tasks")


def validate_document(document):
    """Return deterministic duplicate unit-ID diagnostics without mutating input."""
    seen_ids = {}
    diagnostics = []

    for collection_name in _COLLECTIONS:
        for index, record in enumerate(document.get(collection_name, [])):
            unit_id = record.get("id")
            if not isinstance(unit_id, str) or not unit_id:
                continue
            path = f"/{collection_name}/{index}/id"
            if unit_id in seen_ids:
                first_path = seen_ids[unit_id]
                diagnostics.append(
                    {
                        "code": "duplicate_unit_id",
                        "path": path,
                        "message": (
                            f"unit ID '{unit_id}' 重复，"
                            f"首次定义位于 {first_path}。"
                        ),
                    }
                )
            else:
                seen_ids[unit_id] = path

    diagnostics.sort(key=lambda diagnostic: diagnostic["path"])
    return diagnostics
