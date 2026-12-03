def build_matrix(document):
    formats = sorted(document["formats"], key=lambda item: item["format_id"])
    return {"formats": formats, "diagnostics": []}
