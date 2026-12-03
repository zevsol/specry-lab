import importlib
import json
import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
load_document = importlib.import_module(
    "重复_mapping_key_的拒绝与定位"
).load_document


class DuplicateMappingKeyTests(unittest.TestCase):
    def test_valid_fixture_preserves_distinct_keys(self):
        fixture_path = (
            SPIKE_DIR
            / "fixtures"
            / "重复-mapping-key-的拒绝与定位-valid.json"
        )
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        result = load_document(fixture["yaml"], fixture["source"])

        self.assertEqual(fixture["expected"]["valid"], result.valid)
        self.assertEqual(fixture["expected"]["document"], result.document)
        self.assertEqual(fixture["expected"]["diagnostics"], result.diagnostics)

    def test_duplicate_key_is_rejected_at_second_key_deterministically(self):
        source = "<synthetic>"
        yaml_text = "metadata:\n  owner: first\n  owner: second\n"

        first = load_document(yaml_text, source)
        second = load_document(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
        self.assertNotEqual("duplicate-id", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("metadata.owner", diagnostic.path)
        self.assertEqual(3, diagnostic.line)
        self.assertEqual(3, diagnostic.column)
        self.assertIn("owner", diagnostic.message)
        self.assertIn("metadata.owner", diagnostic.message)
        self.assertIn("2:3", diagnostic.message)

        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )


if __name__ == "__main__":
    unittest.main()
