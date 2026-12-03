import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unit_id_全局唯一性 import validate_document


class UnitIdGlobalUniquenessTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "unit-id-全局唯一性-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_duplicate_diagnostic(self, document, path, duplicate_id):
        original = copy.deepcopy(document)

        diagnostics = validate_document(document)

        self.assertEqual(original, document)
        self.assertIsInstance(diagnostics, list)
        self.assertEqual(1, len(diagnostics))
        diagnostic = diagnostics[0]
        self.assertIsInstance(diagnostic, dict)
        self.assertIsInstance(diagnostic.get("code"), str)
        self.assertTrue(diagnostic["code"])
        self.assertEqual(path, diagnostic.get("path"))
        self.assertIsInstance(diagnostic.get("message"), str)
        self.assertIn(duplicate_id, diagnostic["message"])

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_duplicate_id_within_one_collection_is_diagnosed_at_later_record(self):
        document = copy.deepcopy(self.valid_document)
        document["tasks"].append(copy.deepcopy(document["tasks"][0]))

        self.assert_single_duplicate_diagnostic(
            document,
            "/tasks/1/id",
            "task.synthetic.unique",
        )

    def test_duplicate_id_across_collections_is_diagnosed_at_task_id(self):
        document = copy.deepcopy(self.valid_document)
        document["tasks"][0]["id"] = document["flows"][0]["id"]

        self.assert_single_duplicate_diagnostic(
            document,
            "/tasks/0/id",
            "flow.synthetic.unique",
        )


if __name__ == "__main__":
    unittest.main()
