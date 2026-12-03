import json
import sys
import threading
import unittest
from http import HTTPStatus
from http.client import HTTPConnection
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from http_adapter import create_server


class HttpAdapterTests(unittest.TestCase):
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

    def post(self, body: bytes):
        connection = HTTPConnection("127.0.0.1", self.port, timeout=2)
        try:
            connection.request(
                "POST", "/", body=body, headers={"Content-Type": "application/json"}
            )
            response = connection.getresponse()
            status = response.status
            content_type = response.getheader("Content-Type")
            response_body = response.read()
        finally:
            connection.close()

        return status, content_type, json.loads(response_body)

    def test_returns_core_result_for_valid_input(self):
        status, content_type, response = self.post(
            json.dumps({"text": "  alpha\n  beta\t"}).encode("utf-8")
        )

        self.assertEqual(status, HTTPStatus.OK)
        self.assertEqual(content_type, "application/json; charset=utf-8")
        self.assertEqual(
            response,
            {
                "ok": True,
                "result": {
                    "normalized_text": "alpha beta",
                    "character_count": 10,
                },
            },
        )

    def test_returns_core_error_for_invalid_input(self):
        status, content_type, response = self.post(
            json.dumps({"text": 42}).encode("utf-8")
        )

        self.assertEqual(status, HTTPStatus.BAD_REQUEST)
        self.assertEqual(content_type, "application/json; charset=utf-8")
        self.assertEqual(
            response,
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

    def test_returns_json_error_for_malformed_json(self):
        status, content_type, response = self.post(b'{"text":')

        self.assertEqual(status, HTTPStatus.BAD_REQUEST)
        self.assertEqual(content_type, "application/json; charset=utf-8")
        self.assertEqual(
            response,
            {
                "ok": False,
                "error": {
                    "code": "invalid_json",
                    "issues": [
                        {
                            "path": "$",
                            "code": "invalid_json",
                            "message": "Expected request body to contain one valid JSON value.",
                        }
                    ],
                },
            },
        )


if __name__ == "__main__":
    unittest.main()
