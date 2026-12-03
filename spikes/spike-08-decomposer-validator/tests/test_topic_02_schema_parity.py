import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_topic_02_schema_parity import build_report, load_cases


def _expected(
    schema_valid, schema_diagnostics, handwritten_valid, handwritten_diagnostics
):
    return {
        "schema_valid": schema_valid,
        "schema_diagnostics": schema_diagnostics,
        "handwritten_valid": handwritten_valid,
        "handwritten_diagnostics": handwritten_diagnostics,
    }


EXPECTED = {
    "base-valid": _expected(True, [], True, []),
    "missing-ideas-0-statement": _expected(
        False,
        [("required", "/ideas/0")],
        False,
        [("missing_required_field", "/ideas/0/statement")],
    ),
    "missing-architecture-0-ideaRefs": _expected(
        False,
        [("required", "/architecture/0")],
        False,
        [("missing_required_field", "/architecture/0/ideaRefs")],
    ),
    "missing-flows-0-description": _expected(
        False,
        [("required", "/flows/0")],
        False,
        [("missing_required_field", "/flows/0/description")],
    ),
    "missing-tasks-0-assertions": _expected(
        False,
        [("required", "/tasks/0")],
        False,
        [("missing_acceptance_assertions", "/tasks/0/assertions")],
    ),
    "missing-tasks-0-assertions-0-expected": _expected(
        False,
        [("required", "/tasks/0/assertions/0")],
        False,
        [("missing_required_field", "/tasks/0/assertions/0/expected")],
    ),
    "additional-00": _expected(
        False, [("additionalProperties", "/ideas/0")], True, []
    ),
    "additional-01": _expected(
        False, [("additionalProperties", "/architecture/0")], True, []
    ),
    "additional-02": _expected(
        False, [("additionalProperties", "/flows/0")], True, []
    ),
    "additional-03": _expected(
        False, [("additionalProperties", "/tasks/0")], True, []
    ),
    "additional-04": _expected(
        False,
        [("additionalProperties", "/tasks/0/assertions/0")],
        True,
        [],
    ),
    "type-ideas-0-statement": _expected(
        False, [("type", "/ideas/0/statement")], True, []
    ),
    "type-architecture-0-ideaRefs": _expected(
        False, [("type", "/architecture/0/ideaRefs")], True, []
    ),
    "type-flows-0-description": _expected(
        False, [("type", "/flows/0/description")], True, []
    ),
    "type-tasks-0-assertions": _expected(
        False,
        [("type", "/tasks/0/assertions")],
        False,
        [("invalid_assertions", "/tasks/0/assertions")],
    ),
    "type-tasks-0-assertions-0-expected": _expected(
        False,
        [("type", "/tasks/0/assertions/0/expected")],
        False,
        [("invalid_text", "/tasks/0/assertions/0/expected")],
    ),
    "nested-required-invalid": _expected(
        False,
        [("required", "/tasks/0/assertions/0")],
        False,
        [("missing_required_field", "/tasks/0/assertions/0/expected")],
    ),
    "boundary-null": _expected(
        False,
        [("type", "/tasks/0/assertions/0/expected")],
        False,
        [("invalid_text", "/tasks/0/assertions/0/expected")],
    ),
    "boundary-empty": _expected(
        False,
        [("minLength", "/tasks/0/assertions/0/description")],
        False,
        [("invalid_text", "/tasks/0/assertions/0/description")],
    ),
    "boundary-unicode": _expected(True, [], True, []),
    "empty-assertions": _expected(
        False, [("minItems", "/tasks/0/assertions")], True, []
    ),
    "cross-field-valid": _expected(True, [], True, []),
    "cross-field-invalid": _expected(
        False,
        [("required", "/architecture/0"), ("required", "/tasks/0/assertions/0")],
        False,
        [
            ("dangling_reference", "/architecture/0/ideaRefs/0"),
            ("missing_required_field", "/architecture/0/kind"),
            ("missing_required_field", "/tasks/0/assertions/0/expected"),
            ("dangling_reference", "/tasks/1/dependsOn/0"),
        ],
    ),
    "graph-only-invalid": _expected(
        True,
        [],
        False,
        [
            ("dangling_reference", "/architecture/0/ideaRefs/0"),
            ("dangling_reference", "/tasks/1/dependsOn/0"),
        ],
    ),
}


class Topic02SchemaParityTests(unittest.TestCase):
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
                    schema["valid"] == handwritten["valid"],
                    case["acceptance_parity"],
                )
                self.assertTrue(schema["input_unchanged"])
                self.assertTrue(handwritten["input_unchanged"])

    def test_divergence_fixtures_isolate_their_documented_changes(self):
        cases = {case["id"]: case["document"] for case in load_cases()}

        expected_empty = copy.deepcopy(cases["base-valid"])
        expected_empty["tasks"][0]["assertions"] = []
        self.assertEqual(expected_empty, cases["empty-assertions"])

        expected_graph = copy.deepcopy(cases["cross-field-valid"])
        expected_graph["architecture"][0]["ideaRefs"][0] = (
            "idea.synthetic.missing-source"
        )
        expected_graph["tasks"][1]["dependsOn"][0] = (
            "task.synthetic.missing-prerequisite"
        )
        self.assertEqual(expected_graph, cases["graph-only-invalid"])

    def test_summary_separates_matches_from_known_divergences(self):
        summary = build_report()["summary"]
        self.assertEqual(24, summary["case_count"])
        self.assertEqual(14, summary["acceptance_match_count"])
        self.assertEqual(
            ["base-valid", "boundary-unicode", "cross-field-valid"],
            summary["both_valid"],
        )
        self.assertEqual(11, len(summary["both_invalid"]))
        self.assertEqual(
            [
                "additional-00",
                "additional-01",
                "additional-02",
                "additional-03",
                "additional-04",
                "type-ideas-0-statement",
                "type-architecture-0-ideaRefs",
                "type-flows-0-description",
                "empty-assertions",
            ],
            summary["schema_only_invalid"],
        )
        self.assertEqual(["graph-only-invalid"], summary["handwritten_only_invalid"])

    def test_cli_output_is_repeatable_and_matches_direct_comparison(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_topic_02_schema_parity.py"),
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
