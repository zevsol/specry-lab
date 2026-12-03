import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from generate_topic_02_mutations import FIXTURE_PATH, SEED, render_fixture
from json_canonicalization import canonicalize


def _reject_duplicate_keys(pairs):
    document = {}
    for key, value in pairs:
        if key in document:
            raise ValueError(f"duplicate object key: {key}")
        document[key] = value
    return document


def _load_json(source):
    return json.loads(source, object_pairs_hook=_reject_duplicate_keys)


class Topic02MutationTests(unittest.TestCase):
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

    def test_every_variant_preserves_data_and_converges_to_canonical_json(self):
        expected_canonical = (
            '{"metadata":{"decomposed":"e\u0301","title":"雪😀"},'
            '"nodes":[{"id":"source","value":2},'
            '{"id":"sink","value":null}]}\n'
        )
        self.assertEqual(self.fixture["expected_canonical"], expected_canonical)

        for name, variant in self.variants.items():
            with self.subTest(variant=name):
                document = _load_json(variant["source"])
                self.assertEqual(document, self.fixture["expected_data"])
                self.assertEqual(
                    [node["id"] for node in document["nodes"]],
                    ["source", "sink"],
                )
                self.assertEqual(canonicalize(variant["source"]), expected_canonical)

    def test_indentation_and_object_order_vary_without_reordering_arrays(self):
        base = self.variants["base-indent-2"]["source"]
        indented = self.variants["indent-4"]["source"]
        seeded = self.variants["order-seeded"]["source"]
        reversed_order = self.variants["order-reversed"]["source"]

        self.assertIn('\n    "title":', base)
        self.assertIn('\n        "title":', indented)
        self.assertNotIn('\n        "title":', base)
        self.assertNotEqual(seeded, base)
        self.assertNotEqual(seeded, reversed_order)
        self.assertLess(base.index('"metadata"'), base.index('"nodes"'))
        self.assertLess(seeded.index('"nodes"'), seeded.index('"metadata"'))
        self.assertLess(
            reversed_order.index('"nodes"'), reversed_order.index('"metadata"')
        )
        for source in (seeded, reversed_order):
            self.assertLess(source.index('"id": "source"'), source.index('"id": "sink"'))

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
        self.assertIn("\\u96ea\\ud83d\\ude00", escaped)
        self.assertIn("e\\u0301", escaped)
        self.assertEqual(_load_json(escaped), _load_json(literal))
        self.assertEqual(
            [ord(char) for char in _load_json(escaped)["metadata"]["decomposed"]],
            [0x65, 0x301],
        )
        self.assertEqual(
            [ord(char) for char in _load_json(escaped)["metadata"]["title"]],
            [0x96EA, 0x1F600],
        )


if __name__ == "__main__":
    unittest.main()
