import sys
import unittest
from dataclasses import replace
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import hierarchical  # noqa: E402


def make_unit(unit_id, scope="inbox", display_name=None):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=display_name or unit_id,
        scope=scope,
        aliases=(),
        related_ids=(),
    )


class HierarchicalEdgeTests(unittest.TestCase):
    def test_insert_reuses_an_old_identifier_and_shifts_later_units(self):
        alpha = make_unit("alpha")
        beta = make_unit("beta")
        before = hierarchical.assign_hierarchical_numbers((alpha, beta))
        after = hierarchical.assign_hierarchical_numbers(
            (alpha, make_unit("inserted"), beta)
        )

        impact = hierarchical.compare_hierarchical_assignments(before, after)

        self.assertEqual(
            [assignment.identifier for assignment in after],
            ["inbox#001", "inbox#002", "inbox#003"],
        )
        self.assertEqual(
            impact.reassignments,
            (
                hierarchical.HierarchicalReassignment(
                    unit_id="beta",
                    previous_identifier="inbox#002",
                    current_identifier="inbox#003",
                ),
            ),
        )
        self.assertEqual(
            impact.reference_collisions,
            (
                hierarchical.HierarchicalReferenceCollision(
                    identifier="inbox#002",
                    previous_unit_id="beta",
                    current_unit_id="inserted",
                ),
            ),
        )

    def test_move_renumbers_moved_unit_and_source_scope_successors(self):
        alpha = make_unit("alpha")
        beta = make_unit("beta")
        gamma = make_unit("gamma")
        delta = make_unit("delta", scope="archive")
        before = hierarchical.assign_hierarchical_numbers((alpha, beta, gamma, delta))
        moved_beta = replace(beta, scope="archive")
        after = hierarchical.assign_hierarchical_numbers(
            (alpha, gamma, delta, moved_beta)
        )

        impact = hierarchical.compare_hierarchical_assignments(before, after)

        self.assertEqual(
            [assignment.identifier for assignment in after],
            ["inbox#001", "inbox#002", "archive#001", "archive#002"],
        )
        self.assertEqual(
            impact.reassignments,
            (
                hierarchical.HierarchicalReassignment(
                    unit_id="gamma",
                    previous_identifier="inbox#003",
                    current_identifier="inbox#002",
                ),
                hierarchical.HierarchicalReassignment(
                    unit_id="beta",
                    previous_identifier="inbox#002",
                    current_identifier="archive#002",
                ),
            ),
        )
        self.assertEqual(
            impact.reference_collisions,
            (
                hierarchical.HierarchicalReferenceCollision(
                    identifier="inbox#002",
                    previous_unit_id="beta",
                    current_unit_id="gamma",
                ),
            ),
        )

    def test_same_name_units_are_distinct_until_reordering_swaps_identifiers(self):
        first = make_unit("first", display_name="Search")
        second = make_unit("second", display_name="Search")
        before = hierarchical.assign_hierarchical_numbers((first, second))
        after = hierarchical.assign_hierarchical_numbers((second, first))

        unchanged = hierarchical.compare_hierarchical_assignments(before, before)
        impact = hierarchical.compare_hierarchical_assignments(before, after)

        self.assertEqual(
            [assignment.identifier for assignment in before],
            ["inbox#001", "inbox#002"],
        )
        self.assertEqual(unchanged.reassignments, ())
        self.assertEqual(unchanged.reference_collisions, ())
        self.assertEqual(
            impact.reassignments,
            (
                hierarchical.HierarchicalReassignment(
                    unit_id="second",
                    previous_identifier="inbox#002",
                    current_identifier="inbox#001",
                ),
                hierarchical.HierarchicalReassignment(
                    unit_id="first",
                    previous_identifier="inbox#001",
                    current_identifier="inbox#002",
                ),
            ),
        )
        self.assertEqual(
            impact.reference_collisions,
            (
                hierarchical.HierarchicalReferenceCollision(
                    identifier="inbox#001",
                    previous_unit_id="first",
                    current_unit_id="second",
                ),
                hierarchical.HierarchicalReferenceCollision(
                    identifier="inbox#002",
                    previous_unit_id="second",
                    current_unit_id="first",
                ),
            ),
        )


if __name__ == "__main__":
    unittest.main()
