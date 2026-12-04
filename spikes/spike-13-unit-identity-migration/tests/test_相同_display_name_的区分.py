import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 相同_display_name_的区分 import run_display_name_distinction


class DisplayNameDistinctionTest(unittest.TestCase):
    def test_valid_fixture_expected_behavior(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        self.assertEqual(
            fixture["expected"],
            run_display_name_distinction(fixture),
        )


if __name__ == "__main__":
    unittest.main()
