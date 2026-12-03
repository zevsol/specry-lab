import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_引用目标存在性 import (
    SCALE_LADDER,
    SCENARIOS,
    build_document,
    run_benchmark,
)


class ReferenceTargetExistenceBenchmarkTests(unittest.TestCase):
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
                    self.assertEqual(3 * scale, row["target_definition_count"])
                    self.assertEqual(
                        {
                            "architecture.ideaRefs": scale,
                            "flows.architectureRefs": scale,
                            "tasks.flowRefs": scale,
                        },
                        row["reference_counts"],
                    )
                    self.assertEqual(3 * scale, row["reference_count"])
                    self.assertTrue(row["diagnostics_sorted_by_path"])
                    self.assertTrue(row["input_unchanged"])
                    if scenario == "valid":
                        self.assertEqual(0, row["diagnostic_count"])
                        self.assertEqual({}, row["diagnostic_counts"])
                        self.assertIsNone(row["first_diagnostic_path"])
                    else:
                        self.assertEqual(3 * scale, row["diagnostic_count"])
                        self.assertEqual(
                            {"dangling_reference": 3 * scale},
                            row["diagnostic_counts"],
                        )
                        self.assertEqual(
                            "/architecture/0/ideaRefs/0",
                            row["first_diagnostic_path"],
                        )

    def test_generator_has_an_empty_boundary_and_controls_target_existence(self):
        self.assertEqual(
            {"ideas": [], "architecture": [], "flows": [], "tasks": []},
            build_document(0),
        )

        valid = build_document(2)
        for index in range(2):
            self.assertEqual(
                valid["ideas"][index]["id"],
                valid["architecture"][index]["ideaRefs"][0],
            )
            self.assertEqual(
                valid["architecture"][index]["id"],
                valid["flows"][index]["architectureRefs"][0],
            )
            self.assertEqual(
                valid["flows"][index]["id"],
                valid["tasks"][index]["flowRefs"][0],
            )

        invalid = build_document(2, missing_target_per_reference=True)
        target_ids = {
            record["id"]
            for collection_name in ("ideas", "architecture", "flows")
            for record in invalid[collection_name]
        }
        for collection_name, field in (
            ("architecture", "ideaRefs"),
            ("flows", "architectureRefs"),
            ("tasks", "flowRefs"),
        ):
            for record in invalid[collection_name]:
                self.assertNotIn(record[field][0], target_ids)

    def test_cli_replays_identical_machine_readable_jsonl(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "benchmarks" / "bench_引用目标存在性.py"),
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
