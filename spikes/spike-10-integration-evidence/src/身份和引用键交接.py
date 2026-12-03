def build_handoff_table(document):
    handoffs = sorted(document["handoffs"], key=lambda item: item["handoff_id"])
    return {"handoffs": handoffs, "diagnostics": []}
