_COLLECTIONS = ("ideas", "architecture", "flows", "tasks")


def validate_document(document):
    """Return deterministic duplicate unit-ID diagnostics without mutating input."""
    seen_ids = set()
    diagnostics = []

    for collection_name in _COLLECTIONS:
        for index, record in enumerate(document.get(collection_name, [])):
            unit_id = record.get("id")
            if not isinstance(unit_id, str) or not unit_id:
                continue
            if unit_id in seen_ids:
                diagnostics.append(
                    {
                        "code": "duplicate_unit_id",
                        "path": f"/{collection_name}/{index}/id",
                        "message": f"重复的 unit ID '{unit_id}'。",
                    }
                )
            else:
                seen_ids.add(unit_id)

    return diagnostics
