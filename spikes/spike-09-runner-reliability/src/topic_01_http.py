import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer

from topic_01_adapter import handle_request, invalid_json_response


class Topic01RequestHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            content_length = int(self.headers.get("Content-Length", ""))
            if content_length < 0:
                raise ValueError
            request = json.loads(self.rfile.read(content_length))
        except (ValueError, UnicodeDecodeError):
            response = invalid_json_response()
        else:
            response = handle_request(request)

        status = HTTPStatus.OK if response["ok"] else HTTPStatus.BAD_REQUEST
        self._write_json(status, response)

    def _write_json(self, status, response):
        payload = json.dumps(
            response,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format, *args):
        pass


def create_server(port=0):
    return HTTPServer(("127.0.0.1", port), Topic01RequestHandler)


if __name__ == "__main__":
    with create_server() as server:
        print(f"Listening on 127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
