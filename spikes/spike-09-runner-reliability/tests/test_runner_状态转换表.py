import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
runner_state_transition = importlib.import_module("runner_状态转换表")


class RunnerStateTransitionTests(unittest.TestCase):
    def test_valid_success_transition_matches_fixture(self):
        fixture_path = SPIKE_DIR / "fixtures" / "runner-状态转换表-valid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = runner_state_transition.transition(fixture["input"])

        self.assertEqual(fixture["expected"], actual)


if __name__ == "__main__":
    unittest.main()
