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
from topic_03_http import create_server


CLI_PATH = SPIKE_DIR / "src" / "topic_03_cli.py"
SEQUENCE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-03.json"
idempotency_request_key = importlib.import_module("幂等请求键")


def logical_response(response):
    return {
        "result": response.get("result"),
        "error_code": response.get("error", {}).get("code"),
    }


class Topic03AdapterParityTests(unittest.TestCase):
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

    def test_each_synthetic_request_and_exact_replay_have_identical_results(self):
        fixture = json.loads(SEQUENCE_PATH.read_text(encoding="utf-8"))

        for index, synthetic_request in enumerate(fixture["requests"]):
            with self.subTest(
                run_id=synthetic_request["run_id"],
                attempt=synthetic_request["attempt"],
            ):
                request = {
                    "fixture_id": f"SYNTH-T03-ADAPTER-{index:02d}",
                    "requests": [synthetic_request, synthetic_request.copy()],
                }
                response = self.assert_adapter_parity(
                    json.dumps(request), 0, HTTPStatus.OK
                )

                self.assertTrue(response["ok"])
                self.assertEqual(
                    idempotency_request_key.process_requests(request),
                    response["result"],
                )
                self.assertEqual(
                    ["executed", "replayed"],
                    [item["disposition"] for item in response["result"]["results"]],
                )
                self.assertEqual(1, response["result"]["execution_count"])
                for item in response["result"]["results"]:
                    self.assertEqual(
                        synthetic_request["planned_outcome"],
                        item["response"]["result"]["outcome"],
                    )
                self.assertNotIn("error", response)

    def test_fixed_sequence_new_attempt_has_identical_result_and_error_code(self):
        fixture = json.loads(SEQUENCE_PATH.read_text(encoding="utf-8"))
        request = {
            "fixture_id": fixture["fixture_id"],
            "requests": fixture["requests"],
        }

        response = self.assert_adapter_parity(
            json.dumps(request), 1, HTTPStatus.BAD_REQUEST
        )

        self.assertFalse(response["ok"])
        self.assertEqual(
            idempotency_request_key.process_requests(request), response["result"]
        )
        self.assertEqual("IDEMPOTENCY_KEY_CONFLICT", response["error"]["code"])
        self.assertEqual([], response["result"]["results"])
        self.assertEqual(0, response["result"]["execution_count"])
        self.assertEqual(1, len(response["result"]["diagnostics"]))
        self.assertEqual(
            "input.requests[3].attempt",
            response["result"]["diagnostics"][0]["path"],
        )
        self.assertEqual(
            response["result"]["diagnostics"], response["error"]["issues"]
        )

    def test_malformed_json_has_identical_error_code(self):
        response = self.assert_adapter_parity(
            '{"fixture_id":', 1, HTTPStatus.BAD_REQUEST
        )

        self.assertFalse(response["ok"])
        self.assertNotIn("result", response)
        self.assertEqual("invalid_json", response["error"]["code"])

    def test_unicode_idempotency_key_is_preserved_by_both_adapters(self):
        synthetic_request = {
            "request_id": "SYNTH-T03-REQUEST-UNICODE",
            "run_id": "SYNTH-T03-RUN-UNICODE",
            "idempotency_key": "合成幂等键-α-🙂",
            "attempt": 1,
            "planned_outcome": "succeeded",
        }
        request = {
            "fixture_id": "SYNTH-T03-ADAPTER-UNICODE",
            "requests": [synthetic_request, synthetic_request.copy()],
        }

        response = self.assert_adapter_parity(
            json.dumps(request, ensure_ascii=False), 0, HTTPStatus.OK
        )

        self.assertEqual(
            synthetic_request["idempotency_key"],
            response["result"]["results"][0]["response"]["result"][
                "idempotency_key"
            ],
        )
        self.assertEqual(
            response["result"]["results"][0]["response"],
            response["result"]["results"][1]["response"],
        )


if __name__ == "__main__":
    unittest.main()
