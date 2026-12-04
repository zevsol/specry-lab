import json
import sys
import unittest
from pathlib import Path


SPIKE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_ROOT / "src"))

from 线性_pipeline import run_pipeline
from 线性_pipeline_comparison import (
    FIXTURE_FILENAMES,
    build_comparison,
    run_pipeline_per_stage,
)


class LinearPipelineComparisonTest(unittest.TestCase):
    def load_fixture(self, filename):
        with (SPIKE_ROOT / "fixtures" / filename).open(
            encoding="utf-8"
        ) as fixture_file:
            return json.load(fixture_file)

    def test_successful_fixtures_have_identical_strategy_results(self):
        for filename in (
            "线性-pipeline-valid.json",
            "线性-pipeline-boundary-empty.json",
            "线性-pipeline-boundary-unicode.json",
        ):
            with self.subTest(filename=filename):
                fixture = self.load_fixture(filename)
                preflight = run_pipeline(fixture["raw"], fixture["stages"])
                per_stage = run_pipeline_per_stage(
                    fixture["raw"], fixture["stages"]
                )

                self.assertEqual(fixture["expected"], preflight)
                self.assertEqual(preflight, per_stage)

    def test_invalid_fixture_distinguishes_failure_semantics(self):
        fixture = self.load_fixture("线性-pipeline-invalid.json")

        preflight = run_pipeline(fixture["raw"], fixture["stages"])
        per_stage = run_pipeline_per_stage(fixture["raw"], fixture["stages"])

        self.assertEqual(fixture["expected"], preflight)
        self.assertNotIn("final_state", preflight)
        self.assertNotIn("trajectory", preflight)
        self.assertFalse(per_stage["ok"])
        self.assertEqual(preflight["diagnostics"], per_stage["diagnostics"])
        self.assertEqual(["A"], [step["name"] for step in per_stage["trajectory"]])
        self.assertEqual({"raw": "x", "a": "xA"}, per_stage["final_state"])
        self.assertNotIn("b", per_stage["final_state"])
        self.assertNotIn("c", per_stage["final_state"])

    def test_report_uses_one_fixed_fixture_sequence_and_is_repeatable(self):
        first = build_comparison()
        second = build_comparison()

        self.assertEqual(first, second)
        self.assertEqual(
            [f"fixtures/{filename}" for filename in FIXTURE_FILENAMES],
            [case["fixture"] for case in first["cases"]],
        )
        self.assertEqual(
            ["preflight_all", "check_per_stage"], first["strategies"]
        )
        invalid = first["cases"][1]
        self.assertEqual([], invalid["preflight_all"]["executed_stages"])
        self.assertEqual(["A"], invalid["check_per_stage"]["executed_stages"])
        self.assertIsNone(invalid["preflight_all"]["final_state"])
        self.assertEqual(
            {"raw": "x", "a": "xA"},
            invalid["check_per_stage"]["final_state"],
        )
        json.dumps(first, ensure_ascii=False)


if __name__ == "__main__":
    unittest.main()
