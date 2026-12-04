import importlib
import json
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_ROOT = "spikes/spike-10-integration-evidence/fixtures"
FIXTURE_NAMES = (
    "数据格式选择矩阵-valid.json",
    "数据格式选择矩阵-invalid.json",
    "数据格式选择矩阵-boundary-empty.json",
    "数据格式选择矩阵-boundary-unicode.json",
)
matrix = importlib.import_module("数据格式选择矩阵")


def retain_valid_entries(document):
    complete_result = matrix.build_matrix(document)
    invalid_indexes = {
        int(diagnostic["location"].split("[", 1)[1].split("]", 1)[0])
        for diagnostic in complete_result["diagnostics"]
    }
    retained = [
        format_entry
        for index, format_entry in enumerate(document["formats"])
        if index not in invalid_indexes
    ]
    retained.sort(key=lambda format_entry: format_entry["format_id"])
    return {
        "formats": retained,
        "diagnostics": complete_result["diagnostics"],
    }


def compare_document(fixture_name, document):
    return {
        "fixture": f"{FIXTURE_ROOT}/{fixture_name}",
        "input_format_ids": [
            format_entry.get("format_id") for format_entry in document["formats"]
        ],
        "reject_entire_matrix": matrix.build_matrix(document),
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
