import json
import subprocess
import sys
import unittest
from pathlib import Path

CLI_PATH = Path(__file__).resolve().parents[1] / "cli.py"


class CliTests(unittest.TestCase):
    def run_cli(self, input_text: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(CLI_PATH)],
            input=input_text,
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )

    def test_writes_result_and_exits_zero_for_valid_input(self):
        completed = self.run_cli(json.dumps({"text": "  alpha\n  beta\t"}))

        self.assertEqual(completed.returncode, 0)
        self.assertEqual(completed.stderr, "")
        self.assertEqual(
            json.loads(completed.stdout),
            {
                "ok": True,
                "result": {
                    "normalized_text": "alpha beta",
                    "character_count": 10,
                },
            },
        )

    def test_writes_core_error_and_exits_one_for_invalid_input(self):
        completed = self.run_cli(json.dumps({"text": 42}))

        self.assertEqual(completed.returncode, 1)
        self.assertEqual(completed.stderr, "")
        self.assertEqual(
            json.loads(completed.stdout),
            {
                "ok": False,
                "error": {
                    "code": "invalid_input",
                    "issues": [
                        {
                            "path": "$.text",
                            "code": "invalid_type",
                            "message": "Expected text to be a string.",
                        }
                    ],
                },
            },
        )

    def test_writes_json_error_and_exits_one_for_malformed_json(self):
        completed = self.run_cli('{"text":')

        self.assertEqual(completed.returncode, 1)
        self.assertEqual(completed.stderr, "")
        self.assertEqual(
            json.loads(completed.stdout),
            {
                "ok": False,
                "error": {
                    "code": "invalid_json",
                    "issues": [
                        {
                            "path": "$",
                            "code": "invalid_json",
                            "message": "Expected stdin to contain one valid JSON value.",
                        }
                    ],
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
