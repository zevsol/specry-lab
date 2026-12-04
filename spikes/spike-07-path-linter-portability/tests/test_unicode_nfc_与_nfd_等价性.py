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

    def test_empty_path_is_rejected(self):
        expected_diagnostic = {
            "code": "empty_path",
            "path": "path",
            "offset": 0,
            "message": (
                "path[0]: path 为空，违反 unicode-nfc-lexical 输入必须是非空、"
                "可按 UTF-8 编码且不含 NUL 的字符串这一候选约束。"
            ),
        }

        self.assertEqual(
            [expected_diagnostic],
            diagnose_unicode_nfc_path(""),
        )
        with self.assertRaises(ValueError) as raised:
            normalize_unicode_nfc("")
        self.assertEqual(
            "path 必须是非空 unicode-nfc-lexical 字符串。",
            str(raised.exception),
        )

    def test_code_point_length_upper_boundary(self):
        at_limit = "docs/" + "e\u0301" * 2045 + "界"
        above_limit = at_limit + "\U0001f680"
        expected = "docs/" + "é" * 2045 + "界"
        expected_diagnostic = {
            "code": "path_too_long",
            "path": "path",
            "offset": 4096,
            "message": (
                "path[4096]: path 包含 4097 个 Unicode code point，"
                "超过本 Spike 的 4096 上限。"
            ),
        }

        self.assertEqual(4096, len(at_limit))
        actual = normalize_unicode_nfc(at_limit)
        self.assertEqual(expected, actual)
        self.assertEqual(2051, len(actual))
        self.assertEqual(actual, normalize_unicode_nfc(actual))
        self.assertEqual([], diagnose_unicode_nfc_path(at_limit))
        self.assertEqual(4097, len(above_limit))
        self.assertEqual(
            [expected_diagnostic],
            diagnose_unicode_nfc_path(above_limit),
        )
        with self.assertRaises(ValueError) as raised:
            normalize_unicode_nfc(above_limit)
        self.assertEqual(
            "path 长度 4097 超过本 Spike 的 4096 个 Unicode code point 上限。",
            str(raised.exception),
        )

    def test_unicode_nfc_nfd_equivalence_preserves_non_bmp_characters(self):
        nfc = "café/\U0001f4c1/認証/\U0001f680"
        nfd = "cafe\u0301/\U0001f4c1/認証/\U0001f680"

        nfc_canonical = normalize_unicode_nfc(nfc)
        nfd_canonical = normalize_unicode_nfc(nfd)

        self.assertNotEqual(nfc, nfd)
        self.assertEqual(nfc, nfc_canonical)
        self.assertEqual(nfc, nfd_canonical)
        self.assertEqual(nfc_canonical, nfd_canonical)
        self.assertEqual("cafe\u0301", nfd.split("/")[0])
        self.assertEqual(5, len(nfd.split("/")[0]))
        self.assertEqual("café", nfd_canonical.split("/")[0])
        self.assertEqual(4, len(nfd_canonical.split("/")[0]))
        self.assertEqual("\U0001f4c1", nfd_canonical.split("/")[1])
        self.assertEqual(1, len(nfd_canonical.split("/")[1]))
        self.assertEqual("\U0001f680", nfd_canonical.split("/")[3])
        self.assertEqual(1, len(nfd_canonical.split("/")[3]))
        self.assertEqual([], diagnose_unicode_nfc_path(nfc, "left"))
        self.assertEqual([], diagnose_unicode_nfc_path(nfd, "right"))


if __name__ == "__main__":
    unittest.main()
