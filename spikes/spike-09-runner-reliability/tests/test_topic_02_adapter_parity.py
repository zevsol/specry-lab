import importlib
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
from topic_02_http import create_server


CLI_PATH = SPIKE_DIR / "src" / "topic_02_cli.py"
SEQUENCE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
INVALID_PATH = SPIKE_DIR / "fixtures" / "并发启动的串行与并行语义-invalid.json"
concurrent_start = importlib.import_module("并发启动的串行与并行语义")


def logical_response(response):
    return {
        "result": response.get("result"),
        "error_code": response.get("error", {}).get("code"),
    }


class Topic02AdapterParityTests(unittest.TestCase):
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

    def test_request_sequence_has_identical_results_in_both_modes(self):
        fixture = json.loads(SEQUENCE_PATH.read_text(encoding="utf-8"))
        requests = [
            {
                "run_id": synthetic_request["run_id"],
                "duration_ticks": index % 3 + 1,
            }
            for index, synthetic_request in enumerate(fixture["requests"])
        ]

        for mode in ("serial", "parallel"):
            with self.subTest(mode=mode):
                request = {
                    "batch_id": "SYNTH-T02-ADAPTER-PARITY",
                    "mode": mode,
                    "requests": requests,
                }
                response = self.assert_adapter_parity(
                    json.dumps(request), 0, HTTPStatus.OK
                )

                self.assertTrue(response["ok"])
                self.assertEqual(
                    concurrent_start.run_batch(request), response["result"]
                )
                self.assertEqual(
                    [item["run_id"] for item in requests],
                    [run["run_id"] for run in response["result"]["runs"]],
                )
                self.assertEqual(
                    1 if mode == "serial" else len(requests),
                    response["result"]["max_in_flight"],
                )
                self.assertNotIn("error", response)

    def test_rejected_request_has_identical_result_and_error_code(self):
        fixture = json.loads(INVALID_PATH.read_text(encoding="utf-8"))
        request = fixture["input"]

        response = self.assert_adapter_parity(
            json.dumps(request), 1, HTTPStatus.BAD_REQUEST
        )

        self.assertFalse(response["ok"])
        self.assertEqual(concurrent_start.run_batch(request), response["result"])
        self.assertEqual(
            "CONCURRENT_START_UNKNOWN_MODE", response["error"]["code"]
        )
        self.assertEqual(
            response["result"]["diagnostics"], response["error"]["issues"]
        )

    def test_malformed_json_has_identical_error_code(self):
        response = self.assert_adapter_parity(
            '{"batch_id":', 1, HTTPStatus.BAD_REQUEST
        )

        self.assertNotIn("result", response)
        self.assertEqual("invalid_json", response["error"]["code"])


if __name__ == "__main__":
    unittest.main()
