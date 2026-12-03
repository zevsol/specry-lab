import importlib
import json
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_ROOT = "spikes/spike-10-integration-evidence/fixtures"
FIXTURE_NAMES = (
    "身份和引用键交接-valid.json",
    "身份和引用键交接-invalid.json",
    "身份和引用键交接-boundary-empty.json",
    "身份和引用键交接-boundary-unicode.json",
)
handoff = importlib.import_module("身份和引用键交接")


def retain_valid_entries(document):
    complete_result = handoff.build_handoff_table(document)
    invalid_indexes = {
        int(diagnostic["location"].split("[", 1)[1].split("]", 1)[0])
        for diagnostic in complete_result["diagnostics"]
    }
    retained = [
        handoff_entry
        for index, handoff_entry in enumerate(document["handoffs"])
        if index not in invalid_indexes
    ]
    retained.sort(key=lambda handoff_entry: handoff_entry["handoff_id"])
    return {
        "handoffs": retained,
        "diagnostics": complete_result["diagnostics"],
    }


def compare_document(fixture_name, document):
    return {
        "fixture": f"{FIXTURE_ROOT}/{fixture_name}",
        "input_handoff_ids": [
            handoff_entry.get("handoff_id")
            for handoff_entry in document["handoffs"]
        ],
        "reject_entire_table": handoff.build_handoff_table(document),
        "retain_valid_entries": retain_valid_entries(document),
    }


def compare_fixtures():
    comparisons = []
    for fixture_name in FIXTURE_NAMES:
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        comparisons.append(compare_document(fixture_name, document))
    return {"comparisons": comparisons}


def main():
    print(json.dumps(compare_fixtures(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
