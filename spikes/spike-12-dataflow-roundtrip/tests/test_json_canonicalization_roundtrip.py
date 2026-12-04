import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from json_canonicalization import CanonicalizationError, Diagnostic, canonicalize


class JsonCanonicalizationRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-canonicalization-roundtrip.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.source = cls.fixture["source"]
        cls.once = canonicalize(cls.source)
        cls.twice = canonicalize(cls.once)

    def test_exact_canonical_text_data_equivalence_and_idempotence(self):
        self.assertEqual(self.once, self.fixture["expected_canonical"])
        self.assertEqual(self.twice, self.once)
        self.assertEqual(json.loads(self.source), self.fixture["expected_data"])
        self.assertEqual(json.loads(self.once), self.fixture["expected_data"])
        self.assertEqual(json.loads(self.twice), self.fixture["expected_data"])

    def test_unknown_fields_comment_text_and_multiline_values_survive(self):
        expected_unknown = {"enabled": True, "limits": [1, 2]}

        for round_name, text in (
            ("source", self.source),
            ("first", self.once),
            ("second", self.twice),
        ):
            with self.subTest(round_trip=round_name):
                document = json.loads(text)
                metadata = document["metadata"]
                self.assertEqual(metadata["future_extension"], expected_unknown)
                self.assertEqual(metadata["literal"], "first line\nsecond line")
                self.assertEqual(metadata["folded"], "alpha\nbeta")
                self.assertEqual(
                    metadata["comment_like"],
                    "// retained text\n/* retained text */",
                )
                self.assertEqual(metadata["title"], "雪😀")
                self.assertEqual(metadata["decomposed"], "e\u0301")
                self.assertEqual(
                    [node["id"] for node in document["nodes"]],
                    ["source", "sink"],
                )

    def test_original_format_and_multiline_escape_spelling_are_lost(self):
        self.assertIn("\r\n", self.source)
        self.assertLess(self.source.index('"nodes"'), self.source.index('"metadata"'))
        self.assertIn('"title": "\\u96ea\\ud83d\\ude00"', self.source)
        self.assertIn('"folded": "alpha\\u000abeta"', self.source)

        for text in (self.once, self.twice):
            self.assertNotIn("\r", text)
            self.assertNotIn(": ", text)
            self.assertLess(text.index('"metadata"'), text.index('"nodes"'))
            self.assertIn('"title":"雪😀"', text)
            self.assertNotIn("\\u96ea", text)
            self.assertNotIn("\\ud83d\\ude00", text)
            self.assertNotIn("e\\u0301", text)
            self.assertIn('"folded":"alpha\\nbeta"', text)
            self.assertNotIn('"folded":"alpha\\u000abeta"', text)

    def test_nonstandard_comment_prefixes_are_rejected_not_discarded(self):
        expected = self.fixture["comment_rejection"]
        expected_diagnostic = Diagnostic(
            code=expected["code"],
            path=expected["path"],
            message=expected["message"],
            line=expected["line"],
            column=expected["column"],
        )

        for prefix in self.fixture["comment_prefixes"]:
            with self.subTest(comment=prefix):
                with self.assertRaises(CanonicalizationError) as caught:
                    canonicalize(prefix + self.source)
                self.assertEqual(caught.exception.diagnostics, (expected_diagnostic,))
                self.assertEqual(str(caught.exception), expected["formatted"])

    def test_literal_newline_inside_json_string_is_rejected(self):
        source = self.fixture["literal_newline_source"]
        expected = self.fixture["literal_newline_rejection"]
        self.assertIn("first line\nsecond line", source)
        self.assertNotIn("first line\\nsecond line", source)

        with self.assertRaises(CanonicalizationError) as caught:
            canonicalize(source)

        self.assertEqual(
            caught.exception.diagnostics,
            (
                Diagnostic(
                    code=expected["code"],
                    path=expected["path"],
                    message=expected["message"],
                    line=expected["line"],
                    column=expected["column"],
                ),
            ),
        )
        self.assertEqual(str(caught.exception), expected["formatted"])


if __name__ == "__main__":
    unittest.main()
