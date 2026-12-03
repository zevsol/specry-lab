import json
import subprocess
import sys
import threading
import unittest
from http import HTTPStatus
from http.client import HTTPConnection
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from http_adapter import create_server

CLI_PATH = Path(__file__).resolve().parents[1] / "cli.py"

CAPABILITY_FIXTURES = [
    (
        "valid_text",
        {"text": "  alpha\n  beta\t"},
        0,
        HTTPStatus.OK,
        {
            "result": {
                "normalized_text": "alpha beta",
                "character_count": 10,
            }
        },
    ),
    (
        "empty_text",
        {"text": " \n\t "},
        0,
        HTTPStatus.OK,
        {"result": {"normalized_text": "", "character_count": 0}},
    ),
    (
        "invalid_text_type",
        {"text": 42},
        1,
        HTTPStatus.BAD_REQUEST,
        {
            "error": {
                "code": "invalid_input",
                "issues": [{"path": "$.text", "code": "invalid_type"}],
            }
        },
    ),
    (
        "missing_text",
        {},
        1,
        HTTPStatus.BAD_REQUEST,
        {
            "error": {
                "code": "invalid_input",
                "issues": [{"path": "$.text", "code": "required"}],
            }
        },
    ),
    (
        "invalid_request_type",
        ["alpha"],
        1,
        HTTPStatus.BAD_REQUEST,
        {
            "error": {
                "code": "invalid_input",
                "issues": [{"path": "$", "code": "invalid_type"}],
            }
        },
    ),
]


def normalize_response(response):
    if response["ok"]:
        return {"result": response["result"]}

    return {
        "error": {
            "code": response["error"]["code"],
            "issues": [
                {"path": issue["path"], "code": issue["code"]}
                for issue in response["error"]["issues"]
            ],
        }
    }


class CliHttpConsistencyTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server()
        self.port = self.server.server_port
        self.server_thread = threading.Thread(
            target=self.server.serve_forever, kwargs={"poll_interval": 0.01}
        )
        self.addCleanup(self._stop_server)
        self.server_thread.start()

    def _stop_server(self):
        try:
            if self.server_thread.is_alive():
                self.server.shutdown()
        finally:
            self.server.server_close()
            if self.server_thread.ident is not None:
                self.server_thread.join(timeout=2)

        self.assertFalse(self.server_thread.is_alive())
        connection = HTTPConnection("127.0.0.1", self.port, timeout=0.2)
        try:
            with self.assertRaises(OSError):
                connection.connect()
        finally:
            connection.close()

    def run_cli(self, body: str):
        completed = subprocess.run(
            [sys.executable, str(CLI_PATH)],
            input=body,
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )
        self.assertEqual(completed.stderr, "")
        return completed.returncode, json.loads(completed.stdout)

    def post(self, body: bytes):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=2)
        try:
            connection.request(
                "POST", "/", body=body, headers={"Content-Type": "application/json"}
            )
            response = connection.getresponse()
            status = response.status
            response_body = response.read()
        finally:
            connection.close()

        return status, json.loads(response_body)

    def test_capability_fixtures_have_equivalent_normalized_responses(self):
        for name, request, expected_exit, expected_status, expected_data in CAPABILITY_FIXTURES:
            with self.subTest(fixture=name):
                body = json.dumps(request)
                cli_exit, cli_response = self.run_cli(body)
                http_status, http_response = self.post(body.encode("utf-8"))

                self.assertEqual(cli_exit, expected_exit)
                self.assertEqual(http_status, expected_status)
                normalized_cli = normalize_response(cli_response)
                normalized_http = normalize_response(http_response)
                self.assertEqual(normalized_cli, normalized_http)
                self.assertEqual(normalized_cli, expected_data)

    def test_malformed_json_has_equivalent_normalized_error_category(self):
        body = '{"text":'
        cli_exit, cli_response = self.run_cli(body)
        http_status, http_response = self.post(body.encode("utf-8"))

        self.assertEqual(cli_exit, 1)
        self.assertEqual(http_status, HTTPStatus.BAD_REQUEST)
        normalized_cli = normalize_response(cli_response)
        normalized_http = normalize_response(http_response)
        self.assertEqual(normalized_cli, normalized_http)
        self.assertEqual(
            normalized_cli,
            {
                "error": {
                    "code": "invalid_json",
                    "issues": [{"path": "$", "code": "invalid_json"}],
                }
            },
        )


if __name__ == "__main__":
    unittest.main()
