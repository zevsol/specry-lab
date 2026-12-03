import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

scale = importlib.import_module("topic-04-scale")


class Topic04ScaleTests(unittest.TestCase):
    def test_scale_counts_and_result_digests_are_reproducible(self):
        expected_counts = {
            10: (
                {"allow": 6, "reject": 4},
                {
                    "outside_repository_root": 2,
                    "parent_directory_escape": 2,
                    "within_repository_root": 6,
                },
            ),
            100: (
                {"allow": 50, "reject": 50},
                {
                    "outside_repository_root": 25,
                    "parent_directory_escape": 25,
                    "within_repository_root": 50,
                },
            ),
            1000: (
                {"allow": 500, "reject": 500},
                {
                    "outside_repository_root": 250,
                    "parent_directory_escape": 250,
                    "within_repository_root": 500,
                },
            ),
        }

        first = scale.build_report()
        second = scale.build_report()

        self.assertEqual(first, second)
        self.assertEqual([10, 100, 1000], first["path_counts"])
        for result in first["results"]:
            with self.subTest(path_count=result["path_count"]):
                path_count = result["path_count"]
                expected_decisions, expected_reasons = expected_counts[path_count]
                self.assertEqual(path_count, result["linter_result_count"])
                self.assertEqual(expected_decisions, result["decision_counts"])
                self.assertEqual(expected_reasons, result["reason_counts"])
                self.assertEqual(path_count, sum(result["decision_counts"].values()))
                self.assertEqual(path_count, sum(result["reason_counts"].values()))
                self.assertEqual(64, len(result["results_sha256"]))

    def test_generated_paths_have_complete_unique_linter_results(self):
        expected_first_cycle = [
            {
                "index": 0,
                "family": "within_root",
                "candidate": r"/synthetic/work/repo\docs/file-0.md",
                "decision": "allow",
                "reason": "within_repository_root",
                "normalized_relative": "docs/file-0.md",
            },
            {
                "index": 1,
                "family": "dot_segments_within_root",
                "candidate": r"/synthetic/work/repo\docs/./draft-1\../file-1.md",
                "decision": "allow",
                "reason": "within_repository_root",
                "normalized_relative": "docs/file-1.md",
            },
            {
                "index": 2,
                "family": "parent_directory_escape",
                "candidate": r"/synthetic/work/repo\../outside-2.md",
                "decision": "reject",
                "reason": "parent_directory_escape",
                "normalized_relative": "../outside-2.md",
            },
            {
                "index": 3,
                "family": "similar_prefix_sibling",
                "candidate": r"/synthetic/work/repo-other\file-3.md",
                "decision": "reject",
                "reason": "outside_repository_root",
                "normalized_relative": None,
            },
        ]

        self.assertEqual(expected_first_cycle, scale.generate_linter_results(10)[:4])
        for path_count in scale.PATH_COUNTS:
            with self.subTest(path_count=path_count):
                results = scale.generate_linter_results(path_count)
                self.assertEqual(path_count, len(results))
                self.assertEqual(list(range(path_count)), [r["index"] for r in results])
                self.assertEqual(
                    path_count, len({result["candidate"] for result in results})
                )
                for result in results:
                    self.assertIn("/", result["candidate"])
                    self.assertIn("\\", result["candidate"])

        self.assertEqual([], scale.generate_linter_results(0))
        self.assertEqual(
            {
                "path_count": 0,
                "linter_result_count": 0,
                "decision_counts": {},
                "reason_counts": {},
                "results_sha256": scale.results_sha256([]),
            },
            scale.run_scale(0),
        )

    def test_independent_cli_runs_emit_byte_identical_machine_readable_json(self):
        benchmark_path = SPIKE_DIR / "benchmarks" / "topic-04-scale.py"
        command = [sys.executable, str(benchmark_path)]

        first = subprocess.run(
            command, cwd=REPOSITORY_ROOT, check=True, capture_output=True
        )
        second = subprocess.run(
            command, cwd=REPOSITORY_ROOT, check=True, capture_output=True
        )

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(b"", first.stderr)
        self.assertEqual(b"", second.stderr)
        self.assertEqual(scale.build_report(), json.loads(first.stdout))


if __name__ == "__main__":
    unittest.main()
