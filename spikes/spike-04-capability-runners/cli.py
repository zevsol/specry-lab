import json
import sys
from typing import TextIO

from core import normalize_text

EXIT_SUCCESS = 0
EXIT_FAILURE = 1


def run(stdin: TextIO, stdout: TextIO) -> int:
    try:
        request = json.load(stdin)
    except json.JSONDecodeError:
        response = {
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
        }
    else:
        response = normalize_text(request)

    json.dump(response, stdout, sort_keys=True, separators=(",", ":"))
    stdout.write("\n")
    return EXIT_SUCCESS if response["ok"] else EXIT_FAILURE


if __name__ == "__main__":
    raise SystemExit(run(sys.stdin, sys.stdout))
