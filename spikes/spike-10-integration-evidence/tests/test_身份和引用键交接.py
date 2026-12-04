import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
handoff = importlib.import_module("身份和引用键交接")


class IdentityReferenceHandoffTests(unittest.TestCase):
    def test_valid_fixture_sorts_handoffs_and_preserves_fields(self):
        fixture_path = SPIKE_DIR / "fixtures" / "身份和引用键交接-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "handoffs": [
                {
                    "handoff_id": "spike-01.slice-to-operation",
                    "source_path": (
                        "spikes/spike-01-yaml-projector/fixtures/"
                        "shared-operation.yaml"
                    ),
                    "source_id": "slice.web-checkout",
                    "reference_key": "slices[0].operation_ids[0]",
                    "target_id": "op.submit-order",
                },
                {
                    "handoff_id": "spike-03.task-to-flow",
                    "source_path": (
                        "spikes/spike-03-decomposer-contract/fixtures/valid/"
                        "multi-phase.json"
                    ),
                    "source_id": "task.synthetic.collect-records",
                    "reference_key": "/tasks/0/flowRefs/0",
                    "target_id": "flow.synthetic.weekly-digest",
                },
            ],
            "diagnostics": [],
        }

        actual = handoff.build_handoff_table(document)

        self.assertEqual(actual, expected)

    def test_invalid_fixture_returns_precise_locatable_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "身份和引用键交接-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "handoffs": [],
            "diagnostics": [
                {
                    "code": "empty_required_field",
                    "location": "handoffs[0].target_id",
                    "message": (
                        "handoffs[0].target_id: "
                        "required field must not be empty."
                    ),
                }
            ],
        }

        self.assertEqual(handoff.build_handoff_table(document), expected)

    def test_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_DIR / "fixtures" / "身份和引用键交接-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        duplicate_id = document["handoffs"][0]["handoff_id"]
        document["handoffs"][1]["handoff_id"] = duplicate_id
        empty_source_entry = dict(document["handoffs"][0])
        empty_source_entry["handoff_id"] = "spike-05.empty-source"
        empty_source_entry["source_path"] = ""
        document["handoffs"].append(empty_source_entry)

        expected = {
            "handoffs": [],
            "diagnostics": [
                {
                    "code": "duplicate_handoff_id",
                    "location": "handoffs[1].handoff_id",
                    "message": (
                        "handoffs[1].handoff_id: duplicate handoff_id "
                        "'spike-03.task-to-flow'; first declared at "
                        "handoffs[0].handoff_id."
                    ),
                },
                {
                    "code": "empty_required_field",
                    "location": "handoffs[2].source_path",
                    "message": (
                        "handoffs[2].source_path: "
                        "required field must not be empty."
                    ),
                },
            ],
        }

        first_result = handoff.build_handoff_table(document)
        second_result = handoff.build_handoff_table(document)

        self.assertEqual(first_result, expected)
        self.assertEqual(second_result, expected)


    def test_empty_handoffs_boundary_returns_empty_result(self):
        fixture_path = SPIKE_DIR / "fixtures" / "身份和引用键交接-boundary-empty.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {"handoffs": [], "diagnostics": []}

        self.assertEqual(handoff.build_handoff_table(document), expected)

    def test_unicode_boundary_uses_code_point_order_without_normalization(self):
        fixture_path = SPIKE_DIR / "fixtures" / "身份和引用键交接-boundary-unicode.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)

        expected = {
            "handoffs": [
                {
                    "handoff_id": "handoff.é",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "身份和引用键交接.md"
                    ),
                    "source_id": "task.é",
                    "reference_key": "/tasks/é/flowRefs/0",
                    "target_id": "flow.é",
                },
                {
                    "handoff_id": "handoff.é",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "身份和引用键交接.md"
                    ),
                    "source_id": "task.é",
                    "reference_key": "/tasks/é/flowRefs/0",
                    "target_id": "flow.é",
                },
                {
                    "handoff_id": "handoff.😀",
                    "source_path": (
                        "docs/research/spike-10-integration-evidence/topics/"
                        "身份和引用键交接.md"
                    ),
                    "source_id": "task.😀",
                    "reference_key": "/tasks/😀/flowRefs/0",
                    "target_id": "flow.😀",
                },
            ],
            "diagnostics": [],
        }

        self.assertEqual(handoff.build_handoff_table(document), expected)


if __name__ == "__main__":
    unittest.main()
