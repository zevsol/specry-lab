import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))

from compare_topic_01_schema_parity import build_report, load_cases


def _expected(schema_valid, schema_diagnostics, handwritten_valid, handwritten_diagnostics):
    return {
        "schema_valid": schema_valid,
        "schema_diagnostics": schema_diagnostics,
        "handwritten_valid": handwritten_valid,
        "handwritten_diagnostics": handwritten_diagnostics,
    }


EXPECTED = {
    "base-valid": _expected(True, [], True, []),
    "missing-ideas": _expected(
        False, [("required", "")], False, [("missing_required_field", "/ideas")]
    ),
    "missing-architecture": _expected(
        False,
        [("required", "")],
        False,
        [("missing_required_field", "/architecture")],
    ),
    "missing-flows": _expected(
        False, [("required", "")], False, [("missing_required_field", "/flows")]
    ),
    "missing-tasks": _expected(
        False, [("required", "")], False, [("missing_required_field", "/tasks")]
    ),
    "additional-00": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/synthetic_0_c41c7404")],
    ),
    "additional-01": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/synthetic_1_a3473629")],
    ),
    "additional-02": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/synthetic_2_1280883f")],
    ),
    "additional-03": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/synthetic_3_454868de")],
    ),
    "type-ideas": _expected(
        False, [("type", "/ideas")], False, [("invalid_collection", "/ideas")]
    ),
    "type-architecture": _expected(
        False,
        [("type", "/architecture")],
        False,
        [("invalid_collection", "/architecture")],
    ),
    "type-flows": _expected(
        False, [("type", "/flows")], False, [("invalid_collection", "/flows")]
    ),
    "type-tasks": _expected(
        False, [("type", "/tasks")], False, [("invalid_collection", "/tasks")]
    ),
    "empty-ideas": _expected(False, [("minItems", "/ideas")], True, []),
    "root-additional-invalid": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/unexpected")],
    ),
    "root-additional-empty-name": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/")],
    ),
    "root-additional-unicode-name": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [("unknown_root_property", "/雪~1配置~0")],
    ),
    "cross-field-valid": _expected(True, [], True, []),
    "cross-field-invalid": _expected(
        False,
        [("additionalProperties", "")],
        False,
        [
            ("unknown_root_property", "/unexpected"),
            ("dangling_reference", "/architecture/0/ideaRefs/0"),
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


class Topic01SchemaParityTests(unittest.TestCase):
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
        expected_empty["ideas"] = []
        self.assertEqual(expected_empty, cases["empty-ideas"])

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
        self.assertEqual(20, summary["case_count"])
        self.assertEqual(18, summary["acceptance_match_count"])
        self.assertEqual(["base-valid", "cross-field-valid"], summary["both_valid"])
        self.assertEqual(16, len(summary["both_invalid"]))
        self.assertEqual(["empty-ideas"], summary["schema_only_invalid"])
        self.assertEqual(["graph-only-invalid"], summary["handwritten_only_invalid"])

    def test_cli_output_is_repeatable_and_matches_direct_comparison(self):
        command = [
            sys.executable,
            "-B",
            str(SPIKE_DIR / "src" / "compare_topic_01_schema_parity.py"),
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
