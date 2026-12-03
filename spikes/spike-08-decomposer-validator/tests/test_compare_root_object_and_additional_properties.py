import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_root_object_and_additional_properties import compare_strategies


class RootObjectStrategyComparisonTests(unittest.TestCase):
    def test_same_fixed_cases_are_used_without_input_mutation(self):
        rows = compare_strategies()

        self.assertEqual(
            [
                "root-object-与-additional-properties-valid.json",
                "root-object-与-additional-properties-invalid.json",
                "root-object-与-additional-properties-boundary-empty.json",
                "root-object-与-additional-properties-boundary-unicode.json",
                "inline:array-root",
            ],
            [row["case"] for row in rows],
        )
        for row in rows:
            self.assertEqual(
                {
                    "case",
                    "reject_additional_properties",
                    "ignore_additional_properties",
                },
                set(row),
            )
            self.assertTrue(row["reject_additional_properties"]["unchanged"])
            self.assertTrue(row["ignore_additional_properties"]["unchanged"])

    def test_valid_fixture_does_not_distinguish_strategies(self):
        row = compare_strategies()[0]

        self.assertEqual([], row["reject_additional_properties"]["diagnostics"])
        self.assertEqual([], row["ignore_additional_properties"]["diagnostics"])

    def test_additional_property_fixtures_distinguish_strategies(self):
        rows = {row["case"]: row for row in compare_strategies()}
        expected_paths = {
            "root-object-与-additional-properties-invalid.json": "/unexpected",
            "root-object-与-additional-properties-boundary-empty.json": "/",
            "root-object-与-additional-properties-boundary-unicode.json": "/雪~1配置~0",
        }

        for case, expected_path in expected_paths.items():
            with self.subTest(case=case):
                strict_diagnostics = rows[case]["reject_additional_properties"][
                    "diagnostics"
                ]
                self.assertEqual(1, len(strict_diagnostics))
                self.assertEqual(
                    "unknown_root_property", strict_diagnostics[0]["code"]
                )
                self.assertEqual(expected_path, strict_diagnostics[0]["path"])
                self.assertEqual(
                    [], rows[case]["ignore_additional_properties"]["diagnostics"]
                )

    def test_non_object_root_is_rejected_by_both_strategies(self):
        row = compare_strategies()[-1]
        expected = [
            {
                "code": "invalid_document",
                "path": "",
                "message": "拆解契约根值必须是对象。",
            }
        ]

        self.assertEqual(expected, row["reject_additional_properties"]["diagnostics"])
        self.assertEqual(expected, row["ignore_additional_properties"]["diagnostics"])

    def test_documented_cli_replays_identical_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_root_object_and_additional_properties.py"),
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
        self.assertEqual(
            compare_strategies(),
            [json.loads(line) for line in first.stdout.splitlines()],
        )


if __name__ == "__main__":
    unittest.main()
