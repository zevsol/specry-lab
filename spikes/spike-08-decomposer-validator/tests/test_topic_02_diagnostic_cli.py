import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SPIKE_DIR.parents[1]
CLI = SPIKE_DIR / "src" / "topic_02_diagnostic_cli.py"

EXPECTED_INVALID = [
    {
        "code": "dangling_reference",
        "path": "/architecture/0/ideaRefs/0",
        "message": (
            "架构记录 'architecture.synthetic.nested' 的来源想法 "
            "'idea.synthetic.missing-source' 不存在。"
        ),
        "line": 12,
        "column": 9,
    },
    {
        "code": "missing_required_field",
        "path": "/architecture/0/kind",
        "message": (
            "架构记录 'architecture.synthetic.nested' 缺少必填字段 'kind'。"
        ),
        "line": None,
        "column": None,
    },
    {
        "code": "missing_required_field",
        "path": "/tasks/0/assertions/0/expected",
        "message": (
            "任务 'task.synthetic.nested' 的验收断言 "
            "/tasks/0/assertions/0 缺少必填字段 'expected'。"
        ),
        "line": None,
        "column": None,
    },
    {
        "code": "dangling_reference",
        "path": "/tasks/1/dependsOn/0",
        "message": (
            "任务 'task.synthetic.nested-follow-up' 的依赖 "
            "'task.synthetic.missing-prerequisite' 不存在。"
        ),
        "line": 47,
        "column": 9,
    },
]


class Topic02DiagnosticCliTests(unittest.TestCase):
    def run_cli(self, fixture_name, output_format):
        return subprocess.run(
            [
                sys.executable,
                "-B",
                str(CLI),
                "--format",
                output_format,
                str(SPIKE_DIR / "fixtures" / fixture_name),
            ],
            cwd=REPOSITORY_ROOT,
            capture_output=True,
            text=True,
            timeout=20,
        )

    def parse_text_diagnostics(self, output):
        diagnostics = []
        for output_line in output.splitlines():
            location, code, path, message = output_line.split(" ", 3)
            line_text, column_text = location.split(":")
            diagnostics.append(
                {
                    "code": code,
                    "path": path,
                    "message": message,
                    "line": None if line_text == "?" else int(line_text),
                    "column": None if column_text == "?" else int(column_text),
                }
            )
        return diagnostics

    def test_contract_errors_share_codes_locations_and_exit_code(self):
        json_result = self.run_cli("topic-02-cross-field-invalid.json", "json")
        text_result = self.run_cli("topic-02-cross-field-invalid.json", "text")

        for result in (json_result, text_result):
            self.assertEqual(1, result.returncode)
            self.assertEqual("", result.stderr)

        payload = json.loads(json_result.stdout)
        self.assertEqual("spike-08-topic-02-diagnostics-v1", payload["format"])
        self.assertFalse(payload["valid"])
        self.assertEqual(EXPECTED_INVALID, payload["diagnostics"])

        text_diagnostics = self.parse_text_diagnostics(text_result.stdout)
        self.assertEqual(payload["diagnostics"], text_diagnostics)
        self.assertEqual(
            [
                "dangling_reference",
                "missing_required_field",
                "missing_required_field",
                "dangling_reference",
            ],
            [diagnostic["code"] for diagnostic in text_diagnostics],
        )

    def test_malformed_json_shares_classification_location_and_exit_code(self):
        json_result = self.run_cli("topic-02-diagnostic-invalid-json.json", "json")
        text_result = self.run_cli("topic-02-diagnostic-invalid-json.json", "text")

        for result in (json_result, text_result):
            self.assertEqual(2, result.returncode)
            self.assertEqual("", result.stderr)

        payload = json.loads(json_result.stdout)
        expected = {
            "code": "invalid_json",
            "path": "",
            "message": "Expecting value",
            "line": 3,
            "column": 1,
        }
        self.assertFalse(payload["valid"])
        self.assertEqual([expected], payload["diagnostics"])
        self.assertEqual(
            "3:1 invalid_json <root> Expecting value\n", text_result.stdout
        )

    def test_valid_fixture_exits_zero_in_both_formats(self):
        json_result = self.run_cli("topic-02-cross-field-valid.json", "json")
        text_result = self.run_cli("topic-02-cross-field-valid.json", "text")

        for result in (json_result, text_result):
            self.assertEqual(0, result.returncode)
            self.assertEqual("", result.stderr)
        payload = json.loads(json_result.stdout)
        self.assertTrue(payload["valid"])
        self.assertEqual([], payload["diagnostics"])
        self.assertEqual("valid\n", text_result.stdout)


if __name__ == "__main__":
    unittest.main()
