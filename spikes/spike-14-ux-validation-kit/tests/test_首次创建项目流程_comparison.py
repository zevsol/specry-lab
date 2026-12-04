import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_首次创建项目流程 import compare_document, compare_fixtures


class FirstProjectComparisonTests(unittest.TestCase):
    def load_fixture(self, fixture_name):
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as stream:
            return json.load(stream)

    def assert_inputs_unchanged(self, result):
        self.assertTrue(result["all_diagnostics"]["input_unchanged"])
        self.assertTrue(result["first_diagnostic"]["input_unchanged"])

    def test_valid_and_unicode_cases_are_accepted_by_both_strategies(self):
        for fixture_name in (
            "首次创建项目流程-valid.json",
            "首次创建项目流程-boundary-unicode.json",
        ):
            with self.subTest(fixture=fixture_name):
                result = compare_document(self.load_fixture(fixture_name))
                self.assertEqual([], result["all_diagnostics"]["diagnostics"])
                self.assertEqual([], result["first_diagnostic"]["diagnostics"])
                self.assert_inputs_unchanged(result)

    def test_single_defect_cases_have_the_same_diagnostic_in_both_strategies(self):
        cases = {
            "首次创建项目流程-invalid.json": [
                {
                    "code": "invalid_text",
                    "path": "/ideas/0/statement",
                    "message": "想法 'idea.synthetic.first-project' 的 'statement' 必须是非空字符串。",
                }
            ],
            "首次创建项目流程-boundary-empty-id.json": [
                {
                    "code": "invalid_id",
                    "path": "/ideas/0/id",
                    "message": "想法 /ideas/0 的 'id' 必须是非空字符串。",
                }
            ],
        }
        for fixture_name, expected in cases.items():
            with self.subTest(fixture=fixture_name):
                result = compare_document(self.load_fixture(fixture_name))
                self.assertEqual(expected, result["all_diagnostics"]["diagnostics"])
                self.assertEqual(expected, result["first_diagnostic"]["diagnostics"])
                self.assert_inputs_unchanged(result)

    def test_multiple_defects_distinguish_the_two_strategies(self):
        document = self.load_fixture("首次创建项目流程-comparison-multiple-errors.json")
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_id",
                "path": "/ideas/0/id",
                "message": "想法 /ideas/0 的 'id' 必须是非空字符串。",
            },
            {
                "code": "invalid_text",
                "path": "/ideas/0/statement",
                "message": "想法 /ideas/0 的 'statement' 必须是非空字符串。",
            },
        ]

        result = compare_document(document)

        self.assertEqual(expected, result["all_diagnostics"]["diagnostics"])
        self.assertEqual(expected[:1], result["first_diagnostic"]["diagnostics"])
        self.assertEqual(2, result["all_diagnostics"]["count"])
        self.assertEqual(1, result["first_diagnostic"]["count"])
        self.assertEqual(original, document)
        self.assert_inputs_unchanged(result)

    def test_fixture_replay_is_deterministic(self):
        self.assertEqual(compare_fixtures(), compare_fixtures())


if __name__ == "__main__":
    unittest.main()
