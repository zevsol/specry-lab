import json
import sys
import unittest
from dataclasses import asdict
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from yaml_multiformat_roundtrip import RoundTripError, compare_semantics, round_trip


class YamlMultiformatRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "yaml-multiformat-roundtrip.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.cases = {case["name"]: case for case in cls.fixture["cases"]}

    def assert_chain_documents(self, case, result):
        expected_json = json.dumps(
            case["expected_data"],
            ensure_ascii=False,
            allow_nan=False,
            indent=2,
            sort_keys=True,
        ) + "\n"
        self.assertEqual(result.json_text, expected_json)
        self.assertEqual(
            result.markdown_text,
            "# Dataflow document\n\n```json\n" + expected_json + "```\n",
        )
        self.assertEqual(result.document, case["expected_data"])
        self.assertEqual(yaml.safe_load(result.yaml_text), case["expected_data"])

    def test_scalar_container_and_markdown_fence_boundaries_are_preserved(self):
        case = self.cases["scalar-container-and-markdown-fence"]
        source_document = yaml.safe_load(case["source"])
        self.assertEqual(source_document, case["expected_data"])

        result = round_trip(case["source"])

        self.assert_chain_documents(case, result)
        self.assertEqual(result.differences, ())
        self.assertEqual(compare_semantics(source_document, result.document), ())
        self.assertIn("first line\\nsecond line\\n```json\\n{}", result.json_text)
        self.assertEqual(round_trip(case["source"]), result)

    def test_non_string_mapping_keys_are_classified_after_the_full_chain(self):
        case = self.cases["non-string-mapping-keys"]
        source_document = yaml.safe_load(case["source"])
        self.assertEqual(list(source_document), [1, "nested"])
        self.assertEqual(list(source_document["nested"]), [True, None, 7])

        result = round_trip(case["source"])

        self.assert_chain_documents(case, result)
        self.assertEqual(
            [asdict(difference) for difference in result.differences],
            case["expected_differences"],
        )
        self.assertEqual(
            {difference.code for difference in result.differences},
            {"mapping-key-type-changed"},
        )
        self.assertEqual(round_trip(case["source"]), result)

    def test_json_key_collision_is_rejected_instead_of_overwriting_data(self):
        case = self.cases["json-key-collision"]
        self.assertEqual(yaml.safe_load(case["source"]), {1: "numeric", "1": "string"})

        with self.assertRaises(RoundTripError) as caught:
            round_trip(case["source"])

        self.assertEqual(len(caught.exception.diagnostics), 1)
        diagnostic = caught.exception.diagnostics[0]
        expected = case["expected_rejection"]
        self.assertEqual(
            (diagnostic.code, diagnostic.path, diagnostic.message),
            (expected["code"], expected["path"], expected["message"]),
        )
        with self.assertRaises(RoundTripError) as repeated:
            round_trip(case["source"])
        self.assertEqual(repeated.exception.diagnostics, caught.exception.diagnostics)

    def test_structural_semantic_differences_have_stable_categories(self):
        before = {
            "drop": 1,
            "value": "before",
            "list": [1],
            "type": 1,
        }
        after = {
            "add": 2,
            "value": "after",
            "list": [1, 2],
            "type": "1",
        }

        differences = compare_semantics(before, after)

        self.assertEqual(
            [(item.code, item.path) for item in differences],
            [
                ("mapping-key-added", '$["add"]'),
                ("mapping-key-removed", '$["drop"]'),
                ("sequence-item-added", '$["list"][1]'),
                ("type-changed", '$["type"]'),
                ("value-changed", '$["value"]'),
            ],
        )
        self.assertTrue(all(item.message for item in differences))


if __name__ == "__main__":
    unittest.main()
