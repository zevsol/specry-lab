import json
from pathlib import Path
import subprocess
import sys
import unittest

SPIKE_DIR = Path(__file__).resolve().parents[1]
CLI = SPIKE_DIR / "cli.py"
FIXTURES = SPIKE_DIR / "fixtures"


def load_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def run_cli(*arguments):
    return subprocess.run(
        [sys.executable, str(CLI), *(str(argument) for argument in arguments)],
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def expected_stdout(diagnostics):
    return json.dumps(
        {"diagnostics": diagnostics},
        ensure_ascii=False,
        indent=2,
    ) + "\n"


class CliTests(unittest.TestCase):
    def assert_result(self, result, exit_code, diagnostics):
        self.assertEqual(exit_code, result.returncode)
        self.assertEqual("", result.stderr)
        self.assertEqual(expected_stdout(diagnostics), result.stdout)

    def test_valid_fixture_exits_zero_with_empty_diagnostics(self):
        result = run_cli(FIXTURES / "valid" / "multi-phase.json")

        self.assert_result(result, 0, [])

    def test_invalid_fixtures_exit_one_and_match_diagnostic_oracles(self):
        for name in (
            "missing-id",
            "dangling-reference",
            "unresolved-assumption",
            "missing-assertions",
        ):
            with self.subTest(name=name):
                expected = load_json(FIXTURES / "expected" / f"{name}.json")

                result = run_cli(FIXTURES / "invalid" / f"{name}.json")

                self.assert_result(result, 1, expected["diagnostics"])

    def test_multiple_diagnostics_preserve_validator_output_order(self):
        expected = load_json(FIXTURES / "cli" / "multiple-diagnostics.expected.json")

        first = run_cli(FIXTURES / "cli" / "multiple-diagnostics.json")
        second = run_cli(FIXTURES / "cli" / "multiple-diagnostics.json")

        self.assert_result(first, 1, expected["diagnostics"])
        self.assert_result(second, 1, expected["diagnostics"])
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(
            ["invalid_text", "dangling_reference", "missing_acceptance_assertions"],
            [item["code"] for item in json.loads(first.stdout)["diagnostics"]],
        )

    def test_malformed_json_exits_two_with_stable_diagnostic(self):
        result = run_cli(FIXTURES / "cli" / "malformed.json")

        self.assert_result(
            result,
            2,
            [
                {
                    "code": "invalid_json",
                    "path": "",
                    "message": "输入不是有效 JSON；解析失败位于第 1 行第 1 列。",
                }
            ],
        )

    def test_missing_file_exits_two_with_stable_diagnostic(self):
        result = run_cli(FIXTURES / "cli" / "does-not-exist.json")

        self.assert_result(
            result,
            2,
            [
                {
                    "code": "input_error",
                    "path": "",
                    "message": "无法按 UTF-8 读取输入文件。",
                }
            ],
        )

    def test_wrong_argument_count_exits_two(self):
        valid_fixture = FIXTURES / "valid" / "multi-phase.json"
        for arguments in ((), (valid_fixture, valid_fixture)):
            with self.subTest(arguments=arguments):
                result = run_cli(*arguments)

                self.assert_result(
                    result,
                    2,
                    [
                        {
                            "code": "invalid_arguments",
                            "path": "",
                            "message": "用法：python cli.py <fixture.json>。",
                        }
                    ],
                )


if __name__ == "__main__":
    unittest.main()
