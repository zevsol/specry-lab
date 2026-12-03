import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from yaml_canonicalization import canonicalize


class YamlCanonicalizationRoundTripTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-roundtrip.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        cls.source = cls.fixture["source"]
        cls.once = canonicalize(cls.source)
        cls.twice = canonicalize(cls.once)

    def test_exact_canonical_text_data_equivalence_and_idempotence(self):
        self.assertEqual(self.once, self.fixture["expected_canonical"])
        self.assertEqual(self.twice, self.once)
        self.assertEqual(yaml.safe_load(self.source), self.fixture["expected_data"])
        self.assertEqual(yaml.safe_load(self.once), self.fixture["expected_data"])
        self.assertEqual(yaml.safe_load(self.twice), self.fixture["expected_data"])
        self.assertNotIn("\r", self.once)

    def test_unknown_fields_and_multiline_values_survive_both_round_trips(self):
        expected_unknown = {"enabled": True, "limits": [1, 2]}

        for round_name, text in (
            ("source", self.source),
            ("first", self.once),
            ("second", self.twice),
        ):
            with self.subTest(round_trip=round_name):
                document = yaml.safe_load(text)
                metadata = document["metadata"]
                self.assertEqual(metadata["future_extension"], expected_unknown)
                self.assertEqual(metadata["literal"], "first line\nsecond line")
                self.assertEqual(metadata["folded"], "alpha beta")
                self.assertEqual(
                    [node["id"] for node in document["nodes"]],
                    ["source", "sink"],
                )

    def test_comments_and_original_multiline_styles_are_lost(self):
        for comment in self.fixture["comments"]:
            self.assertIn(f"# {comment}", self.source)
            self.assertNotIn(comment, self.once)
            self.assertNotIn(comment, self.twice)

        self.assertIn("  literal: |2-\r\n", self.source)
        self.assertIn("  folded: >-\r\n", self.source)
        self.assertNotIn("literal: |2-", self.once)
        self.assertNotIn("folded: >-", self.once)
        self.assertIn("  literal: 'first line\n\n    second line'\n", self.once)
        self.assertIn("  folded: alpha beta\n", self.once)


if __name__ == "__main__":
    unittest.main()
