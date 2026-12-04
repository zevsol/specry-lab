import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = SPIKE_DIR.parents[1]
SCRIPT_PATH = SPIKE_DIR / "benchmarks" / "bench_相同_display_name_的区分.py"
sys.path.insert(0, str(SPIKE_DIR / "benchmarks"))

from bench_相同_display_name_的区分 import (  # noqa: E402
    BASE_FIXTURE,
    DEFAULT_SCALES,
    benchmark,
    make_synthetic_fixture,
)


class DisplayNameDistinctionBenchmarkTest(unittest.TestCase):
    def test_default_ladder_has_three_increasing_scales(self):
        self.assertEqual((10, 100, 1000), DEFAULT_SCALES)
        self.assertGreaterEqual(len(DEFAULT_SCALES), 3)
        self.assertEqual(sorted(set(DEFAULT_SCALES)), list(DEFAULT_SCALES))

    def test_three_small_scales_have_exact_distinction_counts(self):
        results = benchmark((1, 2, 3))["scale_results"]

        self.assertEqual([1, 2, 3], [row["unit_count"] for row in results])
        for row in results:
            with self.subTest(unit_count=row["unit_count"]):
                unit_count = row["unit_count"]
                collision_count = int(unit_count >= 2)
                self.assertEqual({
                    "unit_count": unit_count,
                    "shared_display_name_unit_count": unit_count,
                    "distinct_display_name_count": 1,
                    "derived_identifier_count": unit_count,
                    "unique_identifier_count": unit_count,
                    "identifier_collision_count": 0,
                    "query_candidate_count": unit_count,
                    "unique_query_candidate_count": unit_count,
                    "casefolded_query_candidate_count": unit_count,
                    "missing_query_candidate_count": 0,
                    "collision_group_count": collision_count,
                    "collision_member_count": (
                        unit_count if collision_count else 0
                    ),
                    "exact_expected_result_count": 1,
                    "unexpected_result_count": 0,
                }, row)

    def test_fixture_generation_is_repeatable_and_does_not_mutate_base(self):
        original = copy.deepcopy(BASE_FIXTURE)

        first = make_synthetic_fixture(2)
        second = make_synthetic_fixture(2)
        other = make_synthetic_fixture(3)

        self.assertEqual(first, second)
        self.assertEqual(original, BASE_FIXTURE)
        self.assertEqual(2, len(first["units"]))
        self.assertEqual(3, len(other["units"]))
        self.assertEqual(
            {"Search"},
            {unit["display_name"] for unit in first["units"]},
        )
        self.assertEqual(2, len({unit["id"] for unit in first["units"]}))

    def test_empty_or_non_positive_or_non_integer_scale_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "at least one scale"):
            benchmark(())
        for scales in ((0,), (-1,), (1.5,), ("1",), (True,)):
            with self.subTest(scales=scales):
                with self.assertRaisesRegex(ValueError, "positive integers"):
                    benchmark(scales)

    def test_local_command_emits_repeatable_machine_readable_counts(self):
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        command = [
            sys.executable,
            str(SCRIPT_PATH),
            "--sizes",
            "1",
            "2",
            "3",
        ]
        completed = subprocess.run(
            command,
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )
        repeated = subprocess.run(
            command,
            cwd=REPO_ROOT,
            env=environment,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, completed.returncode, completed.stderr)
        self.assertEqual("", completed.stderr)
        self.assertEqual(0, repeated.returncode, repeated.stderr)
        self.assertEqual("", repeated.stderr)
        self.assertEqual(completed.stdout, repeated.stdout)
        payload = json.loads(completed.stdout)
        self.assertEqual(benchmark((1, 2, 3)), payload)
        self.assertEqual("相同-display-name-的区分", payload["benchmark_id"])
        self.assertEqual("deterministic_local_synthetic", payload["data_source"])
        self.assertEqual(
            [1, 2, 3],
            [row["unit_count"] for row in payload["scale_results"]],
        )


if __name__ == "__main__":
    unittest.main()
