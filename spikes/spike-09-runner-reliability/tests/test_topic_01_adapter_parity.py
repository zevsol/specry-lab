import json
from http import HTTPStatus
from http.client import HTTPConnection
from pathlib import Path
import subprocess
import sys
import threading
import unittest


SPIKE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SPIKE_DIR / "src"))
from topic_01_http import create_server


CLI_PATH = SPIKE_DIR / "src" / "topic_01_cli.py"
SEQUENCE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-01.json"
INVALID_PATH = SPIKE_DIR / "fixtures" / "runner-状态转换表-invalid.json"
EVENT_BY_OUTCOME = {
    "succeeded": "succeed",
    "cancelled": "cancel",
    "timed_out": "timeout",
}


def logical_response(response):
    return {
        "result": response.get("result"),
        "error_code": response.get("error", {}).get("code"),
    }


class Topic01AdapterParityTests(unittest.TestCase):
    def setUp(self):
        self.server = create_server()
        self.port = self.server.server_port
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.01},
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

    def run_cli(self, body):
        completed = subprocess.run(
            [sys.executable, str(CLI_PATH)],
            input=body,
            text=True,
            capture_output=True,
            check=False,
            timeout=10,
        )
        self.assertEqual("", completed.stderr)
        return completed.returncode, json.loads(completed.stdout)

    def post(self, body):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=2)
        try:
            connection.request(
                "POST",
                "/",
                body=body.encode("utf-8"),
                headers={"Content-Type": "application/json"},
            )
            response = connection.getresponse()
            status = response.status
            response_body = response.read()
        finally:
            connection.close()

        return status, json.loads(response_body)

    def assert_adapter_parity(self, body, expected_exit, expected_status):
        cli_exit, cli_response = self.run_cli(body)
        http_status, http_response = self.post(body)

        self.assertEqual(expected_exit, cli_exit)
        self.assertEqual(expected_status, http_status)
        self.assertEqual(logical_response(cli_response), logical_response(http_response))
        self.assertEqual(cli_response, http_response)
        return cli_response

    def test_request_sequence_has_identical_results(self):
        fixture = json.loads(SEQUENCE_PATH.read_text(encoding="utf-8"))

        for synthetic_request in fixture["requests"]:
            with self.subTest(
                run_id=synthetic_request["run_id"],
                attempt=synthetic_request["attempt"],
            ):
                event = EVENT_BY_OUTCOME[synthetic_request["planned_outcome"]]
                request = {
                    "run_id": synthetic_request["run_id"],
                    "from_state": "running",
                    "event": event,
                }
                body = json.dumps(request)

                response = self.assert_adapter_parity(body, 0, HTTPStatus.OK)

                self.assertEqual(
                    {
                        "accepted": True,
                        "run_id": synthetic_request["run_id"],
                        "from_state": "running",
                        "event": event,
                        "to_state": synthetic_request["planned_outcome"],
                        "is_terminal": True,
                    },
                    response["result"],
                )
                self.assertNotIn("error", response)

    def test_rejected_request_has_identical_result_and_error_code(self):
        fixture = json.loads(INVALID_PATH.read_text(encoding="utf-8"))
        body = json.dumps(fixture["input"])

        response = self.assert_adapter_parity(body, 1, HTTPStatus.BAD_REQUEST)

        self.assertFalse(response["result"]["accepted"])
        self.assertEqual("running", response["result"]["to_state"])
        self.assertEqual("RUNNER_UNKNOWN_EVENT", response["error"]["code"])
        self.assertEqual(response["result"]["diagnostics"], response["error"]["issues"])

    def test_malformed_json_has_identical_error_code(self):
        response = self.assert_adapter_parity(
            '{"run_id":', 1, HTTPStatus.BAD_REQUEST
        )

        self.assertNotIn("result", response)
        self.assertEqual("invalid_json", response["error"]["code"])

    def test_unicode_run_id_is_preserved_by_both_adapters(self):
        request = {
            "run_id": "合成运行-α",
            "from_state": "queued",
            "event": "dispatch",
        }

        response = self.assert_adapter_parity(
            json.dumps(request, ensure_ascii=False), 0, HTTPStatus.OK
        )

        self.assertEqual("合成运行-α", response["result"]["run_id"])
        self.assertEqual("running", response["result"]["to_state"])


if __name__ == "__main__":
    unittest.main()
