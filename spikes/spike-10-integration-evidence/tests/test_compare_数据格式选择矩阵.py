import copy
import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
comparison = importlib.import_module("compare_数据格式选择矩阵")


class MatrixStrategyComparisonTests(unittest.TestCase):
    def load_fixture(self, name):
        with (SPIKE_DIR / "fixtures" / name).open(encoding="utf-8") as fixture_file:
            return json.load(fixture_file)

    def test_cli_uses_fixed_fixture_group_and_is_deterministic(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "src" / "compare_数据格式选择矩阵.py"),
        ]

        first = subprocess.run(command, check=True, capture_output=True, text=True)
        second = subprocess.run(command, check=True, capture_output=True, text=True)
        payload = json.loads(first.stdout)

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(
            [row["fixture"] for row in payload["comparisons"]],
            [
                "spikes/spike-10-integration-evidence/fixtures/"
                "数据格式选择矩阵-valid.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "数据格式选择矩阵-invalid.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "数据格式选择矩阵-boundary-empty.json",
                "spikes/spike-10-integration-evidence/fixtures/"
                "数据格式选择矩阵-boundary-unicode.json",
            ],
        )

    def test_valid_empty_and_unicode_inputs_have_identical_strategy_results(self):
        expected_orders = {
            "数据格式选择矩阵-valid.json": ["json", "yaml"],
            "数据格式选择矩阵-boundary-empty.json": [],
            "数据格式选择矩阵-boundary-unicode.json": [
                "format.é",
                "format.é",
                "format.😀",
            ],
        }
        rows = {
            Path(row["fixture"]).name: row
            for row in comparison.compare_fixtures()["comparisons"]
        }

        for fixture_name, expected_order in expected_orders.items():
            with self.subTest(fixture=fixture_name):
                row = rows[fixture_name]
                rejected = row["reject_entire_matrix"]
                retained = row["retain_valid_entries"]
                self.assertEqual(retained, rejected)
                self.assertEqual(
                    [item["format_id"] for item in rejected["formats"]],
                    expected_order,
                )
                self.assertEqual(rejected["diagnostics"], [])

    def test_invalid_fixture_compares_rejection_with_retaining_valid_entry(self):
        fixture_name = "数据格式选择矩阵-invalid.json"
        document = self.load_fixture(fixture_name)

        result = comparison.compare_document(fixture_name, document)

        expected_diagnostic = {
            "code": "empty_required_field",
            "location": "formats[0].source_path",
            "message": (
                "formats[0].source_path: required field must not be empty."
            ),
        }
        self.assertEqual(result["input_format_ids"], ["yaml", "json"])
        self.assertEqual(result["reject_entire_matrix"]["formats"], [])
        self.assertEqual(
            result["retain_valid_entries"]["formats"],
            [document["formats"][1]],
        )
        self.assertEqual(
            result["reject_entire_matrix"]["diagnostics"],
            [expected_diagnostic],
        )
        self.assertEqual(
            result["retain_valid_entries"]["diagnostics"],
            [expected_diagnostic],
        )

    def test_retaining_entries_preserves_duplicate_diagnostic(self):
        fixture_name = "数据格式选择矩阵-valid.json"
        document = self.load_fixture(fixture_name)
        duplicate_id = document["formats"][0]["format_id"]
        document["formats"][1]["format_id"] = duplicate_id

        result = comparison.compare_document(fixture_name, document)

        expected_diagnostic = {
            "code": "duplicate_format_id",
            "location": "formats[1].format_id",
            "message": (
                "formats[1].format_id: duplicate format_id 'yaml'; "
                "first declared at formats[0].format_id."
            ),
        }
        self.assertEqual(result["reject_entire_matrix"]["formats"], [])
        self.assertEqual(
            result["reject_entire_matrix"]["diagnostics"],
            [expected_diagnostic],
        )
        self.assertEqual(
            result["retain_valid_entries"]["formats"],
            [document["formats"][0]],
        )
        self.assertEqual(
            result["retain_valid_entries"]["diagnostics"],
            [expected_diagnostic],
        )

    def test_comparison_does_not_mutate_shared_input(self):
        fixture_name = "数据格式选择矩阵-invalid.json"
        document = self.load_fixture(fixture_name)
        original = copy.deepcopy(document)

        first = comparison.compare_document(fixture_name, document)
        second = comparison.compare_document(fixture_name, document)

        self.assertEqual(document, original)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
