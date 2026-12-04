import json
import math
import sys
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest import mock

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_canonicalization import CanonicalizationError
from json_multiformat_roundtrip import round_trip
from yaml_multiformat_roundtrip import compare_semantics


class JsonMultiformatRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-multiformat-roundtrip.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.cases = {case["name"]: case for case in cls.fixture["cases"]}

    def assert_chain_documents(self, case):
        result = round_trip(case["source"])
        source_document = json.loads(case["source"])

        self.assertEqual(source_document, case["expected_data"])
        self.assertEqual(result.yaml_text, case["expected_yaml"])
        self.assertEqual(
            result.markdown_text,
            "# Dataflow document\n\n```yaml\n" + case["expected_yaml"] + "```\n",
        )
        self.assertEqual(yaml.safe_load(result.yaml_text), case["expected_data"])
        self.assertEqual(result.document, case["expected_data"])
        self.assertEqual(result.json_text, case["expected_json"])
        self.assertEqual(json.loads(result.json_text), case["expected_data"])
        self.assertEqual(result.differences, ())
        self.assertEqual(
            compare_semantics(source_document, result.document),
            result.differences,
        )
        self.assertEqual(round_trip(case["source"]), result)
        return result

    def test_scalar_containers_unicode_and_markdown_fence_survive_full_chain(self):
        case = self.cases["scalar-containers-unicode-and-markdown-fence"]

        result = self.assert_chain_documents(case)

        self.assertIn("    ```yaml", result.yaml_text)
        self.assertEqual(
            result.document["metadata"]["multiline"],
            "first line\nsecond line\n```yaml\n{}",
        )
        self.assertEqual(result.document["metadata"]["yaml_like"], "true")
        self.assertEqual(result.document["metadata"]["decomposed"], "e\u0301")

    def test_numeric_boundaries_preserve_types_values_and_negative_zero(self):
        case = self.cases["numeric-type-and-value-boundaries"]

        result = self.assert_chain_documents(case)

        self.assertIs(type(result.document["integer"]), int)
        for key in (
            "float",
            "exponent",
            "negative_zero",
            "small_float",
            "large_float",
        ):
            with self.subTest(key=key):
                self.assertIs(type(result.document[key]), float)
        self.assertEqual(result.document["large_integer"], 9007199254740993)
        self.assertEqual(result.document["small_float"], 5e-324)
        self.assertEqual(
            math.copysign(1, result.document["negative_zero"]),
            -1.0,
        )

    def test_escaped_equivalent_duplicate_key_is_rejected_not_overwritten(self):
        case = self.cases["escaped-equivalent-duplicate-key"]
        expected = case["expected_rejection"]
        self.assertEqual(json.loads(case["source"]), {"a": "second"})

        with self.assertRaises(CanonicalizationError) as caught:
            round_trip(case["source"])

        self.assertEqual(len(caught.exception.diagnostics), 1)
        diagnostic = caught.exception.diagnostics[0]
        self.assertEqual(
            (
                diagnostic.code,
                diagnostic.path,
                diagnostic.message,
                diagnostic.line,
                diagnostic.column,
            ),
            (
                expected["code"],
                expected["path"],
                expected["message"],
                expected["line"],
                expected["column"],
            ),
        )

    def test_non_finite_number_is_rejected_before_markdown_conversion(self):
        case = self.cases["non-finite-number"]
        expected = case["expected_rejection"]
        self.assertTrue(math.isinf(json.loads(case["source"])["value"]))

        with self.assertRaises(CanonicalizationError) as caught:
            round_trip(case["source"])

        self.assertEqual(len(caught.exception.diagnostics), 1)
        diagnostic = caught.exception.diagnostics[0]
        self.assertEqual(
            (
                diagnostic.code,
                diagnostic.path,
                diagnostic.message,
                diagnostic.line,
                diagnostic.column,
            ),
            (
                expected["code"],
                expected["path"],
                expected["message"],
                None,
                None,
            ),
        )

    def test_chain_classifies_injected_semantic_differences_without_hiding_them(self):
        probe = self.fixture["semantic_difference_probe"]
        source = json.dumps(probe["before"], ensure_ascii=False)

        with mock.patch(
            "json_multiformat_roundtrip.yaml.safe_load",
            return_value=probe["after"],
        ):
            result = round_trip(source)

        self.assertEqual(result.document, probe["after"])
        self.assertEqual(json.loads(result.json_text), probe["after"])
        self.assertEqual(
            [asdict(difference) for difference in result.differences],
            probe["expected_differences"],
        )
        self.assertEqual(
            result.differences,
            compare_semantics(probe["before"], probe["after"]),
        )


if __name__ == "__main__":
    unittest.main()
