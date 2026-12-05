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

    def test_empty_display_name_boundary_is_rejected_for_each_unit(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        for unit in fixture["units"]:
            unit["display_name"] = ""

        with self.assertRaises(DisplayNameDistinctionError) as caught:
            run_display_name_distinction(fixture)

        self.assertEqual(
            [
                (
                    "DISPLAY_NAME_EMPTY",
                    "units[0].display_name",
                    "display name must be a non-empty string",
                ),
                (
                    "DISPLAY_NAME_EMPTY",
                    "units[1].display_name",
                    "display name must be a non-empty string",
                ),
            ],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )

    def test_id_length_upper_boundary_64_preserves_both_distinct_units(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["id_length"] = 64

        result = run_display_name_distinction(fixture)

        first_identifier = "a7937b64b8caa58f03721bb6bacf5c78cb235febe0e70b1b84cd99541461a08e"
        second_identifier = "16367aacb67a4a017c8da8ab95682ccb390863780f7114dda0a0e0c55644c7c4"
        self.assertEqual(64, len(first_identifier))
        self.assertEqual(64, len(second_identifier))
        self.assertEqual(
            [
                {"unit_id": "first", "identifier": first_identifier},
                {"unit_id": "second", "identifier": second_identifier},
            ],
            result["assignments"],
        )
        self.assertEqual(
            [first_identifier, second_identifier],
            result["index"]["queries"]["Search"],
        )

    def test_id_length_above_upper_boundary_has_precise_diagnostic(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        fixture["id_length"] = 65

        with self.assertRaises(DisplayNameDistinctionError) as caught:
            run_display_name_distinction(fixture)

        self.assertEqual(
            [(
                "DISPLAY_NAME_ID_LENGTH_OUT_OF_RANGE",
                "id_length",
                "id_length must be between 1 and 64",
            )],
            [
                (diagnostic.code, diagnostic.location, diagnostic.message)
                for diagnostic in caught.exception.diagnostics
            ],
        )

    def test_unicode_display_name_boundary_preserves_raw_names_and_both_units(self):
        fixture_path = SPIKE_DIR / "fixtures" / "相同-display-name-的区分-valid.json"
        with fixture_path.open(encoding="utf-8") as fixture_file:
            fixture = json.load(fixture_file)
        display_name = "Ｓtraße"
        for unit in fixture["units"]:
            unit["display_name"] = display_name
        fixture["expected"]["index"]["queries"] = {
            display_name: [],
            "STRASSE": [],
        }

        result = run_display_name_distinction(fixture)

        identifiers = ["a7937b64b8ca", "16367aacb67a"]
        self.assertEqual(identifiers, result["index"]["queries"][display_name])
        self.assertEqual(identifiers, result["index"]["queries"]["STRASSE"])
        self.assertEqual(
            [{
                "normalized_alias": "strasse",
                "unit_ids": ["first", "second"],
                "identifiers": identifiers,
                "raw_aliases": [display_name, display_name],
            }],
            result["index"]["collisions"],
        )


if __name__ == "__main__":
    unittest.main()
