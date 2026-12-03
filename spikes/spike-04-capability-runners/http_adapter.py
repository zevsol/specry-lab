import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer

from core import normalize_text

JsonObject = dict[str, object]


class NormalizeTextRequestHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        try:
            content_length = int(self.headers.get("Content-Length", ""))
            if content_length < 0:
                raise ValueError
            request = json.loads(self.rfile.read(content_length))
        except (ValueError, UnicodeDecodeError):
            response = {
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
            }
        else:
            response = normalize_text(request)

        status = HTTPStatus.OK if response["ok"] else HTTPStatus.BAD_REQUEST
        self._write_json(status, response)

    def _write_json(self, status: HTTPStatus, response: JsonObject) -> None:
        payload = json.dumps(response, sort_keys=True, separators=(",", ":")).encode(
            "utf-8"
        )
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: object) -> None:
        pass


def create_server(port: int = 0) -> HTTPServer:
    return HTTPServer(("127.0.0.1", port), NormalizeTextRequestHandler)


if __name__ == "__main__":
    with create_server() as server:
        print(f"Listening on 127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
