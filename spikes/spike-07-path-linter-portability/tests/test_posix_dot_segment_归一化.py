import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from posix_dot_segment_归一化 import diagnose_posix_path, normalize_posix_dot_segments

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "posix-dot-segment-归一化-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]

INVALID_FIXTURE_PATH = SPIKE_DIR / "fixtures" / "posix-dot-segment-归一化-invalid.json"
with INVALID_FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    INVALID_CASES = json.load(fixture_file)["cases"]


class PosixDotSegmentNormalizationTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected_normalized"],
                    normalize_posix_dot_segments(case["path"]),
                )
                self.assertEqual([], diagnose_posix_path(case["path"]))

    def test_normalized_results_are_idempotent(self):
        for case in CASES:
            expected = case["expected_normalized"]
            with self.subTest(case_id=case["id"]):
                self.assertEqual(expected, normalize_posix_dot_segments(expected))

    def test_invalid_cases_have_precise_locatable_diagnostics(self):
        for case in INVALID_CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    [
                        {
                            "code": "absolute_path",
                            "path": case["invalid_field"],
                            "offset": 0,
                            "message": (
                                f"{case['invalid_field']}[0]: "
                                f"{case['expected_rejection_reason']}"
                            ),
                        }
                    ],
                    diagnose_posix_path(case["path"]),
                )

    def test_diagnostics_have_stable_location_order(self):
        expected = [
            {
                "code": "absolute_path",
                "path": "path",
                "offset": 0,
                "message": (
                    "path[0]: path 以 '/' 开头，违反 relative-posix 输入必须是"
                    "不以 '/' 开头的非空相对路径的约束。"
                ),
            },
            {
                "code": "backslash_not_allowed",
                "path": "path",
                "offset": 2,
                "message": (
                    "path[2]: path 包含反斜杠，违反 relative-posix 输入不得包含 "
                    "'\\' 的约束。"
                ),
            },
            {
                "code": "backslash_not_allowed",
                "path": "path",
                "offset": 4,
                "message": (
                    "path[4]: path 包含反斜杠，违反 relative-posix 输入不得包含 "
                    "'\\' 的约束。"
                ),
            },
        ]

        first = diagnose_posix_path(r"/a\b\c")
        second = diagnose_posix_path(r"/a\b\c")

        self.assertEqual(expected, first)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
