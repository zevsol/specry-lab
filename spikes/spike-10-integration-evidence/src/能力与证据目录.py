def build_catalog(document):
    capabilities = sorted(
        document["capabilities"], key=lambda capability: capability["capability_id"]
    )
    return {"capabilities": capabilities, "diagnostics": []}
