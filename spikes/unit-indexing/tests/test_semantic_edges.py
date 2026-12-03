import sys
import unittest
from dataclasses import replace
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import hierarchical  # noqa: E402
import semantic_path  # noqa: E402


def make_unit(unit_id, scope="inbox", display_name=None, aliases=()):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=display_name or unit_id,
        scope=scope,
        aliases=aliases,
        related_ids=(),
    )


class SemanticPathEdgeTests(unittest.TestCase):
    def test_same_names_use_scope_but_same_scope_collisions_remain_visible(self):
        units = (
            make_unit("first", display_name="Search"),
            make_unit("second", display_name="Search"),
            make_unit("third", scope="archive", display_name="Search"),
        )

        assignments = semantic_path.assign_semantic_paths(units)
        collisions = semantic_path.find_semantic_path_collisions(assignments)
        numbered = hierarchical.assign_hierarchical_numbers(units)

        self.assertEqual(
            [assignment.identifier for assignment in assignments],
            ["inbox/Search", "inbox/Search", "archive/Search"],
        )
        self.assertEqual(
            collisions,
            (
                semantic_path.SemanticPathCollision(
                    normalized_identifier="inbox/search",
                    unit_ids=("first", "second"),
                    raw_identifiers=("inbox/Search", "inbox/Search"),
                ),
            ),
        )
        self.assertEqual(
            [assignment.identifier for assignment in numbered],
            ["inbox#001", "inbox#002", "archive#001"],
        )

    def test_unicode_and_casefold_normalization_do_not_merge_languages(self):
        units = (
            make_unit(
                "full-width",
                scope="Ｔｅａｍ/検索",
                display_name="Ｓｅａｒｃｈ",
                aliases=("Search", "搜索", "検索", "ｹﾝｻｸ"),
            ),
            make_unit("ascii", scope="team/検索", display_name="search"),
        )

        assignments = semantic_path.assign_semantic_paths(units)
        collisions = semantic_path.find_semantic_path_collisions(assignments)

        self.assertEqual(assignments[0].scope_path, "Ｔｅａｍ/検索")
        self.assertEqual(assignments[0].name_fragment, "Ｓｅａｒｃｈ")
        self.assertEqual(assignments[0].normalized_scope_path, "team/検索")
        self.assertEqual(assignments[0].normalized_name_fragment, "search")
        self.assertEqual(
            assignments[0].normalized_identifier, "team/検索/search"
        )
        self.assertEqual(assignments[1].normalized_identifier, "team/検索/search")
        self.assertEqual(
            collisions,
            (
                semantic_path.SemanticPathCollision(
                    normalized_identifier="team/検索/search",
                    unit_ids=("full-width", "ascii"),
                    raw_identifiers=("Ｔｅａｍ/検索/Ｓｅａｒｃｈ", "team/検索/search"),
                ),
            ),
        )
        normalized_aliases = tuple(
            semantic_path.normalize_semantic_value(alias)
            for alias in units[0].aliases
        )
        self.assertEqual(
            normalized_aliases, ("search", "搜索", "検索", "ケンサク")
        )
        self.assertEqual(len(set(normalized_aliases[:3])), 3)

    def test_rename_changes_only_that_semantic_path_and_orphans_old_reference(self):
        search = make_unit("search", display_name="Search")
        review = make_unit("review", display_name="Review")
        before_units = (search, review)
        after_units = (replace(search, display_name="Lookup"), review)
        before = semantic_path.assign_semantic_paths(before_units)
        after = semantic_path.assign_semantic_paths(after_units)
        before_numbered = hierarchical.assign_hierarchical_numbers(before_units)
        after_numbered = hierarchical.assign_hierarchical_numbers(after_units)

        impact = semantic_path.compare_semantic_assignments(before, after)
        numbered_impact = hierarchical.compare_hierarchical_assignments(
            before_numbered, after_numbered
        )

        self.assertEqual(
            [assignment.identifier for assignment in after],
            ["inbox/Lookup", "inbox/Review"],
        )
        self.assertEqual(
            impact,
            semantic_path.SemanticPathImpact(
                renames=(
                    semantic_path.SemanticPathRename(
                        unit_id="search",
                        previous_identifier="inbox/Search",
                        current_identifier="inbox/Lookup",
                    ),
                ),
                unresolved_references=("inbox/Search",),
            ),
        )
        self.assertEqual(
            [assignment.identifier for assignment in after_numbered],
            ["inbox#001", "inbox#002"],
        )
        self.assertEqual(numbered_impact.reassignments, ())
        self.assertEqual(numbered_impact.reference_collisions, ())


if __name__ == "__main__":
    unittest.main()
