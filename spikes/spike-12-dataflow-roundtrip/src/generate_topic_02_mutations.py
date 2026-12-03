"""Generate deterministic JSON formatting mutations for topic 02."""

import hashlib
import json
from pathlib import Path

from json_canonicalization import canonicalize

SPIKE_DIR = Path(__file__).resolve().parents[1]
FIXTURE_PATH = SPIKE_DIR / "fixtures" / "mutations" / "topic-02.json"
SEED = 120211

BASE_DOCUMENT = {
    "metadata": {
        "title": "雪😀",
        "decomposed": "e\u0301",
    },
    "nodes": [
        {"id": "source", "value": 2},
        {"id": "sink", "value": None},
    ],
}

VARIANT_SPECS = (
    ("base-indent-2", 2, "declared", "\n", True),
    ("indent-4", 4, "declared", "\n", True),
    ("order-seeded", 2, "seeded", "\n", True),
    ("order-reversed", 2, "reversed", "\n", True),
    ("crlf", 2, "declared", "\r\n", True),
    ("unicode-escaped", 2, "declared", "\n", False),
)


def build_fixture() -> dict:
    variants = []
    for name, indent, order, line_break, allow_unicode in VARIANT_SPECS:
        document = _reorder_mappings(BASE_DOCUMENT, order)
        source = json.dumps(
            document,
            ensure_ascii=not allow_unicode,
            allow_nan=False,
            indent=indent,
            sort_keys=False,
        ) + "\n"
        if line_break != "\n":
            source = source.replace("\n", line_break)
        variants.append(
            {
                "name": name,
                "format": {
                    "indent": indent,
                    "key_order": order,
                    "line_ending": "CRLF" if line_break == "\r\n" else "LF",
                    "unicode": "literal" if allow_unicode else "escaped",
                },
                "source": source,
            }
        )

    return {
        "seed": SEED,
        "expected_data": BASE_DOCUMENT,
        "expected_canonical": canonicalize(variants[0]["source"]),
        "variants": variants,
    }


def render_fixture() -> str:
    return json.dumps(
        build_fixture(), ensure_ascii=False, allow_nan=False, indent=2
    ) + "\n"


def _reorder_mappings(value, order: str, path: str = "$"):
    if isinstance(value, dict):
        items = list(value.items())
        if order == "seeded":
            items.sort(key=lambda item: _seeded_order_key(path, item[0]))
        elif order == "reversed":
            items.reverse()
        return {
            key: _reorder_mappings(child, order, f"{path}.{key}")
            for key, child in items
        }
    if isinstance(value, list):
        return [
            _reorder_mappings(child, order, f"{path}[{index}]")
            for index, child in enumerate(value)
        ]
    return value


def _seeded_order_key(path: str, key: str) -> str:
    material = f"{SEED}\0{path}\0{key}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def main() -> None:
    content = render_fixture().encode("utf-8")
    FIXTURE_PATH.write_bytes(content)
    print(f"{FIXTURE_PATH}: sha256={hashlib.sha256(content).hexdigest()}")


if __name__ == "__main__":
    main()
