import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unicode_nfc_与_nfd_等价性 import normalize_unicode_nfc

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unicode-nfc-与-nfd-等价性-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    PAIRS = json.load(fixture_file)["pairs"]

DISTINCT_ORIGINAL_CASES = {
    "latin-nfc-nfd-equivalent",
    "hangul-jamo-nfc-equivalent",
}


class UnicodeNfcEquivalenceTests(unittest.TestCase):
    def test_valid_pairs_match_contract(self):
        for case in PAIRS:
            with self.subTest(case_id=case["id"]):
                if case["id"] in DISTINCT_ORIGINAL_CASES:
                    self.assertNotEqual(case["left"], case["right"])

                expected = case["expected"]
                left_canonical = normalize_unicode_nfc(case["left"])
                right_canonical = normalize_unicode_nfc(case["right"])

                self.assertEqual(expected["left_canonical"], left_canonical)
                self.assertEqual(expected["right_canonical"], right_canonical)
                self.assertEqual(
                    expected["equivalent"], left_canonical == right_canonical
                )
                self.assertEqual(
                    left_canonical, normalize_unicode_nfc(case["left"])
                )
                self.assertEqual(
                    right_canonical, normalize_unicode_nfc(case["right"])
                )
                self.assertEqual(
                    left_canonical, normalize_unicode_nfc(left_canonical)
                )
                self.assertEqual(
                    right_canonical, normalize_unicode_nfc(right_canonical)
                )


if __name__ == "__main__":
    unittest.main()
