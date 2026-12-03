import importlib
import json
from pathlib import Path
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
concurrent_start = importlib.import_module("并发启动的串行与并行语义")


class ConcurrentStartSemanticsTests(unittest.TestCase):
    def test_valid_serial_and_parallel_cases_match_fixture(self):
        fixture_path = (
            SPIKE_DIR / "fixtures" / "并发启动的串行与并行语义-valid.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))

        for case in fixture["cases"]:
            with self.subTest(mode=case["input"]["mode"]):
                actual = concurrent_start.run_batch(case["input"])
                self.assertEqual(case["expected"], actual)


if __name__ == "__main__":
    unittest.main()
