import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_unit_id_global_uniqueness import compare_strategies


class UnitIdNamespaceStrategyComparisonTests(unittest.TestCase):
    def test_same_fixed_cases_are_used_without_input_mutation(self):
        rows = compare_strategies()

        self.assertEqual(
            [
                "fixtures/unit-id-全局唯一性-valid.json",
                "fixtures/unit-id-全局唯一性-invalid.json",
                "fixtures/unit-id-全局唯一性-boundary-null.json",
                "fixtures/unit-id-全局唯一性-boundary-empty.json",
                "fixtures/unit-id-全局唯一性-boundary-unicode.json",
                "inline:duplicate-within-tasks",
                "inline:mixed-scope-duplicates",
            ],
            [row["case"] for row in rows],
        )
        for row in rows:
            self.assertEqual(
                {"case", "global_namespace", "collection_namespace"}, set(row)
            )
            self.assertTrue(row["global_namespace"]["unchanged"])
            self.assertTrue(row["collection_namespace"]["unchanged"])

    def test_unique_and_invalid_value_boundaries_do_not_differ(self):
        rows = {row["case"]: row for row in compare_strategies()}

        for case in (
            "fixtures/unit-id-全局唯一性-valid.json",
            "fixtures/unit-id-全局唯一性-boundary-null.json",
            "fixtures/unit-id-全局唯一性-boundary-empty.json",
        ):
            with self.subTest(case=case):
                self.assertEqual([], rows[case]["global_namespace"]["diagnostics"])
                self.assertEqual(
                    [], rows[case]["collection_namespace"]["diagnostics"]
                )

    def test_cross_collection_duplicates_distinguish_namespace_scope(self):
        rows = {row["case"]: row for row in compare_strategies()}
        expected = {
            "fixtures/unit-id-全局唯一性-invalid.json": "flow.synthetic.unique",
            "fixtures/unit-id-全局唯一性-boundary-unicode.json": "流程.雪.🧪",
        }

        for case, duplicate_id in expected.items():
            with self.subTest(case=case):
                global_diagnostics = rows[case]["global_namespace"]["diagnostics"]
                self.assertEqual(
                    [
                        {
                            "code": "duplicate_unit_id",
                            "path": "/tasks/0/id",
                            "message": (
                                f"unit ID '{duplicate_id}' 重复，"
                                "首次定义位于 /flows/0/id。"
                            ),
                        }
                    ],
                    global_diagnostics,
                )
                self.assertEqual(
                    [], rows[case]["collection_namespace"]["diagnostics"]
                )

    def test_within_collection_duplicate_is_identical_under_both_strategies(self):
        rows = {row["case"]: row for row in compare_strategies()}
        row = rows["inline:duplicate-within-tasks"]
        expected = [
            {
                "code": "duplicate_unit_id",
                "path": "/tasks/1/id",
                "message": (
                    "unit ID 'task.synthetic.unique' 重复，"
                    "首次定义位于 /tasks/0/id。"
                ),
            }
        ]

        self.assertEqual(expected, row["global_namespace"]["diagnostics"])
        self.assertEqual(expected, row["collection_namespace"]["diagnostics"])

    def test_mixed_duplicates_show_only_cross_collection_difference(self):
        rows = {row["case"]: row for row in compare_strategies()}
        row = rows["inline:mixed-scope-duplicates"]
        task_diagnostic = {
            "code": "duplicate_unit_id",
            "path": "/tasks/1/id",
            "message": (
                "unit ID 'task.synthetic.unique' 重复，"
                "首次定义位于 /tasks/0/id。"
            ),
        }

        self.assertEqual(
            [
                {
                    "code": "duplicate_unit_id",
                    "path": "/architecture/0/id",
                    "message": (
                        "unit ID 'idea.synthetic.unique' 重复，"
                        "首次定义位于 /ideas/0/id。"
                    ),
                },
                task_diagnostic,
            ],
            row["global_namespace"]["diagnostics"],
        )
        self.assertEqual(
            [task_diagnostic], row["collection_namespace"]["diagnostics"]
        )

    def test_documented_cli_replays_identical_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_unit_id_global_uniqueness.py"),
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
        self.assertEqual(7, len(first.stdout.splitlines()))
        self.assertEqual(
            compare_strategies(),
            [json.loads(line) for line in first.stdout.splitlines()],
        )


if __name__ == "__main__":
    unittest.main()
