import sys
import unittest
from pathlib import Path


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR))

from loader import load_project


FIXTURES = SPIKE_DIR / "fixtures"
VALID_FIXTURE = FIXTURES / "shared-operation.yaml"
DUPLICATE_ID_FIXTURE = FIXTURES / "duplicate-id.yaml"
MISSING_ID_FIXTURE = FIXTURES / "missing-id.yaml"
DANGLING_REFERENCE_FIXTURE = FIXTURES / "dangling-reference.yaml"


class LoadProjectTests(unittest.TestCase):
    def test_valid_fixture_loads_deterministically(self):
        first = load_project(VALID_FIXTURE)
        second = load_project(VALID_FIXTURE)

        self.assertTrue(first.valid)
        self.assertEqual(first.diagnostics, ())
        self.assertEqual(first, second)
        self.assertEqual(
            [record["id"] for record in first.document["slices"]],
            ["slice.web-checkout", "slice.mobile-checkout"],
        )

    def test_duplicate_id_reports_second_definition_and_first_location(self):
        result = load_project(DUPLICATE_ID_FIXTURE)

        self.assertFalse(result.valid)
        self.assertEqual(len(result.diagnostics), 1)
        diagnostic = result.diagnostics[0]
        self.assertEqual(diagnostic.code, "duplicate-id")
        self.assertEqual(diagnostic.path, "operations[1].id")
        self.assertEqual(diagnostic.source, str(DUPLICATE_ID_FIXTURE))
        self.assertEqual((diagnostic.line, diagnostic.column), (7, 9))
        self.assertIn("op.duplicate", diagnostic.message)
        self.assertIn("operations[0].id", diagnostic.message)
        self.assertIn("operations[1].id: duplicate-id", str(diagnostic))

    def test_missing_record_id_reports_record_location(self):
        result = load_project(MISSING_ID_FIXTURE)

        self.assertFalse(result.valid)
        self.assertEqual(len(result.diagnostics), 1)
        diagnostic = result.diagnostics[0]
        self.assertEqual(diagnostic.code, "missing-id")
        self.assertEqual(diagnostic.path, "data_nodes[0].id")
        self.assertEqual((diagnostic.line, diagnostic.column), (4, 5))
        self.assertIn("data_nodes[0]", diagnostic.message)

    def test_dangling_reference_reports_missing_id_and_reference_location(self):
        result = load_project(DANGLING_REFERENCE_FIXTURE)

        self.assertFalse(result.valid)
        self.assertEqual(len(result.diagnostics), 1)
        diagnostic = result.diagnostics[0]
        self.assertEqual(diagnostic.code, "missing-reference")
        self.assertEqual(diagnostic.path, "slices[0].operation_ids[0]")
        self.assertEqual(diagnostic.source, str(DANGLING_REFERENCE_FIXTURE))
        self.assertEqual((diagnostic.line, diagnostic.column), (20, 9))
        self.assertIn("op.missing-operation", diagnostic.message)
        self.assertIn("slice.invalid-checkout", diagnostic.message)

    def test_invalid_fixture_diagnostics_are_deterministic(self):
        for fixture in (
            DUPLICATE_ID_FIXTURE,
            MISSING_ID_FIXTURE,
            DANGLING_REFERENCE_FIXTURE,
        ):
            with self.subTest(fixture=fixture.name):
                first = load_project(fixture).diagnostics
                second = load_project(fixture).diagnostics
                self.assertEqual(first, second)
                self.assertEqual(
                    [str(diagnostic) for diagnostic in first],
                    [str(diagnostic) for diagnostic in second],
                )


if __name__ == "__main__":
    unittest.main()
