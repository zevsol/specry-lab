REQUIRED_FIELDS = (
    "capability_id",
    "source_path",
    "input_contract",
    "output_contract",
    "evidence_status",
)


def build_catalog(document):
    capabilities = document["capabilities"]
    diagnostics = []

    for index, capability in enumerate(capabilities):
        for field in REQUIRED_FIELDS:
            if capability.get(field) == "":
                location = f"capabilities[{index}].{field}"
                diagnostics.append(
                    {
                        "code": "empty_required_field",
                        "location": location,
                        "message": f"{location}: required field must not be empty.",
                    }
                )

    first_occurrences = {}
    for index, capability in enumerate(capabilities):
        capability_id = capability.get("capability_id")
        if not capability_id:
            continue
        location = f"capabilities[{index}].capability_id"
        if capability_id in first_occurrences:
            first_location = (
                f"capabilities[{first_occurrences[capability_id]}].capability_id"
            )
            diagnostics.append(
                {
                    "code": "duplicate_capability_id",
                    "location": location,
                    "message": (
                        f"{location}: duplicate capability_id '{capability_id}'; "
                        f"first declared at {first_location}."
                    ),
                }
            )
        else:
            first_occurrences[capability_id] = index

    diagnostics.sort(
        key=lambda diagnostic: (
            diagnostic["location"],
            diagnostic["code"],
            diagnostic["message"],
        )
    )
    if diagnostics:
        return {"capabilities": [], "diagnostics": diagnostics}

    sorted_capabilities = sorted(
        capabilities, key=lambda capability: capability["capability_id"]
    )
    return {"capabilities": sorted_capabilities, "diagnostics": []}
