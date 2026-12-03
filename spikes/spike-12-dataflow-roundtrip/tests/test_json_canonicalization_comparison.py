import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_canonicalization_comparison import build_report, compare_source


def _reject_duplicate_keys(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(f"duplicate object key: {key}")
        document[key] = value
    return document


def _load_json(source):
    return json.loads(source, object_pairs_hook=_reject_duplicate_keys)


class JsonCanonicalizationComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-canonicalization-comparison.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.cases = {case["name"]: case for case in fixture["cases"]}

    def test_fixed_outputs_preserve_data_and_are_idempotent(self):
        for name, case in self.cases.items():
            observed = compare_source(case["source"])
            source_data = _load_json(case["source"])
            for strategy, expected in case["expected"].items():
                with self.subTest(case=name, strategy=strategy):
                    result = observed["strategies"][strategy]
                    self.assertEqual(result["output"], expected)
                    self.assertEqual(_load_json(result["output"]), source_data)
                    self.assertTrue(result["data_equal"])
                    self.assertTrue(result["idempotent"])

    def test_only_sorted_keys_converges_equivalent_formatting_variants(self):
        crlf = self.cases["flat-crlf-z-a"]
        escaped_lf = self.cases["flat-lf-escaped-a-z"]
        crlf_result = compare_source(crlf["source"])["strategies"]
        escaped_lf_result = compare_source(escaped_lf["source"])["strategies"]

        self.assertEqual(_load_json(crlf["source"]), _load_json(escaped_lf["source"]))
        self.assertNotEqual(
            crlf_result["preserve_order"]["output"],
            escaped_lf_result["preserve_order"]["output"],
        )
        self.assertEqual(
            crlf_result["sorted_keys"]["output"],
            escaped_lf_result["sorted_keys"]["output"],
        )
        for result in (crlf_result, escaped_lf_result):
            for strategy in result.values():
                self.assertNotIn("\r", strategy["output"])
                self.assertIn("雪", strategy["output"])
                self.assertNotIn("\\u96ea", strategy["output"])

    def test_nested_array_order_is_not_sorted(self):
        case = self.cases["nested-array"]
        result = compare_source(case["source"])["strategies"]

        for strategy in result.values():
            document = _load_json(strategy["output"])
            self.assertEqual(document["root"], [{"z": 1, "a": 2}, {"z": 3, "a": 4}])
            self.assertIs(document["last"], True)
        self.assertLess(
            result["sorted_keys"]["output"].index('{"a":2,"z":1}'),
            result["sorted_keys"]["output"].index('{"a":4,"z":3}'),
        )

    def test_null_and_empty_containers_are_preserved(self):
        null_case = self.cases["null-value"]
        empty_case = self.cases["empty-containers"]

        for case in (null_case, empty_case):
            for strategy in compare_source(case["source"])["strategies"].values():
                document = _load_json(strategy["output"])
                self.assertIn("empty", document)
                self.assertIsNone(document["empty"])
        for strategy in compare_source(empty_case["source"])["strategies"].values():
            document = _load_json(strategy["output"])
            self.assertEqual(document["items"], [])
            self.assertEqual(document["meta"], {})
            self.assertEqual(document["text"], "")

    def test_unicode_codepoints_are_preserved_without_ascii_escapes(self):
        case = self.cases["unicode-codepoints"]
        result = compare_source(case["source"])["strategies"]

        for strategy in result.values():
            document = _load_json(strategy["output"])
            self.assertEqual([ord(char) for char in document["a"]], [0x65, 0x301])
            self.assertEqual([ord(char) for char in document["z"]], [0x1F600])
            self.assertNotEqual(document["a"], "\u00e9")
            self.assertNotIn("\\u0301", strategy["output"])
            self.assertNotIn("\\ud83d", strategy["output"])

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
