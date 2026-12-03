import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from windows_drive_与根目录语义 import (
    classify_windows_drive_path,
    diagnose_windows_drive_path,
)

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "windows-drive-与根目录语义-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "windows-drive-与根目录语义-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_CASES = json.load(fixture_file)["cases"]


class WindowsDriveSemanticsTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                expected = case["expected"]
                actual = classify_windows_drive_path(case["path"])

                self.assertEqual(expected, actual)
                self.assertEqual(
                    actual["drive"] + actual["root"],
                    actual["anchor"],
                )
                self.assertEqual(
                    case["path"],
                    actual["anchor"] + actual["remainder"],
                )
                self.assertEqual(
                    actual,
                    classify_windows_drive_path(case["path"]),
                )
                self.assertEqual([], diagnose_windows_drive_path(case["path"]))

    def test_invalid_cases_have_precise_locatable_diagnostics(self):
        for case in INVALID_CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    [
                        {
                            "code": "trailing_separator",
                            "path": case["invalid_field"],
                            "offset": 7,
                            "message": (
                                f"{case['invalid_field']}[7]: "
                                f"{case['expected_rejection_reason']}"
                            ),
                        }
                    ],
                    diagnose_windows_drive_path(case["path"]),
                )

    def test_diagnostics_have_stable_location_order(self):
        path = "C:\\repo\\\\docs\\"
        expected = [
            {
                "code": "empty_segment",
                "path": "path",
                "offset": 8,
                "message": (
                    "path[8]: path 的 remainder 包含由连续反斜杠产生的空段，"
                    "违反 remainder 要么为空，要么由非空普通段以单个反斜杠连接的约束。"
                ),
            },
            {
                "code": "trailing_separator",
                "path": "path",
                "offset": 13,
                "message": (
                    "path[13]: path 去掉 anchor 'C:\\' 后的 remainder 为 "
                    "'repo\\\\docs\\'，以反斜杠结尾并产生空尾段，"
                    "违反 remainder 要么为空，要么由非空普通段以单个反斜杠连接的约束。"
                ),
            },
        ]

        first = diagnose_windows_drive_path(path)
        second = diagnose_windows_drive_path(path)

        self.assertEqual(expected, first)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
