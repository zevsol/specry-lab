import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 混合斜杠规范化 import (
    diagnose_mixed_separator_path,
    normalize_mixed_separators,
)

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "混合斜杠规范化-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "混合斜杠规范化-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_CASES = json.load(fixture_file)["cases"]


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
                self.assertEqual([], diagnose_mixed_separator_path(path))

    def test_invalid_cases_have_precise_locatable_diagnostics(self):
        for case in INVALID_CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    [
                        {
                            "code": "nul_character",
                            "path": case["invalid_field"],
                            "offset": 11,
                            "message": (
                                f"{case['invalid_field']}[11]: "
                                f"{case['expected_rejection_reason']}"
                            ),
                        }
                    ],
                    diagnose_mixed_separator_path(case["path"]),
                )

    def test_diagnostics_have_stable_location_order(self):
        path = "\0docs\\draft/\0guide\0.md"
        detail = (
            "path 包含 NUL（U+0000），违反 mixed-separator-lexical "
            "输入必须是非空且不含 NUL 的字符串的约束。"
        )
        expected = [
            {
                "code": "nul_character",
                "path": "path",
                "offset": offset,
                "message": f"path[{offset}]: {detail}",
            }
            for offset in (0, 12, 18)
        ]

        first = diagnose_mixed_separator_path(path)
        second = diagnose_mixed_separator_path(path)

        self.assertEqual(expected, first)
        self.assertEqual(first, second)

    def test_empty_path_is_rejected(self):
        expected_diagnostic = {
            "code": "empty_path",
            "path": "path",
            "offset": 0,
            "message": (
                "path[0]: path 为空，违反 mixed-separator-lexical "
                "输入必须是非空且不含 NUL 的字符串的约束。"
            ),
        }

        self.assertEqual(
            [expected_diagnostic],
            diagnose_mixed_separator_path(""),
        )
        with self.assertRaises(ValueError) as raised:
            normalize_mixed_separators("")
        self.assertEqual(
            "path 必须是非空 mixed-separator-lexical 字符串。",
            str(raised.exception),
        )

    def test_code_point_length_upper_boundary(self):
        at_limit = "docs\\draft/" + "界" * 4085
        above_limit = at_limit + "界"
        expected_normalized = "docs/draft/" + "界" * 4085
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
        actual = normalize_mixed_separators(at_limit)
        self.assertEqual(expected_normalized, actual)
        self.assertEqual(actual, normalize_mixed_separators(actual))
        self.assertEqual(len(at_limit), len(actual))
        self.assertEqual([], diagnose_mixed_separator_path(at_limit))
        self.assertEqual(4097, len(above_limit))
        self.assertEqual(
            [expected_diagnostic],
            diagnose_mixed_separator_path(above_limit),
        )
        with self.assertRaises(ValueError) as raised:
            normalize_mixed_separators(above_limit)
        self.assertEqual(
            "path 长度 4097 超过本 Spike 的 4096 个 Unicode code point 上限。",
            str(raised.exception),
        )

    def test_unicode_segments_are_preserved_without_unicode_normalization(self):
        path = "共享\\e\u0301/\U0001f4c1\\認証/\U0001f680"
        expected = "共享/e\u0301/\U0001f4c1/認証/\U0001f680"

        actual = normalize_mixed_separators(path)

        self.assertEqual(expected, actual)
        self.assertEqual("e\u0301", actual.split("/")[1])
        self.assertEqual(2, len(actual.split("/")[1]))
        self.assertEqual(len(path), len(actual))
        self.assertEqual(actual, normalize_mixed_separators(actual))
        self.assertEqual([], diagnose_mixed_separator_path(path))


if __name__ == "__main__":
    unittest.main()
