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


if __name__ == "__main__":
    unittest.main()
