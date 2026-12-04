import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from generate_topic_01_mutations import FIXTURE_PATH, SEED, render_fixture
from yaml_canonicalization import canonicalize


class Topic01MutationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
        cls.variants = {
            variant["name"]: variant for variant in cls.fixture["variants"]
        }

    def test_checked_in_fixture_is_byte_for_byte_reproducible(self):
        first = render_fixture()
        second = render_fixture()

        self.assertEqual(first, second)
        self.assertEqual(FIXTURE_PATH.read_bytes(), first.encode("utf-8"))
        self.assertEqual(self.fixture["seed"], SEED)

    def test_every_variant_preserves_data_and_converges_to_canonical_yaml(self):
        expected_canonical = (
            "metadata:\n"
            "  decomposed: e\u0301\n"
            "  title: 雪😀\n"
            "nodes:\n"
            "- id: source\n"
            "  value: 2\n"
            "- id: sink\n"
            "  value: null\n"
        )
        self.assertEqual(self.fixture["expected_canonical"], expected_canonical)

        for name, variant in self.variants.items():
            with self.subTest(variant=name):
                document = yaml.safe_load(variant["source"])
                self.assertEqual(document, self.fixture["expected_data"])
                self.assertEqual(
                    [node["id"] for node in document["nodes"]],
                    ["source", "sink"],
                )
                self.assertEqual(canonicalize(variant["source"]), expected_canonical)

    def test_indentation_and_mapping_order_vary_without_reordering_sequences(self):
        base = self.variants["base-indent-2"]["source"]
        indented = self.variants["indent-4"]["source"]
        seeded = self.variants["order-seeded"]["source"]
        reversed_order = self.variants["order-reversed"]["source"]

        self.assertIn("\n  title:", base)
        self.assertIn("\n    title:", indented)
        self.assertNotIn("\n    title:", base)
        self.assertNotEqual(seeded, reversed_order)
        for source in (seeded, reversed_order):
            self.assertLess(source.index("id: source"), source.index("id: sink"))

    def test_crlf_variant_only_changes_line_endings(self):
        base = self.variants["base-indent-2"]["source"]
        crlf = self.variants["crlf"]["source"]

        self.assertTrue(crlf.endswith("\r\n"))
        self.assertNotIn("\n", crlf.replace("\r\n", ""))
        self.assertNotIn("\r", base)
        self.assertEqual(crlf.replace("\r\n", "\n"), base)

    def test_unicode_literal_and_escaped_variants_preserve_codepoints(self):
        literal = self.variants["base-indent-2"]["source"]
        escaped = self.variants["unicode-escaped"]["source"]

        self.assertIn("雪😀", literal)
        self.assertIn("e\u0301", literal)
        self.assertTrue(escaped.isascii())
        self.assertIn("\\u", escaped)
        self.assertIn("\\U", escaped)
        self.assertEqual(yaml.safe_load(escaped), yaml.safe_load(literal))
        self.assertEqual(
            yaml.safe_load(escaped)["metadata"]["decomposed"],
            "e\u0301",
        )


if __name__ == "__main__":
    unittest.main()
