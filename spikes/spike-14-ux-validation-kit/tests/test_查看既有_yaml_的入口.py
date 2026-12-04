import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 查看既有_yaml_的入口 import load_project


class ExistingYamlEntryTests(unittest.TestCase):
    def test_valid_fixture_loads_deterministically_and_preserves_source(self):
        fixture_path = SPIKE_DIR / "fixtures" / "查看既有-yaml-的入口-valid.json"
        with fixture_path.open(encoding="utf-8") as stream:
            expected_document = json.load(stream)
        source_before = fixture_path.read_bytes()

        first = load_project(fixture_path)
        second = load_project(fixture_path)

        self.assertTrue(first.valid)
        self.assertEqual((), first.diagnostics)
        self.assertEqual(expected_document, first.document)
        self.assertEqual(
            ["slice.web-checkout", "slice.mobile-checkout"],
            [record["id"] for record in first.document["slices"]],
        )
        self.assertEqual(first, second)
        self.assertEqual(source_before, fixture_path.read_bytes())


if __name__ == "__main__":
    unittest.main()
