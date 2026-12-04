import json
import sys

from topic_01_adapter import handle_request, invalid_json_response


EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def run(stdin, stdout):
    try:
        request = json.load(stdin)
    except (json.JSONDecodeError, UnicodeDecodeError):
        response = invalid_json_response()
    else:
        response = handle_request(request)

    json.dump(
        response,
        stdout,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    stdout.write("\n")
    return EXIT_SUCCESS if response["ok"] else EXIT_FAILURE


if __name__ == "__main__":
    raise SystemExit(run(sys.stdin, sys.stdout))
