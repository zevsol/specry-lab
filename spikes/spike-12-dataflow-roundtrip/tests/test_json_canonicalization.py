import json
import sys
import unittest
from pathlib import Path

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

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


class JsonCanonicalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "json-canonicalization-valid.json"
        cls.fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

    def test_valid_fixture_contract(self):
        source = self.fixture["source"]
        equivalent_source = self.fixture["equivalent_source"]
        expected = self.fixture["expected"]
        expected_data = self.fixture["expected_data"]

        actual = canonicalize(source)
        equivalent_actual = canonicalize(equivalent_source)

        self.assertEqual(actual, expected)
        self.assertEqual(equivalent_actual, expected)
        self.assertNotIn("\r", actual)
        self.assertIn("雪", actual)
        self.assertNotIn("\\u96ea", actual)
        self.assertIn('"z":[2,1]', actual)

        self.assertEqual(_load_json(source), expected_data)
        self.assertEqual(_load_json(equivalent_source), expected_data)
        self.assertEqual(_load_json(expected), expected_data)
        self.assertEqual(_load_json(actual), expected_data)
        self.assertEqual(_load_json(equivalent_actual), expected_data)

        self.assertEqual(canonicalize(source), actual)
        self.assertEqual(canonicalize(actual), actual)
        self.assertEqual(canonicalize(expected), expected)
        self.assertEqual(canonicalize(canonicalize(source)), canonicalize(source))


if __name__ == "__main__":
    unittest.main()
