REQUIRED_FIELDS = (
    "format_id",
    "source_path",
    "input_contract",
    "output_contract",
)


def build_matrix(document):
    formats = document["formats"]
    diagnostics = []

    for index, format_entry in enumerate(formats):
        for field in REQUIRED_FIELDS:
            if format_entry.get(field) == "":
                location = f"formats[{index}].{field}"
                diagnostics.append(
                    {
                        "code": "empty_required_field",
                        "location": location,
                        "message": f"{location}: required field must not be empty.",
                    }
                )

    first_occurrences = {}
    for index, format_entry in enumerate(formats):
        format_id = format_entry.get("format_id")
        if not format_id:
            continue
        location = f"formats[{index}].format_id"
        if format_id in first_occurrences:
            first_location = (
                f"formats[{first_occurrences[format_id]}].format_id"
            )
            diagnostics.append(
                {
                    "code": "duplicate_format_id",
                    "location": location,
                    "message": (
                        f"{location}: duplicate format_id '{format_id}'; "
                        f"first declared at {first_location}."
                    ),
                }
            )
        else:
            first_occurrences[format_id] = index

    diagnostics.sort(
        key=lambda diagnostic: (
            diagnostic["location"],
            diagnostic["code"],
            diagnostic["message"],
        )
    )
    if diagnostics:
        return {"formats": [], "diagnostics": diagnostics}

    sorted_formats = sorted(formats, key=lambda item: item["format_id"])
    return {"formats": sorted_formats, "diagnostics": []}
