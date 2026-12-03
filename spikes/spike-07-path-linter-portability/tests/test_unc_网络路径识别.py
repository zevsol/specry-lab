import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from unc_网络路径识别 import recognize_unc_path

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "unc-网络路径识别-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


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


if __name__ == "__main__":
    unittest.main()
