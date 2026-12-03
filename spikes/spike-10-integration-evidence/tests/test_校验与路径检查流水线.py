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


if __name__ == "__main__":
    unittest.main()
