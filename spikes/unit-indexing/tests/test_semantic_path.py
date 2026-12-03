import sys
import unittest
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import semantic_path  # noqa: E402


def make_unit(unit_id, scope, display_name):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=display_name,
        scope=scope,
        aliases=(),
        related_ids=(),
    )


class SemanticPathTests(unittest.TestCase):
    def test_identifier_and_its_basis_are_exposed(self):
        unit = make_unit("search", "catalog/search", "Search")

        assignment = semantic_path.assign_semantic_paths((unit,))[0]

        self.assertEqual(assignment.identifier, "catalog/search/Search")
        self.assertEqual(assignment.scope_path, "catalog/search")
        self.assertEqual(assignment.name_fragment, "Search")
        self.assertEqual(assignment.unit, unit)

    def test_separator_is_replaceable_and_raw_unicode_is_preserved(self):
        unit = make_unit("chinese-search", "个人/收件箱", "搜索")

        assignment = semantic_path.assign_semantic_paths((unit,), separator="::")[0]

        self.assertEqual(assignment.identifier, "个人/收件箱::搜索")
        self.assertEqual(assignment.scope_path, "个人/收件箱")
        self.assertEqual(assignment.name_fragment, "搜索")

    def test_assignments_follow_input_order_without_hiding_collisions(self):
        units = (
            make_unit("first", "inbox", "Search"),
            make_unit("second", "inbox", "Search"),
        )

        assignments = semantic_path.assign_semantic_paths(units)

        self.assertEqual(
            [assignment.identifier for assignment in assignments],
            ["inbox/Search", "inbox/Search"],
        )
        self.assertEqual(
            [assignment.unit.id for assignment in assignments], ["first", "second"]
        )

    def test_empty_input_has_no_assignments(self):
        self.assertEqual(semantic_path.assign_semantic_paths(()), ())

    def test_empty_separator_is_rejected(self):
        unit = make_unit("only", "inbox", "Search")

        with self.assertRaises(ValueError):
            semantic_path.assign_semantic_paths((unit,), separator="")


if __name__ == "__main__":
    unittest.main()
