import json
from pathlib import Path
import runpy
from statistics import median
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
BENCHMARK = runpy.run_path(str(SPIKE_DIR / "benchmarks" / "topic-04-scale.py"))

REPETITIONS = BENCHMARK["REPETITIONS"]
SCALE_LADDER = BENCHMARK["SCALE_LADDER"]
SCENARIOS = BENCHMARK["SCENARIOS"]
benchmark_scale = BENCHMARK["benchmark_scale"]
build_document = BENCHMARK["build_document"]
run_benchmark = BENCHMARK["run_benchmark"]


class Topic04ScaleBenchmarkTests(unittest.TestCase):
    def assert_timing_fields(self, case):
        self.assertEqual(REPETITIONS, len(case["durations_ns"]))
        self.assertTrue(
            all(
                type(duration) is int and duration >= 0
                for duration in case["durations_ns"]
            )
        )
        self.assertEqual(median(case["durations_ns"]), case["median_duration_ns"])

    def test_scale_ladder_records_durations_and_diagnostic_counts(self):
        report = run_benchmark()

        self.assertEqual([10, 100, 1000], report["scale_ladder"])
        self.assertEqual(list(SCALE_LADDER), report["scale_ladder"])
        self.assertEqual(6, len(report["cases"]))
        for unit_count in SCALE_LADDER:
            cases = [
                case
                for case in report["cases"]
                if case["unit_count"] == unit_count
            ]
            self.assertEqual(list(SCENARIOS), [case["scenario"] for case in cases])
            for case in cases:
                with self.subTest(unit_count=unit_count, scenario=case["scenario"]):
                    self.assertEqual(
                        {
                            "ideas": unit_count,
                            "architecture": unit_count,
                            "flows": unit_count,
                            "tasks": unit_count,
                        },
                        case["record_counts"],
                    )
                    self.assert_timing_fields(case)
                    self.assertTrue(case["input_unchanged"])
                    if case["scenario"] == "valid":
                        self.assertEqual(0, case["diagnostic_count"])
                        self.assertEqual({}, case["diagnostic_counts"])
                    else:
                        self.assertEqual(3 * unit_count, case["diagnostic_count"])
                        self.assertEqual(
                            {"dangling_reference": 3 * unit_count},
                            case["diagnostic_counts"],
                        )

    def test_generator_controls_source_targets_and_preserves_dependencies(self):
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
                valid["flows"][index]["id"], valid["tasks"][index]["flowRefs"][0]
            )
        self.assertEqual([], valid["tasks"][0]["dependsOn"])
        self.assertEqual(
            [valid["tasks"][0]["id"]], valid["tasks"][1]["dependsOn"]
        )
        self.assertEqual(0, benchmark_scale(2)["diagnostic_count"])

        invalid = build_document(2, missing_target_per_reference=True)
        for index in range(2):
            self.assertNotEqual(
                invalid["ideas"][index]["id"],
                invalid["architecture"][index]["ideaRefs"][0],
            )
            self.assertNotEqual(
                invalid["architecture"][index]["id"],
                invalid["flows"][index]["architectureRefs"][0],
            )
            self.assertNotEqual(
                invalid["flows"][index]["id"],
                invalid["tasks"][index]["flowRefs"][0],
            )
        self.assertEqual(
            valid["tasks"][1]["dependsOn"], invalid["tasks"][1]["dependsOn"]
        )
        invalid_case = benchmark_scale(2, missing_target_per_reference=True)
        self.assertEqual(6, invalid_case["diagnostic_count"])
        self.assertEqual(
            {"dangling_reference": 6}, invalid_case["diagnostic_counts"]
        )

    def test_cli_emits_machine_readable_results_without_timing_assertions(self):
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SPIKE_DIR / "benchmarks" / "topic-04-scale.py"),
            ],
            cwd=SPIKE_DIR.parents[1],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )

        self.assertEqual("", result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual("spike-08-topic-04-scale-v1", report["format"])
        self.assertEqual(list(SCALE_LADDER), report["scale_ladder"])
        self.assertEqual(
            [
                (unit_count, scenario)
                for unit_count in SCALE_LADDER
                for scenario in SCENARIOS
            ],
            [(case["unit_count"], case["scenario"]) for case in report["cases"]],
        )
        for case in report["cases"]:
            self.assert_timing_fields(case)


if __name__ == "__main__":
    unittest.main()
