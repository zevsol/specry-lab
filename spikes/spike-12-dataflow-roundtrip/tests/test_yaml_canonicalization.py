import json
import sys
import unittest
from pathlib import Path

import yaml

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from yaml_canonicalization import canonicalize


class YamlCanonicalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = SPIKE_DIR / "fixtures" / "yaml-canonicalization-valid.json"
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

        self.assertEqual(yaml.safe_load(source), expected_data)
        self.assertEqual(yaml.safe_load(equivalent_source), expected_data)
        self.assertEqual(yaml.safe_load(expected), expected_data)
        self.assertEqual(yaml.safe_load(actual), expected_data)
        self.assertEqual(yaml.safe_load(equivalent_actual), expected_data)

        self.assertEqual(canonicalize(actual), actual)
        self.assertEqual(canonicalize(expected), expected)
        self.assertEqual(canonicalize(canonicalize(source)), canonicalize(source))


if __name__ == "__main__":
    unittest.main()
