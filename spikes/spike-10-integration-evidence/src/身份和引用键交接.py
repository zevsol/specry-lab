REQUIRED_FIELDS = (
    "handoff_id",
    "source_path",
    "source_id",
    "reference_key",
    "target_id",
)


def build_handoff_table(document):
    handoffs = document["handoffs"]
    diagnostics = []

    for index, handoff in enumerate(handoffs):
        for field in REQUIRED_FIELDS:
            if handoff.get(field) == "":
                location = f"handoffs[{index}].{field}"
                diagnostics.append(
                    {
                        "code": "empty_required_field",
                        "location": location,
                        "message": f"{location}: required field must not be empty.",
                    }
                )

    first_occurrences = {}
    for index, handoff in enumerate(handoffs):
        handoff_id = handoff.get("handoff_id")
        if not handoff_id:
            continue
        location = f"handoffs[{index}].handoff_id"
        if handoff_id in first_occurrences:
            first_location = (
                f"handoffs[{first_occurrences[handoff_id]}].handoff_id"
            )
            diagnostics.append(
                {
                    "code": "duplicate_handoff_id",
                    "location": location,
                    "message": (
                        f"{location}: duplicate handoff_id '{handoff_id}'; "
                        f"first declared at {first_location}."
                    ),
                }
            )
        else:
            first_occurrences[handoff_id] = index

    diagnostics.sort(
        key=lambda diagnostic: (
            diagnostic["location"],
            diagnostic["code"],
            diagnostic["message"],
        )
    )
    if diagnostics:
        return {"handoffs": [], "diagnostics": diagnostics}

    sorted_handoffs = sorted(handoffs, key=lambda item: item["handoff_id"])
    return {"handoffs": sorted_handoffs, "diagnostics": []}
