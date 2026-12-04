import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

scale = importlib.import_module("bench_混合斜杠规范化")


class MixedSeparatorNormalizationScaleTests(unittest.TestCase):
    def test_scale_counts_and_result_digests_are_reproducible(self):
        expected_counts = {
            10: (
                {
                    "mixed-relative": 2,
                    "unc-mixed": 1,
                    "unicode-and-repeated-separator-preserved": 1,
                    "uniform-backslash": 2,
                    "uniform-posix-unchanged": 2,
                    "windows-drive-mixed": 2,
                },
                8,
                2,
                13,
            ),
            100: (
                {
                    "mixed-relative": 17,
                    "unc-mixed": 16,
                    "unicode-and-repeated-separator-preserved": 16,
                    "uniform-backslash": 17,
                    "uniform-posix-unchanged": 17,
                    "windows-drive-mixed": 17,
                },
                83,
                17,
                148,
            ),
            1000: (
                {
                    "mixed-relative": 167,
                    "unc-mixed": 166,
                    "unicode-and-repeated-separator-preserved": 166,
                    "uniform-backslash": 167,
                    "uniform-posix-unchanged": 167,
                    "windows-drive-mixed": 167,
                },
                833,
                167,
                1498,
            ),
        }

        first = scale.build_report()
        second = scale.build_report()

        self.assertEqual(first, second)
        self.assertEqual([10, 100, 1000], first["path_counts"])
        for result in first["results"]:
            with self.subTest(path_count=result["path_count"]):
                path_count = result["path_count"]
                families, changed, unchanged, replacements = expected_counts[path_count]
                self.assertEqual(path_count, result["normalization_count"])
                self.assertEqual(families, result["family_counts"])
                self.assertEqual(changed, result["changed_path_count"])
                self.assertEqual(unchanged, result["unchanged_path_count"])
                self.assertEqual(
                    replacements, result["backslash_replacement_count"]
                )
                self.assertEqual(path_count, result["unique_path_count"])
                self.assertEqual(path_count, sum(result["family_counts"].values()))
                self.assertEqual(
                    path_count,
                    result["changed_path_count"] + result["unchanged_path_count"],
                )
                self.assertEqual(64, len(result["results_sha256"]))

    def test_first_cycle_and_empty_scale_cover_normalization_boundaries(self):
        expected = [
            {
                "index": 0,
                "family": "mixed-relative",
                "candidate": "docs\\draft/guide-0.md",
                "normalized": "docs/draft/guide-0.md",
            },
            {
                "index": 1,
                "family": "uniform-posix-unchanged",
                "candidate": "docs/guide-1.md",
                "normalized": "docs/guide-1.md",
            },
            {
                "index": 2,
                "family": "uniform-backslash",
                "candidate": "docs\\guide-2.md",
                "normalized": "docs/guide-2.md",
            },
            {
                "index": 3,
                "family": "windows-drive-mixed",
                "candidate": "C:\\repo/docs\\guide-3.md",
                "normalized": "C:/repo/docs/guide-3.md",
            },
            {
                "index": 4,
                "family": "unc-mixed",
                "candidate": "\\\\server\\share/repo\\guide-4.md",
                "normalized": "//server/share/repo/guide-4.md",
            },
            {
                "index": 5,
                "family": "unicode-and-repeated-separator-preserved",
                "candidate": "共享\\草稿//café-5.md",
                "normalized": "共享/草稿//café-5.md",
            },
        ]

        self.assertEqual(expected, scale.generate_normalization_results(10)[:6])
        for path_count in scale.PATH_COUNTS:
            with self.subTest(path_count=path_count):
                results = scale.generate_normalization_results(path_count)
                self.assertEqual(path_count, len(results))
                self.assertEqual(list(range(path_count)), [r["index"] for r in results])
                self.assertEqual(
                    path_count, len({result["candidate"] for result in results})
                )
                for result in results:
                    self.assertNotIn("\\", result["normalized"])
                    self.assertEqual(
                        len(result["candidate"]), len(result["normalized"])
                    )

        empty = scale.run_scale(0)
        self.assertEqual(0, empty["path_count"])
        self.assertEqual(0, empty["normalization_count"])
        self.assertEqual({}, empty["family_counts"])
        self.assertEqual(0, empty["changed_path_count"])
        self.assertEqual(0, empty["unchanged_path_count"])
        self.assertEqual(0, empty["backslash_replacement_count"])
        self.assertEqual(0, empty["unique_path_count"])
        self.assertEqual(scale.results_sha256([]), empty["results_sha256"])

    def test_independent_cli_runs_emit_byte_identical_machine_readable_json(self):
        benchmark_path = SPIKE_DIR / "benchmarks" / "bench_混合斜杠规范化.py"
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
