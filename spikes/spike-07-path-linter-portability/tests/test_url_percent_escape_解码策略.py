import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from url_percent_escape_解码策略 import decode_url_percent_escapes

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "url-percent-escape-解码策略-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


class UrlPercentEscapeDecodingTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                path = case["path"]
                expected = case["expected_decoded"]
                actual = decode_url_percent_escapes(path)

                self.assertEqual(expected, actual)
                self.assertEqual(actual, decode_url_percent_escapes(path))


if __name__ == "__main__":
    unittest.main()
