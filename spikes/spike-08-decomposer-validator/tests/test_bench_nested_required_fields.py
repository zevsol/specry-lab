import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_嵌套必填字段 import (
    SCALE_LADDER,
    SCENARIOS,
    build_document,
    run_benchmark,
)


class NestedRequiredFieldsBenchmarkTests(unittest.TestCase):
    def test_scale_ladder_reports_deterministic_counts(self):
        rows = run_benchmark()

        self.assertGreaterEqual(len(SCALE_LADDER), 3)
        self.assertEqual(sorted(set(SCALE_LADDER)), list(SCALE_LADDER))
        self.assertEqual(len(SCALE_LADDER) * len(SCENARIOS), len(rows))
        by_key = {(row["unit_count"], row["scenario"]): row for row in rows}
        for scale in SCALE_LADDER:
            for scenario in SCENARIOS:
                with self.subTest(scale=scale, scenario=scenario):
                    row = by_key[(scale, scenario)]
                    self.assertEqual(
                        {
                            "ideas": scale,
                            "architecture": scale,
                            "flows": scale,
                            "tasks": scale,
                        },
                        row["record_counts"],
                    )
                    self.assertEqual(scale, row["nested_assertion_count"])
                    self.assertTrue(row["diagnostics_sorted_by_path"])
                    self.assertTrue(row["input_unchanged"])
                    if scenario == "valid":
                        self.assertEqual(0, row["diagnostic_count"])
                        self.assertEqual({}, row["diagnostic_counts"])
                        self.assertIsNone(row["first_diagnostic_path"])
                        self.assertIsNone(row["last_diagnostic_path"])
                    else:
                        self.assertEqual(scale, row["diagnostic_count"])
                        self.assertEqual(
                            {"missing_required_field": scale},
                            row["diagnostic_counts"],
                        )
                        self.assertEqual(
                            "/tasks/0/assertions/0/expected",
                            row["first_diagnostic_path"],
                        )
                        self.assertEqual(
                            f"/tasks/{scale - 1}/assertions/0/expected",
                            row["last_diagnostic_path"],
                        )

    def test_generator_has_an_empty_boundary_and_local_references(self):
        self.assertEqual(
            {"ideas": [], "architecture": [], "flows": [], "tasks": []},
            build_document(0),
        )

        document = build_document(2)
        self.assertEqual(
            document["ideas"][1]["id"],
            document["architecture"][1]["ideaRefs"][0],
        )
        self.assertEqual(
            document["architecture"][1]["id"],
            document["flows"][1]["architectureRefs"][0],
        )
        self.assertEqual(
            document["flows"][1]["id"], document["tasks"][1]["flowRefs"][0]
        )

        invalid = build_document(2, missing_nested_assertion_expected=True)
        for task in invalid["tasks"]:
            self.assertNotIn("expected", task["assertions"][0])

    def test_cli_replays_identical_machine_readable_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "benchmarks" / "bench_嵌套必填字段.py"),
        ]

        first = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        second = subprocess.run(
            command,
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual("", first.stderr)
        self.assertEqual("", second.stderr)
        rows = [json.loads(line) for line in first.stdout.splitlines()]
        self.assertGreaterEqual(len({row["unit_count"] for row in rows}), 3)
        self.assertEqual(run_benchmark(), rows)


if __name__ == "__main__":
    unittest.main()
