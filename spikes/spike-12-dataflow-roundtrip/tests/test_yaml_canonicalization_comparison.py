import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from yaml_canonicalization_comparison import build_report, compare_source


class YamlCanonicalizationComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-comparison.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.cases = {case["name"]: case for case in fixture["cases"]}

    def test_fixed_outputs_preserve_data_and_are_idempotent(self):
        for name, case in self.cases.items():
            observed = compare_source(case["source"])
            source_data = yaml.safe_load(case["source"])
            for strategy, expected in case["expected"].items():
                with self.subTest(case=name, strategy=strategy):
                    result = observed["strategies"][strategy]
                    self.assertEqual(result["output"], expected)
                    self.assertEqual(yaml.safe_load(result["output"]), source_data)
                    self.assertTrue(result["data_equal"])
                    self.assertTrue(result["idempotent"])

    def test_only_sorted_keys_converges_equivalent_order_variants(self):
        crlf = self.cases["flat-crlf-z-a"]
        lf = self.cases["flat-lf-a-z"]
        crlf_result = compare_source(crlf["source"])["strategies"]
        lf_result = compare_source(lf["source"])["strategies"]

        self.assertNotEqual(
            crlf_result["preserve_order"]["output"],
            lf_result["preserve_order"]["output"],
        )
        self.assertEqual(
            crlf_result["sorted_keys"]["output"],
            lf_result["sorted_keys"]["output"],
        )

    def test_nested_sequence_order_is_not_sorted(self):
        case = self.cases["nested-sequence"]
        result = compare_source(case["source"])["strategies"]

        for strategy in result.values():
            document = yaml.safe_load(strategy["output"])
            self.assertEqual(document["root"], [{"z": 1, "a": 2}, {"z": 3, "a": 4}])
        self.assertLess(
            result["sorted_keys"]["output"].index("- a: 2"),
            result["sorted_keys"]["output"].index("- a: 4"),
        )

    def test_both_strategies_drop_comment_and_normalize_empty_value(self):
        comment_case = self.cases["comment-and-scalar-styles"]
        comment_result = compare_source(comment_case["source"])["strategies"]
        empty_case = self.cases["empty-value"]
        empty_result = compare_source(empty_case["source"])["strategies"]

        for strategy in comment_result.values():
            self.assertNotIn("作者注释", strategy["output"])
            self.assertIn("a: 雪\n", strategy["output"])
            self.assertIn("z: '2'\n", strategy["output"])
        for strategy in empty_result.values():
            self.assertEqual(strategy["output"], "empty: null\n")

    def test_report_is_deterministic_and_covers_every_fixed_input(self):
        first = build_report()
        second = build_report()

        self.assertEqual(first, second)
        self.assertEqual(
            [case["name"] for case in first["cases"]],
            list(self.cases),
        )
        json.dumps(first, ensure_ascii=False, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
