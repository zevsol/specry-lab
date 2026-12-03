import copy
import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
pipeline = importlib.import_module("校验与路径检查流水线")


class ValidationPathPipelineTests(unittest.TestCase):
    def test_valid_fixture_collects_both_diagnostic_groups_without_mutating_input(self):
        fixture_path = SPIKE_DIR / "fixtures" / "校验与路径检查流水线-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            request = json.load(fixture_file)

        original_request = copy.deepcopy(request)
        expected = {
            "request_diagnostics": [],
            "document_diagnostics": [
                {
                    "code": "invalid_id",
                    "path": "/ideas/0/id",
                    "message": "想法 /ideas/0 的 'id' 必须是非空字符串。",
                }
            ],
            "path_diagnostics": [
                {
                    "rule_id": "PL001",
                    "path": "alpha/four",
                    "explanation": (
                        "identifier 'SK-1' must fully match SK-[0-9]{2}"
                    ),
                    "outcome": "reject",
                },
                {
                    "rule_id": "PL003",
                    "path": "alpha/four",
                    "explanation": (
                        "path length 10 exceeds configured maximum 9 "
                        "Unicode code points"
                    ),
                    "outcome": "reject",
                },
            ],
        }

        actual = pipeline.run_pipeline(request)

        self.assertEqual(actual, expected)
        self.assertEqual(request, original_request)

    def test_invalid_fixture_returns_precise_locatable_request_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "校验与路径检查流水线-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            request = json.load(fixture_file)

        expected = {
            "request_diagnostics": [
                {
                    "code": "empty_required_field",
                    "location": "entries[0].path",
                    "message": (
                        "entries[0].path: required field must not be empty."
                    ),
                }
            ],
            "document_diagnostics": [],
            "path_diagnostics": [],
        }

        self.assertEqual(pipeline.run_pipeline(request), expected)

    def test_request_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_DIR / "fixtures" / "校验与路径检查流水线-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            request = json.load(fixture_file)

        request["entries"] = [
            {"path": "", "identifier": "SK-02"},
            {"path": "", "identifier": "SK-01"},
        ]
        expected = [
            {
                "code": "empty_required_field",
                "location": "entries[0].path",
                "message": "entries[0].path: required field must not be empty.",
            },
            {
                "code": "empty_required_field",
                "location": "entries[1].path",
                "message": "entries[1].path: required field must not be empty.",
            },
        ]

        first_result = pipeline.run_pipeline(request)
        second_result = pipeline.run_pipeline(request)

        self.assertEqual(first_result["request_diagnostics"], expected)
        self.assertEqual(first_result["document_diagnostics"], [])
        self.assertEqual(first_result["path_diagnostics"], [])
        self.assertEqual(second_result, first_result)


if __name__ == "__main__":
    unittest.main()
