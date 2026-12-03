import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_nested_required_fields import compare_strategies


class NestedRequiredFieldStrategyComparisonTests(unittest.TestCase):
    def test_same_fixed_cases_are_used_without_input_mutation(self):
        rows = compare_strategies()

        self.assertEqual(
            [
                "fixtures/嵌套必填字段-valid.json",
                "fixtures/嵌套必填字段-invalid.json",
                "fixtures/嵌套必填字段-boundary-null.json",
                "fixtures/嵌套必填字段-boundary-empty.json",
                "fixtures/嵌套必填字段-boundary-unicode.json",
                "inline:missing-idea-id",
                "inline:missing-task-assertions",
                "inline:multiple-missing-fields",
            ],
            [row["case"] for row in rows],
        )
        for row in rows:
            self.assertEqual(
                {"case", "missing_field_path", "missing_parent_path"},
                set(row),
            )
            self.assertTrue(row["missing_field_path"]["unchanged"])
            self.assertTrue(row["missing_parent_path"]["unchanged"])

    def test_valid_and_value_boundary_cases_do_not_change(self):
        rows = {row["case"]: row for row in compare_strategies()}

        for case in (
            "fixtures/嵌套必填字段-valid.json",
            "fixtures/嵌套必填字段-boundary-unicode.json",
        ):
            with self.subTest(case=case):
                self.assertEqual([], rows[case]["missing_field_path"]["diagnostics"])
                self.assertEqual([], rows[case]["missing_parent_path"]["diagnostics"])

        expected_paths = {
            "fixtures/嵌套必填字段-boundary-null.json": (
                "/tasks/0/assertions/0/expected"
            ),
            "fixtures/嵌套必填字段-boundary-empty.json": (
                "/tasks/0/assertions/0/description"
            ),
        }
        for case, expected_path in expected_paths.items():
            with self.subTest(case=case):
                field_diagnostics = rows[case]["missing_field_path"]["diagnostics"]
                parent_diagnostics = rows[case]["missing_parent_path"]["diagnostics"]
                self.assertEqual(field_diagnostics, parent_diagnostics)
                self.assertEqual(1, len(field_diagnostics))
                self.assertEqual("invalid_text", field_diagnostics[0]["code"])
                self.assertEqual(expected_path, field_diagnostics[0]["path"])

    def test_missing_field_paths_are_projected_to_existing_parents(self):
        rows = {row["case"]: row for row in compare_strategies()}
        expected = {
            "fixtures/嵌套必填字段-invalid.json": (
                "missing_required_field",
                "/tasks/0/assertions/0/expected",
                "/tasks/0/assertions/0",
            ),
            "inline:missing-idea-id": (
                "missing_id",
                "/ideas/0/id",
                "/ideas/0",
            ),
            "inline:missing-task-assertions": (
                "missing_acceptance_assertions",
                "/tasks/0/assertions",
                "/tasks/0",
            ),
        }

        for case, (code, field_path, parent_path) in expected.items():
            with self.subTest(case=case):
                field_diagnostics = rows[case]["missing_field_path"]["diagnostics"]
                parent_diagnostics = rows[case]["missing_parent_path"]["diagnostics"]
                self.assertEqual(1, len(field_diagnostics))
                self.assertEqual(1, len(parent_diagnostics))
                self.assertEqual(code, field_diagnostics[0]["code"])
                self.assertEqual(field_path, field_diagnostics[0]["path"])
                self.assertEqual(parent_path, parent_diagnostics[0]["path"])
                self.assertEqual(
                    field_diagnostics[0]["message"],
                    parent_diagnostics[0]["message"],
                )

    def test_multiple_missing_fields_expose_parent_path_collision(self):
        row = compare_strategies()[-1]
        field_diagnostics = row["missing_field_path"]["diagnostics"]
        parent_diagnostics = row["missing_parent_path"]["diagnostics"]

        self.assertEqual(
            [
                "/architecture/0/kind",
                "/ideas/0/statement",
                "/tasks/0/assertions/0/description",
                "/tasks/0/assertions/0/expected",
            ],
            [diagnostic["path"] for diagnostic in field_diagnostics],
        )
        self.assertEqual(
            [
                "/architecture/0",
                "/ideas/0",
                "/tasks/0/assertions/0",
                "/tasks/0/assertions/0",
            ],
            [diagnostic["path"] for diagnostic in parent_diagnostics],
        )
        self.assertEqual(
            [diagnostic["message"] for diagnostic in field_diagnostics],
            [diagnostic["message"] for diagnostic in parent_diagnostics],
        )
        self.assertIn("description", parent_diagnostics[2]["message"])
        self.assertIn("expected", parent_diagnostics[3]["message"])

    def test_documented_cli_replays_identical_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_nested_required_fields.py"),
        ]

        first = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )
        second = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=10,
        )

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual("", first.stderr)
        self.assertEqual(8, len(first.stdout.splitlines()))
        self.assertEqual(
            compare_strategies(),
            [json.loads(line) for line in first.stdout.splitlines()],
        )


if __name__ == "__main__":
    unittest.main()
