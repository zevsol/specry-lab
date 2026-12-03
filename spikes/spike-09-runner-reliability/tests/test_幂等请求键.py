import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
idempotency_request_key = importlib.import_module("幂等请求键")


class IdempotencyRequestKeyTests(unittest.TestCase):
    def test_valid_replay_matches_fixture(self):
        fixture_path = SPIKE_DIR / "fixtures" / "幂等请求键-valid.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        actual = idempotency_request_key.process_requests(fixture["input"])

        self.assertEqual(fixture["expected"], actual)


if __name__ == "__main__":
    unittest.main()
