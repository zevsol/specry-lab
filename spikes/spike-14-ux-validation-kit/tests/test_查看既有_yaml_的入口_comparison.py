import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_查看既有_yaml_的入口 import compare_document, compare_fixtures
from 查看既有_yaml_的入口 import Diagnostic


class ExistingYamlComparisonTests(unittest.TestCase):
    def load_fixture(self, fixture_name):
        fixture_path = SPIKE_DIR / "fixtures" / fixture_name
        with fixture_path.open(encoding="utf-8") as stream:
            return json.load(stream)

    def assert_inputs_unchanged(self, result):
        self.assertTrue(result["all_diagnostics"]["input_unchanged"])
        self.assertTrue(result["first_diagnostic"]["input_unchanged"])

    def test_valid_case_is_accepted_by_both_strategies(self):
        result = compare_document(
            self.load_fixture("查看既有-yaml-的入口-valid.json")
        )

        self.assertEqual((), result["all_diagnostics"]["diagnostics"])
        self.assertEqual((), result["first_diagnostic"]["diagnostics"])
        self.assert_inputs_unchanged(result)

    def test_single_defect_cases_have_the_same_diagnostic_in_both_strategies(self):
        cases = {
            "查看既有-yaml-的入口-invalid.json": Diagnostic(
                code="missing-reference",
                path="operations[0].input_ids[0]",
                message=(
                    "missing data node ID 'data.missing' referenced by "
                    "'op.submit-order'"
                ),
            ),
            "查看既有-yaml-的入口-boundary-empty-reference.json": Diagnostic(
                code="invalid-reference",
                path="operations[0].input_ids[0]",
                message="data node reference must be a non-empty string ID",
            ),
            "查看既有-yaml-的入口-boundary-slice-lines.json": Diagnostic(
                code="slice-too-large",
                path="slices[1].line_count",
                message=(
                    "slice has 51 lines; maximum is 50 for slice "
                    "'slice.mobile-checkout'"
                ),
            ),
        }
        for fixture_name, expected in cases.items():
            with self.subTest(fixture=fixture_name):
                result = compare_document(self.load_fixture(fixture_name))
                self.assertEqual(
                    (expected,), result["all_diagnostics"]["diagnostics"]
                )
                self.assertEqual(
                    (expected,), result["first_diagnostic"]["diagnostics"]
                )
                self.assert_inputs_unchanged(result)

    def test_multiple_defects_distinguish_the_two_strategies(self):
        document = self.load_fixture(
            "查看既有-yaml-的入口-comparison-multiple-errors.json"
        )
        original = copy.deepcopy(document)
        expected = (
            Diagnostic(
                code="missing-reference",
                path="operations[0].input_ids[0]",
                message=(
                    "missing data node ID 'data.missing' referenced by "
                    "'op.submit-order'"
                ),
            ),
            Diagnostic(
                code="slice-too-large",
                path="slices[1].line_count",
                message=(
                    "slice has 51 lines; maximum is 50 for slice "
                    "'slice.mobile-checkout'"
                ),
            ),
        )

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
