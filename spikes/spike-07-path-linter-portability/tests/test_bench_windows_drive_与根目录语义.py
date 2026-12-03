import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

scale = importlib.import_module("bench_windows_drive_与根目录语义")


class WindowsDriveScaleTests(unittest.TestCase):
    def test_scale_counts_and_result_digests_are_reproducible(self):
        expected_counts = {
            10: (
                {
                    "drive-absolute": 3,
                    "drive-relative": 3,
                    "relative": 2,
                    "rooted-without-drive": 2,
                },
                6,
                5,
                3,
            ),
            100: (
                {
                    "drive-absolute": 25,
                    "drive-relative": 25,
                    "relative": 25,
                    "rooted-without-drive": 25,
                },
                50,
                50,
                25,
            ),
            1000: (
                {
                    "drive-absolute": 250,
                    "drive-relative": 250,
                    "relative": 250,
                    "rooted-without-drive": 250,
                },
                500,
                500,
                250,
            ),
        }

        first = scale.build_report()
        second = scale.build_report()

        self.assertEqual(first, second)
        self.assertEqual([10, 100, 1000], first["path_counts"])
        for result in first["results"]:
            with self.subTest(path_count=result["path_count"]):
                path_count = result["path_count"]
                kinds, drives, roots, absolute = expected_counts[path_count]
                self.assertEqual(path_count, result["classification_count"])
                self.assertEqual(kinds, result["kind_counts"])
                self.assertEqual(drives, result["drive_present_count"])
                self.assertEqual(roots, result["root_present_count"])
                self.assertEqual(absolute, result["absolute_count"])
                self.assertEqual(path_count, sum(result["kind_counts"].values()))
                self.assertEqual(64, len(result["results_sha256"]))

    def test_first_cycle_preserves_all_drive_and_root_semantics(self):
        expected = [
            {
                "index": 0,
                "family": "drive-absolute",
                "candidate": "C:\\repo\\docs\\file-0.md",
                "drive": "C:",
                "root": "\\",
                "anchor": "C:\\",
                "kind": "drive-absolute",
                "remainder": "repo\\docs\\file-0.md",
                "is_absolute": True,
            },
            {
                "index": 1,
                "family": "drive-relative",
                "candidate": "C:repo\\docs\\file-1.md",
                "drive": "C:",
                "root": "",
                "anchor": "C:",
                "kind": "drive-relative",
                "remainder": "repo\\docs\\file-1.md",
                "is_absolute": False,
            },
            {
                "index": 2,
                "family": "rooted-without-drive",
                "candidate": "\\repo\\docs\\file-2.md",
                "drive": "",
                "root": "\\",
                "anchor": "\\",
                "kind": "rooted-without-drive",
                "remainder": "repo\\docs\\file-2.md",
                "is_absolute": False,
            },
            {
                "index": 3,
                "family": "relative",
                "candidate": "repo\\docs\\file-3.md",
                "drive": "",
                "root": "",
                "anchor": "",
                "kind": "relative",
                "remainder": "repo\\docs\\file-3.md",
                "is_absolute": False,
            },
        ]

        self.assertEqual(expected, scale.generate_classification_results(10)[:4])
        for path_count in scale.PATH_COUNTS:
            with self.subTest(path_count=path_count):
                results = scale.generate_classification_results(path_count)
                self.assertEqual(path_count, len(results))
                self.assertEqual(list(range(path_count)), [r["index"] for r in results])
                self.assertEqual(
                    path_count, len({result["candidate"] for result in results})
                )
                for result in results:
                    self.assertEqual(
                        result["candidate"],
                        result["anchor"] + result["remainder"],
                    )

    def test_independent_cli_runs_emit_byte_identical_machine_readable_json(self):
        benchmark_path = (
            SPIKE_DIR / "benchmarks" / "bench_windows_drive_与根目录语义.py"
        )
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
