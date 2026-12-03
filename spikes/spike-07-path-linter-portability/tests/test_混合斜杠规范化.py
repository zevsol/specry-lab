import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 混合斜杠规范化 import normalize_mixed_separators

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "混合斜杠规范化-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


class MixedSeparatorNormalizationTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                path = case["path"]
                expected = case["expected_normalized"]
                actual = normalize_mixed_separators(path)

                self.assertEqual(expected, actual)
                self.assertEqual(actual, normalize_mixed_separators(path))
                self.assertEqual(actual, normalize_mixed_separators(actual))
                self.assertEqual(len(path), len(actual))


if __name__ == "__main__":
    unittest.main()
