import sys
import unittest
from dataclasses import replace
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import opaque_alias  # noqa: E402
import semantic_path  # noqa: E402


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


class OpaqueAliasEdgeTests(unittest.TestCase):
    def test_normalized_alias_collision_returns_all_stable_ids_and_raw_aliases(self):
        units = (
            make_unit("first", display_name="First", aliases=("Ｓｅａｒｃｈ",)),
            make_unit("second", display_name="Second", aliases=("search",)),
        )
        assignments = opaque_alias.assign_opaque_ids(units)
        index = opaque_alias.OpaqueAliasIndex(assignments)
        identifiers = tuple(assignment.identifier for assignment in assignments)

        self.assertNotEqual(identifiers[0], identifiers[1])
        self.assertEqual(index.query("SEARCH"), identifiers)
        self.assertEqual(
            index.find_collisions(),
            (
                opaque_alias.OpaqueAliasCollision(
                    normalized_alias="search",
                    unit_ids=("first", "second"),
                    identifiers=identifiers,
                    raw_aliases=("Ｓｅａｒｃｈ", "search"),
                ),
            ),
        )

        index.remove_alias(assignments[1].identifier, "SEARCH")

        self.assertEqual(index.query("search"), (identifiers[0],))
        self.assertEqual(index.find_collisions(), ())

    def test_retained_old_alias_resolves_stable_id_while_old_semantic_path_orphans(self):
        original = make_unit("search", display_name="Search")
        renamed = replace(original, display_name="Lookup", aliases=("Search",))
        original_opaque = opaque_alias.assign_opaque_ids((original,))[0]
        renamed_opaque = opaque_alias.assign_opaque_ids((renamed,))[0]
        index = opaque_alias.OpaqueAliasIndex((renamed_opaque,))
        original_semantic = semantic_path.assign_semantic_paths((original,))
        renamed_semantic = semantic_path.assign_semantic_paths((renamed,))

        impact = semantic_path.compare_semantic_assignments(
            original_semantic, renamed_semantic
        )

        self.assertEqual(renamed_opaque.identifier, original_opaque.identifier)
        self.assertEqual(index.query("Search"), (original_opaque.identifier,))
        self.assertEqual(index.query("Lookup"), (original_opaque.identifier,))
        self.assertEqual(index.find_collisions(), ())
        self.assertEqual(renamed_semantic[0].identifier, "inbox/Lookup")
        self.assertEqual(impact.unresolved_references, ("inbox/Search",))

    def test_removed_old_alias_stops_resolving_without_changing_stable_id(self):
        assignment = opaque_alias.assign_opaque_ids((make_unit("search"),))[0]
        index = opaque_alias.OpaqueAliasIndex((assignment,))

        index.remove_alias(assignment.identifier, "Search")
        index.add_alias(assignment.identifier, "Lookup")

        self.assertEqual(index.query("Search"), ())
        self.assertEqual(index.query("Lookup"), (assignment.identifier,))
        self.assertEqual(assignment.identifier, opaque_alias.make_opaque_id("search"))

    def test_unknown_identifier_is_rejected_by_all_identifier_based_operations(self):
        assignment = opaque_alias.assign_opaque_ids((make_unit("search"),))[0]
        index = opaque_alias.OpaqueAliasIndex((assignment,))
        unknown_identifier = opaque_alias.make_opaque_id("missing")
        operations = {
            "add_alias": lambda: index.add_alias(unknown_identifier, "Lookup"),
            "remove_alias": lambda: index.remove_alias(unknown_identifier, "Search"),
            "aliases_for": lambda: index.aliases_for(unknown_identifier),
        }

        for name, operation in operations.items():
            with self.subTest(operation=name):
                with self.assertRaises(KeyError) as raised:
                    operation()
                self.assertEqual(raised.exception.args, (unknown_identifier,))

        self.assertEqual(index.aliases_for(assignment.identifier), ("Search",))
        self.assertEqual(index.query("unknown"), ())


if __name__ == "__main__":
    unittest.main()
