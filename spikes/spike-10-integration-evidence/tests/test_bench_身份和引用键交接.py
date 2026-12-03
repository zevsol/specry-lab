import importlib
import json
from pathlib import Path
import subprocess
import sys
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))
benchmark = importlib.import_module("bench_身份和引用键交接")


class IdentityReferenceHandoffBenchmarkTests(unittest.TestCase):
    def test_scale_ladder_returns_deterministic_counts(self):
        first = benchmark.run_benchmark()
        second = benchmark.run_benchmark()

        self.assertEqual(first, second)
        self.assertEqual(first["scale_ladder"], [1, 10, 100, 1000])
        self.assertGreaterEqual(len(first["results"]), 3)
        for scale, row in zip(first["scale_ladder"], first["results"]):
            with self.subTest(scale=scale):
                self.assertEqual(row["scale"], scale)
                self.assertEqual(row["input_handoff_count"], scale)
                self.assertEqual(row["output_handoff_count"], scale)
                self.assertEqual(row["diagnostic_count"], 0)
                self.assertEqual(row["distinct_reference_key_count"], scale)
                self.assertTrue(row["input_is_reverse_sorted"])
                self.assertTrue(row["output_is_sorted"])
                self.assertEqual(
                    row["first_output_handoff_id"], "synthetic.handoff.0000"
                )
                self.assertEqual(
                    row["last_output_handoff_id"],
                    f"synthetic.handoff.{scale - 1:04d}",
                )

    def test_single_entry_scale_preserves_identity_and_reference_fields(self):
        document = benchmark.make_synthetic_document(1)

        result = benchmark.handoff.build_handoff_table(document)

        self.assertEqual(result["handoffs"], document["handoffs"])
        self.assertEqual(result["diagnostics"], [])
        self.assertEqual(
            result["handoffs"][0]["reference_key"],
            "/synthetic/handoffs/0/target_id",
        )

    def test_cli_emits_repeatable_machine_readable_results(self):
        command = [
            sys.executable,
            str(SPIKE_DIR / "benchmarks" / "bench_身份和引用键交接.py"),
        ]

        first = subprocess.run(command, check=True, capture_output=True, text=True)
        second = subprocess.run(command, check=True, capture_output=True, text=True)
        payload = json.loads(first.stdout)

        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(payload["metric"], "counts")
        self.assertTrue(payload["synthetic_data"])
        self.assertEqual(
            [row["scale"] for row in payload["results"]], [1, 10, 100, 1000]
        )


if __name__ == "__main__":
    unittest.main()
