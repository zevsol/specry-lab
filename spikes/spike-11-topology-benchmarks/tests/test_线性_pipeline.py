import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import run_pipeline


class LinearPipelineTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "线性-pipeline-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        actual = run_pipeline(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_pipeline(fixture["raw"], fixture["stages"]))


if __name__ == "__main__":
    unittest.main()
