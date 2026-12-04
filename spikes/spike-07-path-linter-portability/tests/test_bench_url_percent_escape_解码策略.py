import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

scale = importlib.import_module("bench_url_percent_escape_解码策略")


class UrlPercentEscapeScaleTests(unittest.TestCase):
    def test_scale_counts_and_result_digests_are_reproducible(self):
        expected_counts = {
            10: (
                {
                    "ascii-space-and-literal-plus": 2,
                    "double-encoded-separator-one-pass": 1,
                    "encoded-dot-segment-decoded-only": 2,
                    "non-bmp-and-combining": 1,
                    "plain-unicode-unchanged": 2,
                    "utf8-multibyte": 2,
                },
                8,
                2,
                17,
            ),
            100: (
                {
                    "ascii-space-and-literal-plus": 17,
                    "double-encoded-separator-one-pass": 16,
                    "encoded-dot-segment-decoded-only": 17,
                    "non-bmp-and-combining": 16,
                    "plain-unicode-unchanged": 17,
                    "utf8-multibyte": 17,
                },
                83,
                17,
                197,
            ),
            1000: (
                {
                    "ascii-space-and-literal-plus": 167,
                    "double-encoded-separator-one-pass": 166,
                    "encoded-dot-segment-decoded-only": 167,
                    "non-bmp-and-combining": 166,
                    "plain-unicode-unchanged": 167,
                    "utf8-multibyte": 167,
                },
                833,
                167,
                1997,
            ),
        }

        first = scale.build_report()
        second = scale.build_report()

        self.assertEqual(first, second)
        self.assertEqual([10, 100, 1000], first["path_counts"])
        for result in first["results"]:
            with self.subTest(path_count=result["path_count"]):
                path_count = result["path_count"]
                families, changed, unchanged, escapes = expected_counts[path_count]
                self.assertEqual(path_count, result["decoding_count"])
                self.assertEqual(families, result["family_counts"])
                self.assertEqual(changed, result["changed_path_count"])
                self.assertEqual(unchanged, result["unchanged_path_count"])
                self.assertEqual(escapes, result["percent_escape_count"])
                self.assertEqual(path_count, result["unique_path_count"])
                self.assertEqual(path_count, sum(result["family_counts"].values()))
                self.assertEqual(
                    path_count,
                    result["changed_path_count"] + result["unchanged_path_count"],
                )
                self.assertEqual(64, len(result["results_sha256"]))

    def test_first_cycle_and_empty_scale_cover_decoding_boundaries(self):
        expected = [
            {
                "index": 0,
                "family": "utf8-multibyte",
                "candidate": "docs/caf%C3%A9-0.txt",
                "decoded": "docs/café-0.txt",
            },
            {
                "index": 1,
                "family": "ascii-space-and-literal-plus",
                "candidate": "docs/a+b%20c-1.txt",
                "decoded": "docs/a+b c-1.txt",
            },
            {
                "index": 2,
                "family": "plain-unicode-unchanged",
                "candidate": "共享/café-2.txt",
                "decoded": "共享/café-2.txt",
            },
            {
                "index": 3,
                "family": "encoded-dot-segment-decoded-only",
                "candidate": "docs/%2E%2E/guide-3.md",
                "decoded": "docs/../guide-3.md",
            },
            {
                "index": 4,
                "family": "double-encoded-separator-one-pass",
                "candidate": "docs/%252Fguide-4.md",
                "decoded": "docs/%2Fguide-4.md",
            },
            {
                "index": 5,
                "family": "non-bmp-and-combining",
                "candidate": "共享/e%CC%81/%F0%9F%93%81/file-5.md",
                "decoded": "共享/é/📁/file-5.md",
            },
        ]

        self.assertEqual(expected, scale.generate_decoding_results(10)[:6])
        for path_count in scale.PATH_COUNTS:
            with self.subTest(path_count=path_count):
                results = scale.generate_decoding_results(path_count)
                self.assertEqual(path_count, len(results))
                self.assertEqual(list(range(path_count)), [r["index"] for r in results])
                self.assertEqual(
                    path_count, len({result["candidate"] for result in results})
                )

        empty = scale.run_scale(0)
        self.assertEqual(0, empty["path_count"])
        self.assertEqual(0, empty["decoding_count"])
        self.assertEqual({}, empty["family_counts"])
        self.assertEqual(0, empty["changed_path_count"])
        self.assertEqual(0, empty["unchanged_path_count"])
        self.assertEqual(0, empty["percent_escape_count"])
        self.assertEqual(0, empty["unique_path_count"])
        self.assertEqual(scale.results_sha256([]), empty["results_sha256"])

    def test_independent_cli_runs_emit_byte_identical_machine_readable_json(self):
        benchmark_path = (
            SPIKE_DIR / "benchmarks" / "bench_url_percent_escape_解码策略.py"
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
