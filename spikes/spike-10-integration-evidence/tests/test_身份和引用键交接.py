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


if __name__ == "__main__":
    unittest.main()
