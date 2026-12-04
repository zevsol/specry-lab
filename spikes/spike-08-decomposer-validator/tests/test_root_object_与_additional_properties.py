import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from root_object_与_additional_properties import validate_document


class RootObjectAndAdditionalPropertiesTests(unittest.TestCase):
    def setUp(self):
        fixture_path = (
            SPIKE_DIR
            / "fixtures"
            / "root-object-与-additional-properties-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_unknown_root_property_is_rejected_at_its_json_pointer(self):
        document = copy.deepcopy(self.valid_document)
        document["unexpected"] = True
        original = copy.deepcopy(document)

        diagnostics = validate_document(document)

        expected = [
            {
                "code": "unknown_root_property",
                "path": "/unexpected",
                "message": "根对象不允许额外属性 unexpected。",
            }
        ]

        self.assertEqual(expected, diagnostics)
        self.assertEqual(original, document)

    def test_unknown_root_properties_are_sorted_by_json_pointer(self):
        document = copy.deepcopy(self.valid_document)
        document["zeta"] = True
        document["alpha"] = True
        reverse_document = copy.deepcopy(self.valid_document)
        reverse_document["alpha"] = True
        reverse_document["zeta"] = True
        expected = [
            {
                "code": "unknown_root_property",
                "path": "/alpha",
                "message": "根对象不允许额外属性 alpha。",
            },
            {
                "code": "unknown_root_property",
                "path": "/zeta",
                "message": "根对象不允许额外属性 zeta。",
            },
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(expected, validate_document(reverse_document))

    def test_empty_additional_property_name_with_null_value_is_rejected(self):
        fixture_path = (
            SPIKE_DIR
            / "fixtures"
            / "root-object-与-additional-properties-boundary-empty.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "unknown_root_property",
                "path": "/",
                "message": "根对象不允许额外属性 。",
            }
        ]

        self.assertIn("", document)
        self.assertIsNone(document[""])
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_unicode_additional_property_name_is_preserved_and_escaped(self):
        fixture_path = (
            SPIKE_DIR
            / "fixtures"
            / "root-object-与-additional-properties-boundary-unicode.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            document = json.load(fixture_file)
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "unknown_root_property",
                "path": "/雪~1配置~0",
                "message": "根对象不允许额外属性 雪/配置~。",
            }
        ]

        self.assertIn("雪/配置~", document)
        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)

    def test_non_object_root_returns_invalid_document_diagnostic(self):
        document = []
        original = copy.deepcopy(document)
        expected = [
            {
                "code": "invalid_document",
                "path": "",
                "message": "拆解契约根值必须是对象。",
            }
        ]

        self.assertEqual(expected, validate_document(document))
        self.assertEqual(original, document)


if __name__ == "__main__":
    unittest.main()
