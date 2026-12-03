"""Isolated JSON canonicalization prototype."""

import json


def canonicalize(source: str) -> str:
    document = json.loads(source)
    return json.dumps(
        document,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ) + "\n"
