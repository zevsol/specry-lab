import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
SCRIPT_PATH = SPIKE_DIR / "benchmarks" / "topic-01-scale.py"
SPEC = importlib.util.spec_from_file_location("topic_01_scale_benchmark", SCRIPT_PATH)
BENCHMARK = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BENCHMARK)


class Topic01ScaleBenchmarkTest(unittest.TestCase):
    def test_default_ladder_is_10_100_1000(self):
        self.assertEqual((10, 100, 1000), BENCHMARK.DEFAULT_SCALES)

    def test_small_scales_have_exact_lookup_and_migration_counts(self):
        results = BENCHMARK.benchmark((1, 2, 3))["scale_results"]

        self.assertEqual([1, 2, 3], [row["unit_count"] for row in results])
        for row in results:
            with self.subTest(unit_count=row["unit_count"]):
                unit_count = row["unit_count"]
                self.assertEqual({
                    "unit_count": unit_count,
                    "completed_migration_unit_count": unit_count,
                    "migration_operation_count": 12 * unit_count,
                    "rename_operation_count": 4 * unit_count,
                    "move_operation_count": 4 * unit_count,
                    "import_operation_count": 4 * unit_count,
                    "reference_update_count": 8 * unit_count,
                    "identity_stable_unit_count": unit_count,
                    "identity_unstable_unit_count": 0,
                    "alias_lookup_query_count": 39 * unit_count,
                    "reference_lookup_query_count": 24 * unit_count,
                    "lookup_query_count": 63 * unit_count,
                    "lookup_unique_hit_count": 63 * unit_count,
                    "lookup_expected_target_count": 63 * unit_count,
                    "lookup_miss_count": 0,
                    "lookup_ambiguous_count": 0,
                    "lookup_unexpected_target_count": 0,
                    "unique_identifier_count": unit_count,
                    "identifier_collision_count": 0,
                }, row)

    def test_fixture_generation_is_repeatable_and_does_not_mutate_base(self):
        original = copy.deepcopy(BENCHMARK.BASE_FIXTURE)

        first = BENCHMARK.make_synthetic_fixture(0)
        second = BENCHMARK.make_synthetic_fixture(0)
        other = BENCHMARK.make_synthetic_fixture(1)

        self.assertEqual(first, second)
        self.assertEqual(original, BENCHMARK.BASE_FIXTURE)
        self.assertNotEqual(first["unit"]["id"], other["unit"]["id"])
        self.assertNotEqual(
            first["unit"]["identifier"], other["unit"]["identifier"]
        )

    def test_empty_or_non_positive_or_non_integer_scale_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least one scale"):
            BENCHMARK.benchmark(())
        for scales in ((0,), (-1,), (1.5,), ("1",), (True,)):
            with self.subTest(scales=scales):
                with self.assertRaisesRegex(ValueError, "positive integers"):
                    BENCHMARK.benchmark(scales)

    def test_local_command_emits_machine_readable_counts(self):
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        completed = subprocess.run(
            [
                sys.executable,
                str(SCRIPT_PATH),
                "--sizes",
                "1",
                "2",
                "3",
            ],
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stderr)
        payload = json.loads(completed.stdout)
        self.assertEqual("topic-01-scale", payload["benchmark_id"])
        self.assertEqual("deterministic_local_synthetic", payload["data_source"])
        self.assertEqual(
            "spikes/spike-13-unit-identity-migration/fixtures/mutations/topic-01.json",
            payload["source_fixture"],
        )
        self.assertEqual(
            [1, 2, 3],
            [row["unit_count"] for row in payload["scale_results"]],
        )
        for row in payload["scale_results"]:
            unit_count = row["unit_count"]
            self.assertEqual(63 * unit_count, row["lookup_query_count"])
            self.assertEqual(12 * unit_count, row["migration_operation_count"])
            self.assertEqual(
                row["lookup_query_count"], row["lookup_expected_target_count"]
            )
            self.assertEqual(0, row["lookup_unexpected_target_count"])


if __name__ == "__main__":
    unittest.main()
