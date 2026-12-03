import copy
import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 引用目标存在性 import validate_document


class ReferenceTargetExistenceTests(unittest.TestCase):
    def setUp(self):
        fixture_path = SPIKE_DIR / "fixtures" / "引用目标存在性-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            self.valid_document = json.load(fixture_file)

    def assert_single_dangling_reference(
        self, collection, field, missing_id, expected_path
    ):
        document = copy.deepcopy(self.valid_document)
        document[collection][0][field] = [missing_id]
        original = copy.deepcopy(document)

        diagnostics = validate_document(document)

        self.assertIsInstance(diagnostics, list)
        self.assertEqual(1, len(diagnostics))
        diagnostic = diagnostics[0]
        self.assertIsInstance(diagnostic, dict)
        self.assertIsInstance(diagnostic.get("code"), str)
        self.assertTrue(diagnostic["code"])
        self.assertEqual(expected_path, diagnostic.get("path"))
        self.assertIsInstance(diagnostic.get("message"), str)
        self.assertIn(missing_id, diagnostic["message"])
        self.assertEqual(original, document)

    def test_valid_document_returns_no_diagnostics_without_mutation(self):
        document = copy.deepcopy(self.valid_document)
        original = copy.deepcopy(document)

        self.assertEqual([], validate_document(document))
        self.assertEqual(original, document)

    def test_missing_idea_target_is_located_without_mutation(self):
        self.assert_single_dangling_reference(
            "architecture",
            "ideaRefs",
            "idea.synthetic.missing",
            "/architecture/0/ideaRefs/0",
        )

    def test_missing_architecture_target_is_located_without_mutation(self):
        self.assert_single_dangling_reference(
            "flows",
            "architectureRefs",
            "architecture.synthetic.missing",
            "/flows/0/architectureRefs/0",
        )

    def test_missing_flow_target_is_located_without_mutation(self):
        self.assert_single_dangling_reference(
            "tasks",
            "flowRefs",
            "flow.synthetic.missing",
            "/tasks/0/flowRefs/0",
        )


if __name__ == "__main__":
    unittest.main()
