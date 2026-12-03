import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from windows_drive_与根目录语义 import classify_windows_drive_path

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "windows-drive-与根目录语义-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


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


if __name__ == "__main__":
    unittest.main()
