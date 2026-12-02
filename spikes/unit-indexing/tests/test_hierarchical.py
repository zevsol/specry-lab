import sys
import unittest
from pathlib import Path

_UNIT_INDEXING = Path(__file__).resolve().parents[1]
if str(_UNIT_INDEXING) not in sys.path:
    sys.path.insert(0, str(_UNIT_INDEXING))

import fixture  # noqa: E402
import hierarchical  # noqa: E402


def make_unit(unit_id, scope):
    return fixture.MockUnit(
        id=unit_id,
        scenario="test",
        candidate_type="custom-type",
        display_name=unit_id,
        scope=scope,
        aliases=(),
        related_ids=(),
    )


class HierarchicalNumberingTests(unittest.TestCase):
    def test_sequence_increments_per_scope_in_input_order(self):
        units = (
            make_unit("first", "catalog/search"),
            make_unit("second", "workflow/approval"),
            make_unit("third", "catalog/search"),
        )

        assignments = hierarchical.assign_hierarchical_numbers(units)

        self.assertEqual(
            [assignment.identifier for assignment in assignments],
            [
                "catalog/search#001",
                "workflow/approval#001",
                "catalog/search#002",
            ],
        )
        self.assertEqual(
            [assignment.sequence for assignment in assignments], [1, 1, 2]
        )
        self.assertEqual(
            [assignment.scope_path for assignment in assignments],
            ["catalog/search", "workflow/approval", "catalog/search"],
        )
        self.assertEqual(
            [assignment.unit for assignment in assignments], list(units)
        )

    def test_separator_and_sequence_width_are_replaceable(self):
        units = (
            make_unit("first", "个人/收件箱"),
            make_unit("second", "个人/收件箱"),
        )

        assignments = hierarchical.assign_hierarchical_numbers(
            units, separator=":", sequence_width=2
        )

        self.assertEqual(
            [assignment.identifier for assignment in assignments],
            ["个人/收件箱:01", "个人/收件箱:02"],
        )

    def test_empty_input_has_no_assignments(self):
        self.assertEqual(hierarchical.assign_hierarchical_numbers(()), ())

    def test_invalid_format_parameters_are_rejected(self):
        units = (make_unit("only", "inbox"),)

        with self.assertRaises(ValueError):
            hierarchical.assign_hierarchical_numbers(units, separator="")
        with self.assertRaises(ValueError):
            hierarchical.assign_hierarchical_numbers(units, sequence_width=0)


if __name__ == "__main__":
    unittest.main()
