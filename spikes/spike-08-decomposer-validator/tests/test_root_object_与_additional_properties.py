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

        self.assertEqual(original, document)
        self.assertIsInstance(diagnostics, list)
        self.assertEqual(1, len(diagnostics))
        diagnostic = diagnostics[0]
        self.assertIsInstance(diagnostic, dict)
        self.assertIsInstance(diagnostic.get("code"), str)
        self.assertTrue(diagnostic["code"])
        self.assertEqual("/unexpected", diagnostic.get("path"))
        self.assertIsInstance(diagnostic.get("message"), str)
        self.assertIn("unexpected", diagnostic["message"])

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
