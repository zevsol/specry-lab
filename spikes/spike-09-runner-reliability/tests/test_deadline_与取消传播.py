import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
deadline_cancellation = importlib.import_module("deadline_与取消传播")


class DeadlineCancellationPropagationTests(unittest.TestCase):
    def test_pre_deadline_cancellation_propagates_and_commits_once(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "deadline-与取消传播-valid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = deadline_cancellation.process_cancellation(fixture["input"])

        self.assertEqual(fixture["expected"], actual)


if __name__ == "__main__":
    unittest.main()
