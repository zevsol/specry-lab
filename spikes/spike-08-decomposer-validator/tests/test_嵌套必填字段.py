import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 嵌套必填字段 import validate_document


class NestedRequiredFieldsTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "嵌套必填字段-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_missing_field_diagnostic(self, document, path, message_part):
        original = copy.deepcopy(document)

        diagnostics = validate_document(document)

        self.assertEqual(1, len(diagnostics), diagnostics)
        diagnostic = diagnostics[0]
        self.assertEqual({"code", "path", "message"}, set(diagnostic))
        self.assertIsInstance(diagnostic["code"], str)
        self.assertTrue(diagnostic["code"])
        self.assertEqual(path, diagnostic["path"])
        self.assertIsInstance(diagnostic["message"], str)
        self.assertIn(message_part, diagnostic["message"])
        self.assertEqual(original, document)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_missing_architecture_kind_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["architecture"][0]["kind"]

        self.assert_single_missing_field_diagnostic(
            document, "/architecture/0/kind", "kind"
        )

    def test_missing_nested_assertion_expected_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["tasks"][0]["assertions"][0]["expected"]

        self.assert_single_missing_field_diagnostic(
            document, "/tasks/0/assertions/0/expected", "expected"
        )

    def test_missing_task_assertions_is_located(self):
        document = copy.deepcopy(self.valid_document)
        del document["tasks"][0]["assertions"]

        self.assert_single_missing_field_diagnostic(
            document, "/tasks/0/assertions", "验收断言"
        )


if __name__ == "__main__":
    unittest.main()
