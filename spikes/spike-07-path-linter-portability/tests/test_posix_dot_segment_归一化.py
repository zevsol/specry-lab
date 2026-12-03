import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from posix_dot_segment_归一化 import normalize_posix_dot_segments

FIXTURE_PATH = SPIKE_DIR / "fixtures" / "posix-dot-segment-归一化-valid.json"
with FIXTURE_PATH.open(encoding="utf-8") as fixture_file:
    CASES = json.load(fixture_file)["cases"]


class PosixDotSegmentNormalizationTests(unittest.TestCase):
    def test_valid_cases_match_contract(self):
        for case in CASES:
            with self.subTest(case_id=case["id"]):
                self.assertEqual(
                    case["expected_normalized"],
                    normalize_posix_dot_segments(case["path"]),
                )

    def test_normalized_results_are_idempotent(self):
        for case in CASES:
            expected = case["expected_normalized"]
            with self.subTest(case_id=case["id"]):
                self.assertEqual(expected, normalize_posix_dot_segments(expected))


if __name__ == "__main__":
    unittest.main()
