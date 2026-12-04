import json
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from 相同_display_name_的区分 import (
    DisplayNameDistinctionError,
    run_display_name_distinction,
)


class DisplayNameDistinctionTest(unittest.TestCase):
    def test_valid_fixture_expected_behavior(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        self.assertEqual(
            fixture["expected"],
            run_display_name_distinction(fixture),
        )

    def test_invalid_fixture_has_precise_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-invalid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)

        with self.assertRaises(DisplayNameDistinctionError) as caught:
            run_display_name_distinction(fixture)

        message = (
            "duplicate derived identifier 'a7937b64b8ca' for unit id 'first'; "
            "first defined at units[0].id"
        )
        self.assertEqual(
            [(
                "DISPLAY_NAME_DUPLICATE_IDENTIFIER",
                "units[1].id",
                message,
            )],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )
        self.assertEqual(
            "DISPLAY_NAME_DUPLICATE_IDENTIFIER at units[1].id: " + message,
            str(caught.exception),
        )

    def test_duplicate_identifier_diagnostics_have_stable_location_order(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        for index in range(2, 11):
            unit = dict(fixture["units"][0])
            unit["id"] = f"unique-{index}"
            fixture["units"].append(unit)
        fixture["units"][2]["id"] = "second"
        fixture["units"][10]["id"] = "first"

        with self.assertRaises(DisplayNameDistinctionError) as caught:
            run_display_name_distinction(fixture)

        expected = [
            (
                "DISPLAY_NAME_DUPLICATE_IDENTIFIER",
                "units[10].id",
                "duplicate derived identifier 'a7937b64b8ca' for unit id "
                "'first'; first defined at units[0].id",
            ),
            (
                "DISPLAY_NAME_DUPLICATE_IDENTIFIER",
                "units[2].id",
                "duplicate derived identifier '16367aacb67a' for unit id "
                "'second'; first defined at units[1].id",
            ),
        ]
        self.assertEqual(
            expected,
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )
        self.assertEqual(
            [
                f"{code} at {location}: {message}"
                for code, location, message in expected
            ],
            str(caught.exception).splitlines(),
        )


if __name__ == "__main__":
    unittest.main()
