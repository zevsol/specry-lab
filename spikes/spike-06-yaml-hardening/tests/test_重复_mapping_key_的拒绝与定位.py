import importlib
import json
import sys
import unicodedata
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

    def test_duplicate_key_has_exact_code_location_and_message(self):
        source = "<synthetic>"
        yaml_text = "metadata:\n  owner: first\n  owner: second\n"

        first = load_document(yaml_text, source)
        second = load_document(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(1, len(first.diagnostics))

        diagnostic = first.diagnostics[0]
        self.assertEqual("duplicate-mapping-key", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("metadata.owner", diagnostic.path)
        self.assertEqual(3, diagnostic.line)
        self.assertEqual(3, diagnostic.column)
        self.assertEqual(
            "duplicate mapping key 'owner' at metadata.owner; "
            "first defined at <synthetic>:2:3",
            diagnostic.message,
        )
        self.assertEqual(
            "<synthetic>:3:3: metadata.owner: duplicate-mapping-key: "
            "duplicate mapping key 'owner' at metadata.owner; "
            "first defined at <synthetic>:2:3",
            str(diagnostic),
        )

        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )

    def test_multiple_diagnostics_have_exact_stable_source_order(self):
        source = "<synthetic>"
        yaml_text = (
            "zeta:\n"
            "  owner: first\n"
            "  owner: second\n"
            "alpha:\n"
            "  owner: third\n"
            "  owner: fourth\n"
        )

        first = load_document(yaml_text, source)
        second = load_document(yaml_text, source)

        self.assertIs(first.valid, False)
        self.assertIsNone(first.document)
        self.assertEqual(
            [
                (
                    "duplicate-mapping-key",
                    "zeta.owner",
                    3,
                    3,
                    "duplicate mapping key 'owner' at zeta.owner; "
                    "first defined at <synthetic>:2:3",
                ),
                (
                    "duplicate-mapping-key",
                    "alpha.owner",
                    6,
                    3,
                    "duplicate mapping key 'owner' at alpha.owner; "
                    "first defined at <synthetic>:5:3",
                ),
            ],
            [
                (item.code, item.path, item.line, item.column, item.message)
                for item in first.diagnostics
            ],
        )
        self.assertEqual(first.diagnostics, second.diagnostics)
        self.assertEqual(
            [str(item) for item in first.diagnostics],
            [str(item) for item in second.diagnostics],
        )

    def test_empty_values_do_not_hide_duplicate_key(self):
        control = load_document(
            "metadata:\n  owner:\n  reviewer:\n",
            "<synthetic-empty-values-control>",
        )

        self.assertIs(control.valid, True)
        self.assertEqual(
            {"metadata": {"owner": None, "reviewer": None}},
            control.document,
        )
        self.assertEqual([], control.diagnostics)

        source = "<synthetic-empty-values>"
        result = load_document("metadata:\n  owner:\n  owner:\n", source)

        self.assertIs(result.valid, False)
        self.assertIsNone(result.document)
        self.assertEqual(1, len(result.diagnostics))

        diagnostic = result.diagnostics[0]
        self.assertEqual("duplicate-mapping-key", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("metadata.owner", diagnostic.path)
        self.assertEqual(3, diagnostic.line)
        self.assertEqual(3, diagnostic.column)
        self.assertEqual(
            "duplicate mapping key 'owner' at metadata.owner; "
            "first defined at <synthetic-empty-values>:2:3",
            diagnostic.message,
        )

    def test_unicode_normalized_duplicate_key_is_rejected_and_located(self):
        source = "<synthetic-unicode>"
        first_key = "caf\u00e9"
        second_key = "cafe\u0301"
        self.assertNotEqual(first_key, second_key)
        self.assertEqual(first_key, unicodedata.normalize("NFC", second_key))

        yaml_text = (
            f"metadata:\n  {first_key}: first\n  {second_key}: second\n"
        )
        result = load_document(yaml_text, source)

        self.assertIs(result.valid, False)
        self.assertIsNone(result.document)
        self.assertEqual(1, len(result.diagnostics))

        diagnostic = result.diagnostics[0]
        self.assertEqual("duplicate-mapping-key", diagnostic.code)
        self.assertEqual(source, diagnostic.source)
        self.assertEqual("metadata.cafe\u0301", diagnostic.path)
        self.assertEqual(3, diagnostic.line)
        self.assertEqual(3, diagnostic.column)
        self.assertEqual(
            "duplicate mapping key 'cafe\u0301' at metadata.cafe\u0301; "
            "first defined at <synthetic-unicode>:2:3",
            diagnostic.message,
        )


if __name__ == "__main__":
    unittest.main()
