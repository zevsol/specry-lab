import re
import sys
import unittest
from dataclasses import replace
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import opaque_alias  # noqa: E402


def make_unit(unit_id, scope="inbox", display_name="Search", aliases=()):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=display_name,
        scope=scope,
        aliases=aliases,
        related_ids=(),
    )


class OpaqueAliasTests(unittest.TestCase):
    def test_identifier_is_short_opaque_and_stable_across_display_changes(self):
        unit = make_unit("search", display_name="Search", aliases=("search",))
        renamed = replace(
            unit,
            scope="archive",
            display_name="検索",
            aliases=("lookup",),
        )

        original = opaque_alias.assign_opaque_ids((unit,))[0]
        after_rename = opaque_alias.assign_opaque_ids((renamed,))[0]

        self.assertEqual(original.identifier, after_rename.identifier)
        self.assertRegex(original.identifier, re.compile(r"^[0-9a-f]{12}$"))
        self.assertEqual(original.unit, unit)
        self.assertEqual(after_rename.unit, renamed)

    def test_identifiers_do_not_depend_on_input_order_and_length_is_replaceable(self):
        first = make_unit("first")
        second = make_unit("second")

        forward = opaque_alias.assign_opaque_ids((first, second), id_length=16)
        reverse = opaque_alias.assign_opaque_ids((second, first), id_length=16)

        self.assertEqual(
            {assignment.unit.id: assignment.identifier for assignment in forward},
            {assignment.unit.id: assignment.identifier for assignment in reverse},
        )
        self.assertTrue(all(len(item.identifier) == 16 for item in forward))
        self.assertNotEqual(forward[0].identifier, forward[1].identifier)

    def test_display_name_and_aliases_support_normalized_queries(self):
        unit = make_unit(
            "multilingual",
            display_name="Ｓｅａｒｃｈ",
            aliases=("搜索", "ＫＥＮＳＡＫＵ"),
        )
        assignment = opaque_alias.assign_opaque_ids((unit,))[0]
        index = opaque_alias.OpaqueAliasIndex((assignment,))

        self.assertEqual(index.query("search"), (assignment.identifier,))
        self.assertEqual(index.query("搜索"), (assignment.identifier,))
        self.assertEqual(index.query("kensaku"), (assignment.identifier,))
        self.assertEqual(index.query("検索"), ())
        self.assertEqual(
            index.aliases_for(assignment.identifier),
            ("Ｓｅａｒｃｈ", "搜索", "ＫＥＮＳＡＫＵ"),
        )

    def test_aliases_can_be_changed_without_changing_the_identifier(self):
        assignment = opaque_alias.assign_opaque_ids((make_unit("search"),))[0]
        index = opaque_alias.OpaqueAliasIndex((assignment,))

        index.remove_alias(assignment.identifier, "SEARCH")
        index.add_alias(assignment.identifier, "Lookup")

        self.assertEqual(index.query("Search"), ())
        self.assertEqual(index.query("ＬＯＯＫＵＰ"), (assignment.identifier,))
        self.assertEqual(index.aliases_for(assignment.identifier), ("Lookup",))
        self.assertEqual(assignment.identifier, opaque_alias.make_opaque_id("search"))

    def test_empty_input_has_an_empty_alias_index(self):
        self.assertEqual(opaque_alias.assign_opaque_ids(()), ())
        index = opaque_alias.OpaqueAliasIndex(())
        self.assertEqual(index.query("anything"), ())


if __name__ == "__main__":
    unittest.main()
