import sys
import unittest
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402


class GeneratedFixtureTests(unittest.TestCase):
    def test_size_and_default_candidate_types_are_configurable(self):
        units = fixture.generate_units(12, seed=7)

        self.assertEqual(len(units), 12)
        self.assertEqual(
            {unit.candidate_type for unit in units},
            set(fixture.DEFAULT_CANDIDATE_TYPES),
        )

    def test_custom_candidate_types_and_scenario_are_preserved(self):
        units = fixture.generate_units(
            5,
            scenario="custom-scenario",
            candidate_types=("custom-alpha", "custom-beta"),
            seed=3,
        )

        self.assertEqual(
            [unit.candidate_type for unit in units],
            ["custom-alpha", "custom-beta"] * 2 + ["custom-alpha"],
        )
        self.assertTrue(all(unit.scenario == "custom-scenario" for unit in units))

    def test_same_arguments_generate_identical_objects(self):
        first = fixture.generate_units(
            20,
            scenario=fixture.SCENARIO_TEAM,
            candidate_types=(fixture.CANDIDATE_SKILL_ID, "custom-type"),
            seed=42,
        )
        second = fixture.generate_units(
            20,
            scenario=fixture.SCENARIO_TEAM,
            candidate_types=(fixture.CANDIDATE_SKILL_ID, "custom-type"),
            seed=42,
        )

        self.assertEqual(first, second)
        self.assertIsNot(first, second)

    def test_units_have_unique_ids_and_valid_mock_associations(self):
        units = fixture.generate_units(9, seed=11)
        unit_ids = {unit.id for unit in units}

        self.assertEqual(len(unit_ids), len(units))
        for unit in units:
            self.assertTrue(unit.display_name)
            self.assertTrue(unit.scope)
            self.assertTrue(unit.aliases)
            self.assertTrue(unit.related_ids)
            self.assertTrue(set(unit.related_ids).issubset(unit_ids))

    def test_zero_size_is_allowed(self):
        self.assertEqual(fixture.generate_units(0), ())

    def test_invalid_scale_and_candidate_types_are_rejected(self):
        with self.assertRaises(ValueError):
            fixture.generate_units(-1)
        with self.assertRaises(ValueError):
            fixture.generate_units(1, candidate_types=())
        with self.assertRaises(ValueError):
            fixture.generate_units(1, candidate_types=("valid", ""))


class BoundaryFixtureTests(unittest.TestCase):
    def test_same_name_across_scopes_is_explicit(self):
        units = [
            unit for unit in fixture.boundary_units() if unit.display_name == "Search"
        ]

        self.assertEqual(len(units), 2)
        self.assertEqual(len({unit.scope for unit in units}), 2)

    def test_same_name_and_scope_collision_is_explicit(self):
        units = [
            unit for unit in fixture.boundary_units() if unit.display_name == "検索"
        ]

        self.assertEqual(len(units), 2)
        self.assertEqual(len({unit.scope for unit in units}), 1)
        self.assertEqual(len({unit.id for unit in units}), 2)

    def test_cross_language_names_and_aliases_are_preserved(self):
        units = fixture.boundary_units()

        self.assertTrue({"Search", "搜索", "検索"}.issubset(
            {unit.display_name for unit in units}
        ))
        aliases = {alias for unit in units for alias in unit.aliases}
        self.assertIn("Search", aliases)
        self.assertIn("搜索", aliases)
        self.assertIn("検索", aliases)

    def test_boundary_fixture_covers_all_scenarios_and_valid_relations(self):
        units = fixture.boundary_units()
        unit_ids = {unit.id for unit in units}

        self.assertEqual({unit.scenario for unit in units}, set(fixture.SCENARIOS))
        for unit in units:
            self.assertTrue(set(unit.related_ids).issubset(unit_ids))

    def test_boundary_fixture_is_deterministic(self):
        self.assertEqual(fixture.boundary_units(), fixture.boundary_units())


if __name__ == "__main__":
    unittest.main()
