import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_topic_04_schema_parity import build_report, load_cases


def _expected(
    schema_valid,
    schema_diagnostics,
    handwritten_valid,
    handwritten_diagnostics,
    handwritten_error=None,
):
    return {
        "schema_valid": schema_valid,
        "schema_diagnostics": schema_diagnostics,
        "handwritten_valid": handwritten_valid,
        "handwritten_diagnostics": handwritten_diagnostics,
        "handwritten_error": handwritten_error,
    }


EXPECTED = {
    "base-valid": _expected(True, [], True, []),
    "missing-architecture-0-ideaRefs": _expected(
        False, [("required", "/architecture/0")], True, []
    ),
    "missing-flows-0-architectureRefs": _expected(
        False, [("required", "/flows/0")], True, []
    ),
    "missing-tasks-0-flowRefs": _expected(
        False, [("required", "/tasks/0")], True, []
    ),
    "additional-00": _expected(
        False, [("additionalProperties", "/architecture/0")], True, []
    ),
    "additional-01": _expected(
        False, [("additionalProperties", "/flows/0")], True, []
    ),
    "additional-02": _expected(
        False, [("additionalProperties", "/tasks/0")], True, []
    ),
    "type-architecture-0-ideaRefs": _expected(
        False,
        [("type", "/architecture/0/ideaRefs")],
        False,
        [
            ("dangling_reference", f"/architecture/0/ideaRefs/{index}")
            for index in sorted(range(len("synthetic-type-mutation")), key=str)
        ],
    ),
    "type-flows-0-architectureRefs": _expected(
        False,
        [("type", "/flows/0/architectureRefs")],
        None,
        [],
        {"type": "TypeError", "message": "'int' object is not iterable"},
    ),
    "type-tasks-0-flowRefs": _expected(
        False,
        [("type", "/tasks/0/flowRefs")],
        False,
        [("dangling_reference", "/tasks/0/flowRefs/0")],
    ),
    "target-missing-invalid": _expected(
        True,
        [],
        False,
        [("dangling_reference", "/architecture/0/ideaRefs/0")],
    ),
    "boundary-null": _expected(
        False,
        [("type", "/architecture/0/ideaRefs/0")],
        False,
        [("invalid_reference", "/architecture/0/ideaRefs/0")],
    ),
    "boundary-empty": _expected(
        False,
        [("minLength", "/flows/0/architectureRefs/0")],
        False,
        [("invalid_reference", "/flows/0/architectureRefs/0")],
    ),
    "boundary-unicode": _expected(
        True,
        [],
        False,
        [("dangling_reference", "/architecture/0/ideaRefs/1")],
    ),
    "cross-field-valid": _expected(True, [], True, []),
    "cross-field-invalid": _expected(
        True,
        [],
        False,
        [
            ("dangling_reference", "/architecture/0/ideaRefs/0"),
            ("dangling_reference", "/tasks/1/dependsOn/0"),
        ],
    ),
}


class Topic04SchemaParityTests(unittest.TestCase):
    def test_every_case_matches_itemized_acceptance_and_diagnostics(self):
        report = build_report()
        self.assertEqual(list(EXPECTED), [case["id"] for case in report["cases"]])

        for case in report["cases"]:
            with self.subTest(case=case["id"]):
                expected = EXPECTED[case["id"]]
                schema = case["schema"]
                handwritten = case["handwritten"]
                self.assertEqual(expected["schema_valid"], schema["valid"])
                self.assertEqual(
                    expected["schema_diagnostics"],
                    [
                        (diagnostic["keyword"], diagnostic["path"])
                        for diagnostic in schema["diagnostics"]
                    ],
                )
                self.assertEqual(
                    expected["handwritten_valid"], handwritten["valid"]
                )
                self.assertEqual(
                    expected["handwritten_diagnostics"],
                    [
                        (diagnostic["code"], diagnostic["path"])
                        for diagnostic in handwritten["diagnostics"]
                    ],
                )
                self.assertEqual(
                    expected["handwritten_error"], handwritten.get("error")
                )
                self.assertEqual(
                    expected["schema_valid"] == expected["handwritten_valid"],
                    case["acceptance_parity"],
                )
                self.assertTrue(schema["input_unchanged"])
                self.assertTrue(handwritten["input_unchanged"])

    def test_every_saved_mutation_is_compared_with_its_provenance(self):
        corpus_path = SPIKE_DIR / "fixtures" / "mutations" / "topic-04.json"
        with corpus_path.open(encoding="utf-8") as corpus_file:
            corpus = json.load(corpus_file)
        cases = load_cases()[1:]

        self.assertEqual(9, len(corpus["mutations"]))
        mutation_cases = cases[:9]
        self.assertEqual(
            [mutation["id"] for mutation in corpus["mutations"]],
            [case["id"] for case in mutation_cases],
        )
        for index, (mutation, case) in enumerate(
            zip(corpus["mutations"], mutation_cases)
        ):
            with self.subTest(case=case["id"]):
                self.assertEqual(mutation["document"], case["document"])
                self.assertEqual(mutation["kind"], case["kind"])
                self.assertEqual(mutation["path"], case["declared_path"])
                self.assertTrue(case["source"].endswith(f"#/mutations/{index}"))

    def test_summary_separates_matches_divergences_and_exceptions(self):
        summary = build_report()["summary"]
        self.assertEqual(16, summary["case_count"])
        self.assertEqual(6, summary["acceptance_match_count"])
        self.assertEqual(
            ["base-valid", "cross-field-valid"], summary["both_valid"]
        )
        self.assertEqual(
            [
                "type-architecture-0-ideaRefs",
                "type-tasks-0-flowRefs",
                "boundary-null",
                "boundary-empty",
            ],
            summary["both_invalid"],
        )
        self.assertEqual(
            [
                "missing-architecture-0-ideaRefs",
                "missing-flows-0-architectureRefs",
                "missing-tasks-0-flowRefs",
                "additional-00",
                "additional-01",
                "additional-02",
            ],
            summary["schema_only_invalid"],
        )
        self.assertEqual(
            [
                "target-missing-invalid",
                "boundary-unicode",
                "cross-field-invalid",
            ],
            summary["handwritten_only_invalid"],
        )
        self.assertEqual(
            ["type-flows-0-architectureRefs"], summary["handwritten_errors"]
        )

    def test_cli_output_is_repeatable_and_matches_direct_comparison(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_topic_04_schema_parity.py"),
        ]
        outputs = []
        for hash_seed in ("1", "2"):
            result = subprocess.run(
                command,
                cwd=SPIKE_DIR.parents[1],
                env=dict(os.environ, PYTHONHASHSEED=hash_seed),
                check=True,
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual("", result.stderr)
            outputs.append(result.stdout)

        self.assertEqual(outputs[0], outputs[1])
        self.assertEqual(build_report(), json.loads(outputs[0]))


if __name__ == "__main__":
    unittest.main()
