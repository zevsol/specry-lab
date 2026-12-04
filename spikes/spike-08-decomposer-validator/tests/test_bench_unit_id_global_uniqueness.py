import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_unit_id_全局唯一性 import (
    SCALE_LADDER,
    SCENARIOS,
    build_document,
    run_benchmark,
)


class UnitIdGlobalUniquenessBenchmarkTests(unittest.TestCase):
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
                    self.assertEqual(4 * scale, row["unit_definition_count"])
                    self.assertEqual(4 * scale, row["nonempty_string_id_count"])
                    self.assertTrue(row["diagnostics_sorted_by_path"])
                    self.assertTrue(row["input_unchanged"])
                    if scenario == "unique":
                        self.assertEqual(4 * scale, row["unique_id_count"])
                        self.assertEqual(0, row["diagnostic_count"])
                        self.assertEqual({}, row["diagnostic_counts"])
                        self.assertIsNone(row["first_diagnostic_path"])
                    else:
                        self.assertEqual(3 * scale, row["unique_id_count"])
                        self.assertEqual(scale, row["diagnostic_count"])
                        self.assertEqual(
                            {"duplicate_unit_id": scale}, row["diagnostic_counts"]
                        )
                        self.assertEqual("/tasks/0/id", row["first_diagnostic_path"])

    def test_generator_has_an_empty_boundary_and_cross_collection_duplicates(self):
        self.assertEqual(
            {"ideas": [], "architecture": [], "flows": [], "tasks": []},
            build_document(0),
        )

        document = build_document(2, duplicate_flow_id_in_tasks=True)
        self.assertEqual(
            [record["id"] for record in document["flows"]],
            [record["id"] for record in document["tasks"]],
        )
        self.assertEqual(2, len(document["ideas"]))
        self.assertEqual(2, len(document["architecture"]))
        self.assertEqual(2, len(document["flows"]))
        self.assertEqual(2, len(document["tasks"]))
        self.assertEqual(
            6,
            len(
                {
                    record["id"]
                    for records in document.values()
                    for record in records
                }
            ),
        )

    def test_cli_replays_identical_machine_readable_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "benchmarks" / "bench_unit_id_全局唯一性.py"),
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
