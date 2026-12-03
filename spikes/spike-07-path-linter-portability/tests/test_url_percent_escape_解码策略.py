import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from url_percent_escape_解码策略 import (
    decode_url_percent_escapes,
    diagnose_url_percent_escape_path,
)

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "url-percent-escape-解码策略-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "url-percent-escape-解码策略-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_CASES = json.load(fixture_file)["cases"]


class UrlPercentEscapeDecodingTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                path = case["path"]
                expected = case["expected_decoded"]
                actual = decode_url_percent_escapes(path)

                self.assertEqual(expected, actual)
                self.assertEqual(actual, decode_url_percent_escapes(path))
                self.assertEqual([], diagnose_url_percent_escape_path(path))

    def test_invalid_cases_have_precise_locatable_diagnostics(self):
        detail = "percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。"
        for case in INVALID_CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    [
                        {
                            "code": "malformed_percent_encoding",
                            "path": case["invalid_field"],
                            "offset": 8,
                            "message": f"{case['invalid_field']}[8]: {detail}",
                        }
                    ],
                    diagnose_url_percent_escape_path(case["path"]),
                )

    def test_rejection_diagnostics_have_stable_codes_and_locations(self):
        cases = [
            (
                "docs/%FF.txt",
                "invalid_percent_utf8",
                5,
                "percent-decoded 字节不是有效 UTF-8。",
            ),
            (
                "docs%2Fguide.md",
                "encoded_separator",
                4,
                "percent-encoding 不得引入 '/' 或 '\\' 路径分隔符。",
            ),
            (
                "docs%5cguide.md",
                "encoded_separator",
                4,
                "percent-encoding 不得引入 '/' 或 '\\' 路径分隔符。",
            ),
        ]
        for path, code, offset, detail in cases:
            with self.subTest(code=code, path=path):
                self.assertEqual(
                    [
                        {
                            "code": code,
                            "path": "path",
                            "offset": offset,
                            "message": f"path[{offset}]: {detail}",
                        }
                    ],
                    diagnose_url_percent_escape_path(path),
                )

    def test_diagnostics_have_stable_location_order(self):
        path = "docs%2Fbad%2.txt%5c"
        separator_detail = "percent-encoding 不得引入 '/' 或 '\\' 路径分隔符。"
        malformed_detail = "percent-encoding 在 '%' 后必须恰好包含两个十六进制数字。"
        expected = [
            {
                "code": "encoded_separator",
                "path": "path",
                "offset": 4,
                "message": f"path[4]: {separator_detail}",
            },
            {
                "code": "malformed_percent_encoding",
                "path": "path",
                "offset": 10,
                "message": f"path[10]: {malformed_detail}",
            },
            {
                "code": "encoded_separator",
                "path": "path",
                "offset": 16,
                "message": f"path[16]: {separator_detail}",
            },
        ]

        first = diagnose_url_percent_escape_path(path)
        second = diagnose_url_percent_escape_path(path)

        self.assertEqual(expected, first)
        self.assertEqual(first, second)

    def test_empty_path_is_rejected(self):
        expected_diagnostic = {
            "code": "empty_path",
            "path": "path",
            "offset": 0,
            "message": (
                "path[0]: path 为空，违反 url-percent-escape-lexical "
                "输入必须是非空字符串的约束。"
            ),
        }

        self.assertEqual(
            [expected_diagnostic],
            diagnose_url_percent_escape_path(""),
        )
        with self.assertRaises(ValueError) as raised:
            decode_url_percent_escapes("")
        self.assertEqual(
            "path 必须是非空 url-percent-escape-lexical 字符串。",
            str(raised.exception),
        )

    def test_code_point_length_upper_boundary(self):
        at_limit = "docs/" + "%C3%A9" * 681 + "é" * 5
        above_limit = at_limit + "界"
        expected_decoded = "docs/" + "é" * 686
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
        actual = decode_url_percent_escapes(at_limit)
        self.assertEqual(expected_decoded, actual)
        self.assertEqual(691, len(actual))
        self.assertEqual([], diagnose_url_percent_escape_path(at_limit))
        self.assertEqual(4097, len(above_limit))
        self.assertEqual(
            [expected_diagnostic],
            diagnose_url_percent_escape_path(above_limit),
        )
        with self.assertRaises(ValueError) as raised:
            decode_url_percent_escapes(above_limit)
        self.assertEqual(
            "path 长度 4097 超过本 Spike 的 4096 个 Unicode code point 上限。",
            str(raised.exception),
        )

    def test_unicode_decoding_preserves_combining_sequences(self):
        path = "共享/e%CC%81/%F0%9F%93%81/認証/\U0001f680"
        expected = "共享/e\u0301/\U0001f4c1/認証/\U0001f680"

        actual = decode_url_percent_escapes(path)
        segments = actual.split("/")

        self.assertEqual(expected, actual)
        self.assertEqual("e\u0301", segments[1])
        self.assertEqual(2, len(segments[1]))
        self.assertNotEqual("é", segments[1])
        self.assertEqual("\U0001f4c1", segments[2])
        self.assertEqual(1, len(segments[2]))
        self.assertEqual([], diagnose_url_percent_escape_path(path))


if __name__ == "__main__":
    unittest.main()
