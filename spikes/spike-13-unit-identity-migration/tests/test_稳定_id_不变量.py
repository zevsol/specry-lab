import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 稳定_id_不变量 import StableIdInvariantError, run_stable_id_invariant


class StableIdInvariantTest(unittest.TestCase):
    def test_valid_fixture_expected_behavior(self):
        fixture_path = SPIKE_DIR / "fixtures" / "稳定-id-不变量-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        self.assertEqual(
            fixture["expected"],
            run_stable_id_invariant(fixture),
        )

    def test_invalid_fixture_has_precise_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "稳定-id-不变量-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        with self.assertRaises(StableIdInvariantError) as caught:
            run_stable_id_invariant(fixture)

        message = (
            "expected snapshots.after.id to equal snapshots.before.id "
            "('search'), got 'lookup'"
        )
        self.assertEqual(
            [("STABLE_ID_MISMATCH", "snapshots.after.id", message)],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )
        self.assertEqual(
            f"STABLE_ID_MISMATCH at snapshots.after.id: {message}",
            str(caught.exception),
        )

    def test_diagnostics_are_sorted_by_location_code_and_message(self):
        fixture_path = SPIKE_DIR / "fixtures" / "稳定-id-不变量-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["snapshots"]["before"]["id"] = ""
        fixture["snapshots"]["after"]["id"] = "lookup"

        with self.assertRaises(StableIdInvariantError) as caught:
            run_stable_id_invariant(fixture)

        self.assertEqual(
            [
                (
                    "STABLE_ID_MISMATCH",
                    "snapshots.after.id",
                    "expected snapshots.after.id to equal snapshots.before.id "
                    "(''), got 'lookup'",
                ),
                (
                    "STABLE_ID_EMPTY",
                    "snapshots.before.id",
                    "unit id must be a non-empty string",
                ),
            ],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )


if __name__ == "__main__":
    unittest.main()
