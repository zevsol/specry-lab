import importlib
import json
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_ROOT = "spikes/spike-10-integration-evidence/fixtures"
FIXTURE_NAMES = (
    "能力与证据目录-valid.json",
    "能力与证据目录-invalid.json",
    "能力与证据目录-boundary-empty.json",
    "能力与证据目录-boundary-unicode.json",
)
catalog = importlib.import_module("能力与证据目录")


def retain_valid_entries(document):
    complete_result = catalog.build_catalog(document)
    invalid_indexes = {
        int(diagnostic["location"].split("[", 1)[1].split("]", 1)[0])
        for diagnostic in complete_result["diagnostics"]
    }
    retained = [
        capability
        for index, capability in enumerate(document["capabilities"])
        if index not in invalid_indexes
    ]
    retained.sort(key=lambda capability: capability["capability_id"])
    return {
        "capabilities": retained,
        "diagnostics": complete_result["diagnostics"],
    }


def compare_document(fixture_name, document):
    return {
        "fixture": f"{FIXTURE_ROOT}/{fixture_name}",
        "input_capability_ids": [
            capability.get("capability_id")
            for capability in document["capabilities"]
        ],
        "reject_entire_catalog": catalog.build_catalog(document),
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
