import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

scale = importlib.import_module("bench_unc_网络路径识别")


class UncNetworkPathScaleTests(unittest.TestCase):
    def test_scale_counts_and_result_digests_are_reproducible(self):
        expected_counts = {
            10: (
                {
                    "unc-case-and-unicode-preserved": 2,
                    "unc-punctuation-in-anchor": 2,
                    "unc-share-root": 3,
                    "unc-with-remainder": 3,
                },
                {"unc-path": 7, "unc-share-root": 3},
                7,
            ),
            100: (
                {
                    "unc-case-and-unicode-preserved": 25,
                    "unc-punctuation-in-anchor": 25,
                    "unc-share-root": 25,
                    "unc-with-remainder": 25,
                },
                {"unc-path": 75, "unc-share-root": 25},
                75,
            ),
            1000: (
                {
                    "unc-case-and-unicode-preserved": 250,
                    "unc-punctuation-in-anchor": 250,
                    "unc-share-root": 250,
                    "unc-with-remainder": 250,
                },
                {"unc-path": 750, "unc-share-root": 250},
                750,
            ),
        }

        first = scale.build_report()
        second = scale.build_report()

        self.assertEqual(first, second)
        self.assertEqual([10, 100, 1000], first["path_counts"])
        for result in first["results"]:
            with self.subTest(path_count=result["path_count"]):
                path_count = result["path_count"]
                families, kinds, remainder_present = expected_counts[path_count]
                self.assertEqual(path_count, result["recognition_count"])
                self.assertEqual(families, result["family_counts"])
                self.assertEqual(kinds, result["kind_counts"])
                self.assertEqual(path_count, result["absolute_count"])
                self.assertEqual(remainder_present, result["remainder_present_count"])
                self.assertEqual(path_count, result["unique_path_count"])
                self.assertEqual(path_count, sum(result["family_counts"].values()))
                self.assertEqual(path_count, sum(result["kind_counts"].values()))
                self.assertEqual(64, len(result["results_sha256"]))

    def test_first_cycle_and_empty_scale_cover_recognition_boundaries(self):
        expected = [
            {
                "index": 0,
                "family": "unc-share-root",
                "candidate": "\\\\server\\share-0",
                "server": "server",
                "share": "share-0",
                "anchor": "\\\\server\\share-0",
                "remainder": "",
                "kind": "unc-share-root",
                "is_absolute": True,
            },
            {
                "index": 1,
                "family": "unc-with-remainder",
                "candidate": "\\\\server\\share\\docs\\guide-1.md",
                "server": "server",
                "share": "share",
                "anchor": "\\\\server\\share",
                "remainder": "docs\\guide-1.md",
                "kind": "unc-path",
                "is_absolute": True,
            },
            {
                "index": 2,
                "family": "unc-case-and-unicode-preserved",
                "candidate": "\\\\Server\\共享\\目录\\café-2.txt",
                "server": "Server",
                "share": "共享",
                "anchor": "\\\\Server\\共享",
                "remainder": "目录\\café-2.txt",
                "kind": "unc-path",
                "is_absolute": True,
            },
            {
                "index": 3,
                "family": "unc-punctuation-in-anchor",
                "candidate": "\\\\file-server01\\team.share\\drafts\\guide-3.md",
                "server": "file-server01",
                "share": "team.share",
                "anchor": "\\\\file-server01\\team.share",
                "remainder": "drafts\\guide-3.md",
                "kind": "unc-path",
                "is_absolute": True,
            },
        ]

        self.assertEqual(expected, scale.generate_recognition_results(10)[:4])
        for path_count in scale.PATH_COUNTS:
            with self.subTest(path_count=path_count):
                results = scale.generate_recognition_results(path_count)
                self.assertEqual(path_count, len(results))
                self.assertEqual(list(range(path_count)), [r["index"] for r in results])
                self.assertEqual(
                    path_count, len({result["candidate"] for result in results})
                )
                for result in results:
                    reconstructed = result["anchor"]
                    if result["remainder"]:
                        reconstructed += "\\" + result["remainder"]
                    self.assertEqual(result["candidate"], reconstructed)

        empty = scale.run_scale(0)
        self.assertEqual(0, empty["path_count"])
        self.assertEqual(0, empty["recognition_count"])
        self.assertEqual({}, empty["family_counts"])
        self.assertEqual({}, empty["kind_counts"])
        self.assertEqual(0, empty["absolute_count"])
        self.assertEqual(0, empty["remainder_present_count"])
        self.assertEqual(0, empty["unique_path_count"])
        self.assertEqual(scale.results_sha256([]), empty["results_sha256"])

    def test_independent_cli_runs_emit_byte_identical_machine_readable_json(self):
        benchmark_path = SPIKE_DIR / "benchmarks" / "bench_unc_网络路径识别.py"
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
