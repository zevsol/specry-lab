import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from fan_out_与_fan_in import run_fan_out_fan_in


class FanOutFanInTest(unittest.TestCase):
    def test_valid_fixture_contract_and_determinism(self):
        fixture_path = SPIKE_ROOT / "fixtures" / "fan-out-与-fan-in-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        graph = {"nodes": fixture["nodes"], "edges": fixture["edges"]}

        actual = run_fan_out_fan_in(graph)

        self.assertEqual(fixture["expected"], actual)
        self.assertEqual(actual, run_fan_out_fan_in(graph))


if __name__ == "__main__":
    unittest.main()
