import copy
from collections import Counter
import json
from pathlib import Path
import sys

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from root_object_与_additional_properties import validate_document

SCALE_LADDER = (1, 10, 100, 1000)
VALID_FIXTURE = (
    SPIKE_DIR / "fixtures" / "root-object-与-additional-properties-valid.json"
)


def build_document(additional_property_count):
    with VALID_FIXTURE.open(encoding="utf-8") as fixture_file:
        document = json.load(fixture_file)
    for index in range(additional_property_count):
        document[f"extra/{index:04d}~雪"] = {"synthetic_index": index}
    return document


def benchmark_scale(additional_property_count):
    document = build_document(additional_property_count)
    original = copy.deepcopy(document)
    diagnostics = validate_document(document)
    paths = [diagnostic["path"] for diagnostic in diagnostics]

    return {
        "additional_property_count": additional_property_count,
        "root_property_count": len(document),
        "diagnostic_count": len(diagnostics),
        "diagnostic_counts": dict(Counter(d["code"] for d in diagnostics)),
        "first_diagnostic_path": paths[0] if paths else None,
        "last_diagnostic_path": paths[-1] if paths else None,
        "diagnostics_sorted_by_path": paths == sorted(paths),
        "input_unchanged": document == original,
    }


def run_benchmark():
    return [benchmark_scale(scale) for scale in SCALE_LADDER]


def main():
    for row in run_benchmark():
        print(json.dumps(row, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
