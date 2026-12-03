import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unicode_nfc_与_nfd_等价性 import (
    diagnose_unicode_nfc_path,
    normalize_unicode_nfc,
)

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unicode-nfc-与-nfd-等价性-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    PAIRS = json.load(fixture_file)["pairs"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unicode-nfc-与-nfd-等价性-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_PAIRS = json.load(fixture_file)["pairs"]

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
                for field in ("left", "right"):
                    self.assertEqual(
                        [],
                        diagnose_unicode_nfc_path(case[field], field),
                    )

    def test_invalid_pairs_have_precise_locatable_diagnostics(self):
        for case in INVALID_PAIRS:
            with self.subTest(case_id=case["id"]):
                field = case["invalid_field"]
                self.assertEqual(
                    [
                        {
                            "code": "nul_character",
                            "path": field,
                            "offset": 8,
                            "message": (
                                f"{field}[8]: "
                                f"{case['expected_rejection_reason']}"
                            ),
                        }
                    ],
                    diagnose_unicode_nfc_path(case[field], field),
                )

    def test_diagnostics_have_stable_location_order(self):
        path = "\0docs/cafe\u0301/\0guide\0.md"

        def expected_diagnostic(offset):
            detail = (
                f"path 在从零开始的偏移 {offset} 包含 NUL（U+0000），"
                "违反输入必须是非空、可按 UTF-8 编码且不含 NUL 的字符串这一候选约束。"
            )
            return {
                "code": "nul_character",
                "path": "path",
                "offset": offset,
                "message": f"path[{offset}]: {detail}",
            }

        expected = [expected_diagnostic(offset) for offset in (0, 12, 18)]
        first = diagnose_unicode_nfc_path(path)
        second = diagnose_unicode_nfc_path(path)

        self.assertEqual(expected, first)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
