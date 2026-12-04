import copy
import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
comparison = importlib.import_module("compare_身份和引用键交接")


class HandoffStrategyComparisonTests(unittest.TestCase):
    def load_fixture(self, name):
        with (SPIKE_DIR / "fixtures" / name).open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_cli_uses_fixed_fixture_group_and_is_deterministic(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "src" / "compare_身份和引用键交接.py"),
        ]

        first = subprocess.run(command, check=True, capture_output=True, text=True)
        second = subprocess.run(command, check=True, capture_output=True, text=True)
        payload = json.loads(first.stdout)

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(
            [row["fixture"] for row in payload["comparisons"]],
            [
                "spikes/spike-10-integration-evidence/fixtures/"
                "身份和引用键交接-valid.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "身份和引用键交接-invalid.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "身份和引用键交接-boundary-empty.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "身份和引用键交接-boundary-unicode.json",
            ],
        )

    def test_valid_empty_and_unicode_inputs_have_identical_strategy_results(self):
        expected_orders = {
            "身份和引用键交接-valid.json": [
                "spike-01.slice-to-operation",
                "spike-03.task-to-flow",
            ],
            "身份和引用键交接-boundary-empty.json": [],
            "身份和引用键交接-boundary-unicode.json": [
                "handoff.é",
                "handoff.é",
                "handoff.😀",
            ],
        }
        rows = {
            Path(row["fixture"]).name: row
            for row in comparison.compare_fixtures()["comparisons"]
        }

        for fixture_name, expected_order in expected_orders.items():
            with self.subTest(fixture=fixture_name):
                row = rows[fixture_name]
                rejected = row["reject_entire_table"]
                retained = row["retain_valid_entries"]
                self.assertEqual(retained, rejected)
                self.assertEqual(
                    [item["handoff_id"] for item in rejected["handoffs"]],
                    expected_order,
                )
                self.assertEqual(rejected["diagnostics"], [])

    def test_invalid_fixture_compares_rejection_with_retaining_valid_entry(self):
        fixture_name = "身份和引用键交接-invalid.json"
        document = self.load_fixture(fixture_name)

        result = comparison.compare_document(fixture_name, document)

        expected_diagnostic = {
            "code": "empty_required_field",
            "location": "handoffs[0].target_id",
            "message": (
                "handoffs[0].target_id: required field must not be empty."
            ),
        }
        self.assertEqual(
            result["input_handoff_ids"],
            ["spike-03.task-to-flow", "spike-01.slice-to-operation"],
        )
        self.assertEqual(result["reject_entire_table"]["handoffs"], [])
        self.assertEqual(
            result["retain_valid_entries"]["handoffs"],
            [document["handoffs"][1]],
        )
        self.assertEqual(
            result["reject_entire_table"]["diagnostics"],
            [expected_diagnostic],
        )
        self.assertEqual(
            result["retain_valid_entries"]["diagnostics"],
            [expected_diagnostic],
        )

    def test_retaining_entries_preserves_duplicate_diagnostic(self):
        fixture_name = "身份和引用键交接-valid.json"
        document = self.load_fixture(fixture_name)
        duplicate_id = document["handoffs"][0]["handoff_id"]
        document["handoffs"][1]["handoff_id"] = duplicate_id

        result = comparison.compare_document(fixture_name, document)

        expected_diagnostic = {
            "code": "duplicate_handoff_id",
            "location": "handoffs[1].handoff_id",
            "message": (
                "handoffs[1].handoff_id: duplicate handoff_id "
                "'spike-03.task-to-flow'; first declared at "
                "handoffs[0].handoff_id."
            ),
        }
        self.assertEqual(result["reject_entire_table"]["handoffs"], [])
        self.assertEqual(
            result["reject_entire_table"]["diagnostics"],
            [expected_diagnostic],
        )
        self.assertEqual(
            result["retain_valid_entries"]["handoffs"],
            [document["handoffs"][0]],
        )
        self.assertEqual(
            result["retain_valid_entries"]["diagnostics"],
            [expected_diagnostic],
        )

    def test_comparison_does_not_mutate_shared_input(self):
        fixture_name = "身份和引用键交接-invalid.json"
        document = self.load_fixture(fixture_name)
        original = copy.deepcopy(document)

        first = comparison.compare_document(fixture_name, document)
        second = comparison.compare_document(fixture_name, document)

        self.assertEqual(document, original)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
