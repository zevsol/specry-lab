import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unc_网络路径识别 import diagnose_unc_path, recognize_unc_path

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unc-网络路径识别-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unc-网络路径识别-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_CASES = json.load(fixture_file)["cases"]


class UncNetworkPathRecognitionTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                expected = case["expected"]
                actual = recognize_unc_path(case["path"])

                self.assertEqual(expected, actual)
                if actual["remainder"]:
                    reconstructed = actual["anchor"] + "\\" + actual["remainder"]
                else:
                    reconstructed = actual["anchor"]
                self.assertEqual(case["path"], reconstructed)
                self.assertEqual(actual, recognize_unc_path(case["path"]))
                self.assertEqual([], diagnose_unc_path(case["path"]))

    def test_invalid_cases_have_precise_locatable_diagnostics(self):
        for case in INVALID_CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    [
                        {
                            "code": "empty_share",
                            "path": case["invalid_field"],
                            "offset": 9,
                            "message": (
                                f"{case['invalid_field']}[9]: "
                                f"{case['expected_rejection_reason']}"
                            ),
                        }
                    ],
                    diagnose_unc_path(case["path"]),
                )

    def test_diagnostics_have_stable_location_order(self):
        path = "\\\\server\\share\\docs\\\\guide\\"
        expected = [
            {
                "code": "empty_segment",
                "path": "path",
                "offset": 20,
                "message": (
                    "path[20]: path 的 remainder 包含由连续反斜杠产生的空段，"
                    "违反 remainder 要么为空，要么由非空普通段以单个反斜杠连接的约束。"
                ),
            },
            {
                "code": "trailing_separator",
                "path": "path",
                "offset": 26,
                "message": (
                    "path[26]: path 去掉 anchor '\\\\server\\share' 后的 remainder 为 "
                    "'docs\\\\guide\\'，以反斜杠结尾并产生空尾段，"
                    "违反 remainder 要么为空，要么由非空普通段以单个反斜杠连接的约束。"
                ),
            },
        ]

        first = diagnose_unc_path(path)
        second = diagnose_unc_path(path)

        self.assertEqual(expected, first)
        self.assertEqual(first, second)

    def test_empty_path_is_rejected(self):
        expected_diagnostic = {
            "code": "empty_path",
            "path": "path",
            "offset": 0,
            "message": (
                "path[0]: path 为空，违反 unc-lexical "
                "输入必须是非空路径的约束。"
            ),
        }

        self.assertEqual([expected_diagnostic], diagnose_unc_path(""))
        with self.assertRaises(ValueError) as raised:
            recognize_unc_path("")
        self.assertEqual(
            "path 必须是非空 unc-lexical 字符串。",
            str(raised.exception),
        )

    def test_code_point_length_upper_boundary(self):
        at_limit = "\\\\server\\share\\" + "界" * 4081
        above_limit = at_limit + "界"
        expected_recognition = {
            "server": "server",
            "share": "share",
            "anchor": "\\\\server\\share",
            "remainder": "界" * 4081,
            "kind": "unc-path",
            "is_absolute": True,
        }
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
        self.assertEqual(expected_recognition, recognize_unc_path(at_limit))
        self.assertEqual([], diagnose_unc_path(at_limit))
        self.assertEqual(4097, len(above_limit))
        self.assertEqual(
            [expected_diagnostic],
            diagnose_unc_path(above_limit),
        )
        with self.assertRaises(ValueError) as raised:
            recognize_unc_path(above_limit)
        self.assertEqual(
            "path 长度 4097 超过本 Spike 的 4096 个 Unicode code point 上限。",
            str(raised.exception),
        )

    def test_unicode_segments_are_preserved_without_unicode_normalization(self):
        path = "\\\\Server\\e\u0301\\\U0001f4c1\\認証\\\U0001f680"
        expected = {
            "server": "Server",
            "share": "e\u0301",
            "anchor": "\\\\Server\\e\u0301",
            "remainder": "\U0001f4c1\\認証\\\U0001f680",
            "kind": "unc-path",
            "is_absolute": True,
        }

        actual = recognize_unc_path(path)

        self.assertEqual(2, len(actual["share"]))
        self.assertEqual(expected, actual)
        self.assertEqual([], diagnose_unc_path(path))


if __name__ == "__main__":
    unittest.main()
