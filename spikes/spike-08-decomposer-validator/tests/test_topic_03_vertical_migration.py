import copy
from pathlib import Path
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from topic_03_cross_field import validate_document as validate_current_document
from topic_03_vertical_migration import (
    graph_snapshot,
    load_fixture,
    migrate,
    schema_diagnostics,
)


class Topic03VerticalMigrationTests(unittest.TestCase):
    def test_schema_graph_and_migration_preserve_critical_ids_and_edges(self):
        fixture = load_fixture()
        original = copy.deepcopy(fixture)

        self.assertEqual(
            [], schema_diagnostics(fixture, "before", fixture["before"])
        )
        self.assertEqual(
            [], schema_diagnostics(fixture, "after", fixture["expectedAfter"])
        )

        migrated = migrate(fixture["before"], fixture["migration"]["steps"])

        self.assertEqual(fixture["expectedAfter"], migrated)
        self.assertEqual([], schema_diagnostics(fixture, "after", migrated))
        self.assertEqual([], validate_current_document(migrated))

        before_graph = graph_snapshot(
            fixture["before"], fixture["graphChecks"], "before"
        )
        after_graph = graph_snapshot(migrated, fixture["graphChecks"], "after")

        self.assertEqual([], before_graph["diagnostics"])
        self.assertEqual([], after_graph["diagnostics"])
        self.assertEqual(fixture["expectedCriticalIds"], before_graph["criticalIds"])
        self.assertEqual(before_graph["criticalIds"], after_graph["criticalIds"])
        self.assertEqual(fixture["expectedEdges"], before_graph["edges"])
        self.assertEqual(before_graph["edges"], after_graph["edges"])
        self.assertEqual(5, len(after_graph["edges"]))
        flattened_ids = [
            unit_id
            for ids in before_graph["criticalIds"].values()
            for unit_id in ids
        ]
        self.assertEqual(5, len(flattened_ids))
        self.assertEqual(len(flattened_ids), len(set(flattened_ids)))
        self.assertEqual(original, fixture)

    def test_after_schema_rejects_a_missing_critical_id(self):
        fixture = load_fixture()
        invalid = copy.deepcopy(fixture["expectedAfter"])
        del invalid["flows"][0]["id"]

        diagnostics = schema_diagnostics(fixture, "after", invalid)

        self.assertEqual(
            [("required", "/flows/0")],
            [(item["keyword"], item["path"]) for item in diagnostics],
        )

    def test_after_validator_rejects_a_duplicate_critical_id(self):
        fixture = load_fixture()
        invalid = copy.deepcopy(fixture["expectedAfter"])
        invalid["tasks"][1]["id"] = invalid["flows"][0]["id"]

        diagnostics = validate_current_document(invalid)

        self.assertEqual(
            [
                {
                    "code": "duplicate_unit_id",
                    "path": "/tasks/1/id",
                    "message": (
                        "unit ID 'flow.synthetic.unique-migration' 重复，"
                        "首次定义位于 /flows/0/id。"
                    ),
                }
            ],
            diagnostics,
        )

    def test_before_graph_check_locates_a_dangling_reference(self):
        fixture = load_fixture()
        invalid = copy.deepcopy(fixture["before"])
        invalid["architecture"][0]["sourceIdeaIds"][0] = "idea.synthetic.missing"

        snapshot = graph_snapshot(invalid, fixture["graphChecks"], "before")

        self.assertEqual(
            [
                {
                    "code": "dangling_reference",
                    "path": "/architecture/0/sourceIdeaIds/0",
                    "message": (
                        "图检查 architecture-idea 的引用目标 "
                        "idea.synthetic.missing 不存在。"
                    ),
                }
            ],
            snapshot["diagnostics"],
        )


if __name__ == "__main__":
    unittest.main()
